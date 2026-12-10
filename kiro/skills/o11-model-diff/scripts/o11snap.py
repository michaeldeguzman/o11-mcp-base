#!/usr/bin/env python3
"""Snapshot one O11 module through the Service Studio MCP server, into files.

Read-only: calls only listOpenModules (or listApps), get* read tools and
getValidationMessages. Never calls getSettings, because on MCP contract 2 it
returns the default values of secret site properties.
Prints counts only, never model content, so the snapshot stays out of the chat.

Elements of referenced modules (rows marked IsReferenced) are skipped, and the
manifest counts them per list under "skippedReferenced".

Take it only when no OML edit session is open on the module: while one is open,
every caller's reads show the session's working copy, not the live module.

Usage:
  o11snap.py --module OrdersApp --out Reports/modeldiff/snapshots/task1-before

Python 3.8+, standard library only. Each run opens a new MCP connection, so
Service Studio asks you to approve it.
"""
import argparse
import json
import os
import re
import stat
import sys
import tempfile
import time
import urllib.error
import urllib.request

CLIENT = "O11 SDD Base model snapshot"
VERSION = "0.1.3"


class McpError(Exception):
    pass


class Client:
    def __init__(self, url, timeout):
        self.url = url
        self.timeout = timeout
        self.next_id = 1

    def _post(self, payload):
        data = json.dumps(payload).encode("utf-8")
        req = urllib.request.Request(self.url, data=data, method="POST", headers={
            "Content-Type": "application/json",
            "Accept": "application/json, text/event-stream",
        })
        with urllib.request.urlopen(req, timeout=self.timeout) as resp:
            body = resp.read().decode("utf-8")
        if not body.strip():
            return None
        if body.lstrip().startswith("{"):
            return json.loads(body)
        # Server-sent events: take the last data line that holds a JSON-RPC message.
        msg = None
        for line in body.splitlines():
            if line.startswith("data:"):
                chunk = line[5:].strip()
                if chunk:
                    msg = json.loads(chunk)
        return msg

    def request(self, method, params):
        rid = self.next_id
        self.next_id += 1
        msg = self._post({"jsonrpc": "2.0", "id": rid, "method": method, "params": params})
        if msg is None:
            raise McpError("empty response to " + method)
        if "error" in msg:
            raise McpError(json.dumps(msg["error"])[:300])
        return msg.get("result", {})

    def notify(self, method):
        self._post({"jsonrpc": "2.0", "method": method, "params": {}})

    def call(self, tool, args):
        result = self.request("tools/call", {"name": tool, "arguments": args})
        text = "".join(c.get("text", "") for c in result.get("content", []) if c.get("type") == "text")
        if result.get("isError"):
            raise McpError(text[:300] or "tool error")
        if "structuredContent" in result and result["structuredContent"] is not None:
            return result["structuredContent"], text
        return None, text


def token_path(url):
    port = re.sub(r"\D", "", url.split("//", 1)[-1].split("/", 1)[0].split(":")[-1]) or "41820"
    return os.path.join(tempfile.gettempdir(), "o11-sdd-base-token-%s.txt" % port)


def get_token(client, path, fresh=False):
    if not fresh and os.path.exists(path):
        with open(path, encoding="utf-8") as f:
            tok = f.read().strip()
        if tok:
            return tok
    print("Approve the connection prompt in Service Studio ...", file=sys.stderr)
    _, text = client.call("createSessionToken", {"clientName": CLIENT})
    tok = text.strip()
    if not tok:
        raise McpError("createSessionToken returned no token")
    with open(path, "w", encoding="utf-8") as f:
        f.write(tok)
    os.chmod(path, stat.S_IRUSR | stat.S_IWUSR)
    return tok


def safe(name):
    return re.sub(r"[^A-Za-z0-9._-]+", "_", name).strip("_")[:120] or "unnamed"


