---
name: o11-model-diff
description: 'Snapshot an OutSystems 11 module through the Service Studio MCP before a chain and after its merge, and compare the two by element, to report anything outside the task scope. Use in a Kiro spec that changes an O11 module, only when requirements.md says "Model diff: yes" (or "change specs only" for a change spec), or when the user asks. Snapshots go to files through a script; never read them into the chat. Not for ODC (use odc-graph-diff).'
license: MIT
metadata:
  version: "0.1.3"
  author: Michael de Guzman
  origin: O11 counterpart of odc-graph-diff in SDD Base. Not part of the OutSystems skill. First run against Service Studio 11.55.100 on 10 Dec 2026 (Employee Catalog O11, task 2) found the name-list bug fixed in 0.1.1.
---

# Model diff for O11

On O11, every change already passes my review in Service Studio's Compare and Merge window. That window shows one merge at a time and needs a person to read it. The model diff gives the spec a written record: what each task changed, by element, checked against the task's scope, with the validation messages before and after.

The script `scripts/o11snap.py` connects to the Service Studio MCP server itself, over its HTTP transport, and saves the output of the read tools to files. `scripts/o11diff.py` compares two snapshots. Both use Python 3.8+ and the standard library only, and both print counts, never model content.

## Costs and limits

- Each snapshot opens its own MCP connection, so Service Studio asks me to approve it: two prompts per task. The script keeps its session token in the OS temp folder, never in the project.
- A snapshot reads every action, screen and block one by one. On a large module that is hundreds of read calls of a few seconds each. For a large module, ask me whether to narrow it with a smaller module or skip it.
- While an OML edit session is open on the module, every caller's reads return its working copy, not the live module. Take the before snapshot before `startOmlEditSession`, and the after snapshot after `endOmlEditSession`.
- The script never reads `getSettings`: on MCP contract 2 it returns secret site property defaults. Site property changes don't show in the diff; check them with a read-back if a task changes one.
- If I rejected changes in Compare and Merge, the diff shows only what I accepted. That is the point: it records what is really in the module.
- Elements are compared as the read tools return them (Model API code). The data model is one file, so entity changes show as line counts in `data/DataModel`, not per entity.
- `getDataModel` does not print indexes (seen on Service Studio 11.55.100). An index a task adds or changes doesn't show in the diff: prove it with a read-back (`getSerializedObjectByNameAndType`, or a throw-probe) and say so in the notes.
- A name list the script can't read is recorded in the manifest's `errors` (since 0.1.1), and the report counts it as a read error. Before 0.1.1 such a list was skipped silently, so roles, actions and screens could be missing from a diff with no warning. Since 0.1.2, reads that wrap their code in `{"result": "..."}` (such as `getTimers`) are unwrapped, so their files diff line by line. Compare only snapshots taken by the same script version; the report warns when they differ. Since 0.1.3, rows marked `IsReferenced` (elements of referenced modules such as OutSystemsUI or System) are skipped and counted per list under `skippedReferenced` in the manifest. Before 0.1.3, a Reactive module's snapshot read hundreds of referenced actions one by one and could run past a 10-minute timeout.

## Steps, for each chain

1. **Scope file.** Before the chain, write `Reports/modeldiff/scope-task<n>.txt` from the task's rows in design.md's element plan. One element per line, as a snapshot path without `.cs`: `data/DataModel`, `actions/server/CreateOrder`, `ui/screens/OrderDetail`, `security/roles/Supervisor`. A trailing `*` matches a prefix. Changes to `data/DataModel` count as in scope only if the task changes entities or structures.
2. **Before.** With no edit session open, run:
   `python3 "O11 SDD Base/kiro/skills/o11-model-diff/scripts/o11snap.py" --module <Module> --out Reports/modeldiff/snapshots/task<n>-before`
   Tell me to approve the prompt in Service Studio. Use the Python the personal steering names, and the port my config uses if it isn't 41820 (`--url`).
3. Run the chain: edit session, lambdas, merge, end of session (o11-spec-workflow.md, steps 4 to 11).
4. **After.** Once `endOmlEditSession` returned `ended: true`, run the same command with `--out Reports/modeldiff/snapshots/task<n>-after`. Pass the module's `tabId` as `--module` if it is open in more than one tab.
5. **Diff.**
   `python3 ".../o11diff.py" Reports/modeldiff/snapshots/task<n>-before Reports/modeldiff/snapshots/task<n>-after --scope Reports/modeldiff/scope-task<n>.txt --report Reports/modeldiff/task<n>-diff.md --patch Reports/modeldiff/task<n>.patch`
   Exit code 2 means at least one change is out of scope.
6. **Notes.** Read only the report, never the snapshots or the patch. Write `Reports/modeldiff/task<n>-notes.md` from `templates/notes.md`. If you need to see one change in detail, ask me first, then read only that element's hunk from the patch.
7. **Stop for review** if anything is out of scope, a new validation Error appears, or the snapshots have read errors on elements in scope. Don't publish until I say.

The snapshot folders and patches are ignored by the project's `.gitignore`. They can hold integration URLs and other values that may name client environments.
