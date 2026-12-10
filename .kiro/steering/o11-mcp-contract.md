---
inclusion: always
---

# Service Studio MCP: the rules that matter most

A short restatement of the servicestudio-mcp-oml skill, written for MCP contract 3. Read the skill's SKILL.md in full before the first write of a session. The skill wins if this file disagrees with it, and a tool's live description wins over both.

## Contract and session

- Check the contract first. The server's instructions (or `createSessionToken`'s description) say `MCP contract <N>`. If it is higher than the installed skill's, tell me and offer to update the skill. If it is lower, follow the skill's `reference/contracts.md`.
- Before calling `createSessionToken`, tell me to approve the prompt in Service Studio. Call it once and reuse the token for the whole session, including after reconnects. Every tool except `listOpenModules` takes `{ "input": { ... }, "sessionToken": "<token>" }`.
- Writes are a Beta Feature. Before the first write in a conversation, say so and share https://www.outsystems.com/legal/beta-features-agreement.

## Choosing the module

- `listOpenModules`, then pass the row's `tabId` as `eSpaceName`. On early contract 1 builds it is `listApps`.
- Open a module (`searchApps`, `openModule`) only if the project steering names it and I asked for work on it. Close only what you opened (`closeModule`), after ending its edit session.

## Reading

- Read before you write: the matching `get*` tool (always `includeJson: "Never"`), and a pattern from the skill's examples/.
- Before changing or deleting an existing element, call `getReferrers` for it and say what uses it. A Public element can also be used by other modules, which `getReferrers` can't see.
- Never read out, print or copy a secret site property's default value.

## Writing

- Edit session: `startOmlEditSession` once per module before the first `applyModelApiCode`, and `endOmlEditSession` after the last `merged: true`. If a session is already open and you didn't start it, ask me before ending it, and don't apply on top of it.
- While a session is open, reads show the working copy, not my later edits in Service Studio. If I say I changed something by hand, merge, end the session and start a new one.
- A lambda is a full `eSpace => { ... }` that never calls `eSpace.Save`, ends with `}`, and uses only the Model API. Probe with `throw new Exception("PROBE:" + s);`. Keep lambdas small: one element, or one closely related group.
- After each write, check that `exceptionMessage` is empty, `mutatedOmlPath` is not empty, and `validationMessages` has no `type` "Error" (case-insensitive). Then read the element back, including its `.Name`, since taken names are silently suffixed.
- All three fields empty means the sidecar crashed. Bisect with `PROBE:ok`, one risky member per call. Don't retry the same lambda.
- Every action flow that gained nodes gets a layout pass before the merge.
- Merge with `omlMerge` and the latest `mutatedOmlPath`. Trust `merged` on the first response. A merge doesn't end the session.
- `merged: false`: ask me what the Service Studio dialog says before doing anything else.
- `omlReset`, `endOmlEditSession` with unmerged edits, and `omlRefreshReferences` with unmerged edits all throw the edits away for good. Ask me first, and merge first if the work may be wanted.
- `omlRefreshReferences` only outside an edit session.
- `ConnectionRefused` or `OML_TOOL_HOST_FAILURE`: the server isn't started or no module is open. Ask me; don't retry the lambda.