def _decode(value, depth=0):
    """Unwrap JSON that arrives as text, or as a string inside an object, up to 3 levels."""
    if depth > 3:
        return value
    if isinstance(value, str):
        t = value.strip()
        if t[:1] in ("[", "{", '"'):
            try:
                return _decode(json.loads(t), depth + 1)
            except ValueError:
                return value
        return value
    if isinstance(value, dict):
        for key in ("names", "items", "result", "value", "data"):
            if key in value:
                return _decode(value[key], depth + 1)
    return value


def _referenced(item):
    for key in ("IsReferenced", "isReferenced"):
        v = item.get(key)
        if v is True or str(v).lower() == "true":
            return True
    return False


def names_from(sc, text):
    """Return (names, parsed, skipped).

    parsed is False when the reply had content but no name list was found.
    skipped counts rows marked IsReferenced: elements of other modules, not this one's.
    """
    data = _decode(sc) if sc is not None else None
    if not isinstance(data, list):
        data = _decode(text)
    if not isinstance(data, list):
        return [], not (text or "").strip(), 0
    out, skipped = [], 0
    for item in data:
        if isinstance(item, str):
            out.append(item)
        elif isinstance(item, dict):
            if _referenced(item):
                skipped += 1
                continue
            n = item.get("Name") or item.get("name") or item.get("objectName")
            if n:
                out.append(n)
    return sorted(set(out)), True, skipped


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--module", required=True, help="eSpaceName, as listApps shows it")
    ap.add_argument("--out", required=True, help="new folder for this snapshot")
    ap.add_argument("--url", default="http://127.0.0.1:41820/mcp")
    ap.add_argument("--timeout", type=int, default=130, help="seconds per call (reads time out at 120 s)")
    a = ap.parse_args()

    if os.path.exists(a.out) and os.listdir(a.out):
        sys.exit("Output folder is not empty: %s" % a.out)
    os.makedirs(a.out, exist_ok=True)

    c = Client(a.url, a.timeout)
    try:
        c.request("initialize", {"protocolVersion": "2025-06-18", "capabilities": {},
                                 "clientInfo": {"name": CLIENT, "version": VERSION}})
        c.notify("notifications/initialized")
    except (urllib.error.URLError, ConnectionError) as e:
        sys.exit("Can't reach %s (%s). Is the MCP server started in Service Studio?" % (a.url, e))

    tpath = token_path(a.url)
    token = get_token(c, tpath)
    retried = [False]
    target_holder = [a.module]

    def call(tool, inner=None):
        nonlocal token
        args = {"sessionToken": token}
        if inner is not None:
            args["input"] = dict(inner, eSpaceName=target_holder[0])
        try:
            return c.call(tool, args)
        except McpError as e:
            if "token" in str(e).lower() and not retried[0]:
                retried[0] = True
                token = get_token(c, tpath, fresh=True)
                args["sessionToken"] = token
                return c.call(tool, args)
            raise

    manifest = {"module": a.module, "takenAtUtc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
                "script": "o11snap.py " + VERSION, "files": {}, "errors": []}

    def write(rel, text):
        p = os.path.join(a.out, rel)
        os.makedirs(os.path.dirname(p), exist_ok=True)
        with open(p, "w", encoding="utf-8") as f:
            f.write(text if text.endswith("\n") else text + "\n")
        kind = rel.split("/", 1)[0]
        manifest["files"][kind] = manifest["files"].get(kind, 0) + 1

    # Which module, and is it open? listOpenModules on contract 2+, listApps on early contract 1.
    rows = None
    for tool, key in (("listOpenModules", "modules"), ("listApps", "apps")):
        try:
            sc, text = call(tool)
        except McpError:
            continue
        rows = (sc or json.loads(text or "{}")).get(key, [])
        manifest["listTool"] = tool
        break
    if rows is None:
        sys.exit("Neither listOpenModules nor listApps answered.")
    rows = [r for r in rows if r.get("isOpen", True) and not r.get("isReference")]
    match = [r for r in rows if a.module in (r.get("tabId"), r.get("key"), r.get("name"))]
    if not match:
        sys.exit("Module %s is not open in Service Studio." % a.module)
    if len(match) > 1:
        sys.exit("Module %s is open in %d tabs. Pass one tabId as --module: %s" % (
            a.module, len(match), ", ".join(str(r.get("tabId")) for r in match)))
    me = match[0]
    target_holder[0] = me.get("tabId") or me.get("key") or me.get("name")
    mtype = me.get("moduleType", "Unknown")
    manifest["module"] = me.get("name", a.module)
    manifest["moduleType"] = mtype
    manifest["moduleVersion"] = me.get("version")
    trad = mtype in ("Traditional", "TraditionalLibrary")
    T = "Traditional" if trad else ""

    def one(tool, rel, inner=None):
        try:
            _, text = call(tool, inner if inner is not None else {"includeJson": "Never"})
            # Some reads wrap their code in {"result": "..."}; unwrap it so diffs are line by line.
            body = _decode(text)
            if not isinstance(body, str):
                body = json.dumps(body, indent=1, sort_keys=True, ensure_ascii=False)
            write(rel, body)
        except McpError as e:
            manifest["errors"].append({"tool": tool, "target": rel, "error": str(e)})

    def each(list_tool, get_tool, folder, list_inner=None):
        try:
            sc, text = call(list_tool, list_inner or {})
        except McpError as e:
            manifest["errors"].append({"tool": list_tool, "error": str(e)})
            return
        names, parsed, skipped = names_from(sc, text)
        if not parsed:
            manifest["errors"].append({"tool": list_tool, "target": folder,
                                       "error": "reply not understood as a name list; first 80 chars: " + (text or "")[:80]})
            return
        manifest.setdefault("nameLists", {})[folder] = len(names)
        manifest.setdefault("skippedReferenced", {})[folder] = skipped
        for n in names:
            one(get_tool, "%s/%s.cs" % (folder, safe(n)), {"objectName": n, "includeJson": "Never"})

    one("getDataModel", "data/DataModel.cs")
    one("getStructures", "data/Structures.cs")
    for kind, tool in (("server", "getServerAction"), ("client", "getClientAction"), ("service", "getServiceAction")):
        each("getActionNames", tool, "actions/" + kind, {"objectType": kind})
    each("getScreenNames" + T, "getScreen" + T, "ui/screens")
    each("getWebBlockNames" + T, "getWebBlock" + T, "ui/blocks")
    each("getThemeNames" + T, "getTheme" + T, "ui/themes")
    each("getEmailTemplateNames" + T, "getEmailTemplate" + T, "ui/emails")
    each("getRoleNames", "getRole", "security/roles")
    for tool, rel in (("getEvents", "logic/Events.cs"), ("getEventHandlers", "logic/EventHandlers.cs"),
                      ("getTimers", "logic/Timers.cs"), ("getIntegrations", "logic/Integrations.cs"),
                      ("getUserExceptions", "config/UserExceptions.cs"),
                      ("getClientVariables", "config/ClientVariables.cs"),
                      ("getSessionVariables", "config/SessionVariables.cs"), ("getLocales", "config/Locales.cs")):
        one(tool, rel)
    each("getScriptNames", "getScript", "config/scripts")

    try:
        sc, text = call("getValidationMessages", {})
        msgs = (sc or json.loads(text or "{}")).get("validationMessages", [])
        keep = [{k: m.get(k) for k in ("id", "type", "message", "ownerPath", "ownerType")} for m in msgs]
        keep.sort(key=lambda m: (str(m.get("type")), str(m.get("ownerPath")), str(m.get("message"))))
        write("validation/messages.json", json.dumps(keep, indent=1))
    except (McpError, ValueError) as e:
        manifest["errors"].append({"tool": "getValidationMessages", "error": str(e)})

    with open(os.path.join(a.out, "manifest.json"), "w", encoding="utf-8") as f:
        json.dump(manifest, f, indent=1)
    total = sum(manifest["files"].values())
    print("Snapshot of %s (%s): %d files, %d read errors -> %s" % (a.module, mtype, total, len(manifest["errors"]), a.out))
    for k in sorted(manifest["files"]):
        print("  %s: %d" % (k, manifest["files"][k]))


if __name__ == "__main__":
    main()
