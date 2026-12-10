---
inclusion: always
---
# Model diff (opt-in)

Applies to any spec that changes an O11 module through the Service Studio MCP.

## Ask once, when creating requirements.md

Before writing requirements.md for a new spec, ask:

"Do you want a model diff for each task? A script snapshots the module before the chain and after the merge, and compares them, to report anything outside this task's scope. The model stays in files, not in the chat. Each snapshot connects to Service Studio, so you approve one connection prompt per snapshot (two per task)."

Options: Yes, every task / Only for change specs / No.

For a change spec, ask again and suggest the parent spec's answer.

Record the answer in requirements.md under "Verification", as one line:

Model diff: yes | change specs only | no

Do not ask again for the same spec unless I change it.

## If yes, or change specs only and this is a change spec

- design.md gets a short "Model diff" section that names the o11-model-diff skill and the scope file for each task.
- Each chain in tasks.md gets "Model snapshot, before" (step 3) and "Model snapshot, after, and model diff" (step 12), as in o11-spec-workflow.md. Both run with no edit session open.
- Follow the o11-model-diff skill. Never read a snapshot or a patch into the chat. Read only the diff report the script writes.

## If no

- A main spec whose answer is 'change specs only' follows this section.
- No snapshot steps.
- design.md states: "Changes are verified by the per-lambda checks, my review in Compare and Merge, and the acceptance criteria. Changes outside this spec's scope may not be detected."
