---
inclusion: always
---

# Spec-driven development for O11

Applies to any Kiro spec that changes an O11 module through the Service Studio MCP. On O11 there is no Mentor: you write the Model API lambdas yourself, and I review every change in Service Studio's Compare and Merge window. The spec is what keeps those lambdas in scope.

## 1. Baseline first (brownfield)

Most O11 work changes a module that already exists. Before writing requirements.md for a project's first spec, offer to write `Reports/baseline.md` from `O11 SDD Base/templates/project/baseline.md`, using read tools only, outside any edit session: `listOpenModules`, `getDataModel`, `getActionNames`, `getScreenNames` (or the Traditional variants), `getRoleNames`, `getValidationMessages`, and `getDataExposure` with `includeServerSide: true` if the module shows data to anonymous or external users. Never record site property values. Record names, counts and existing patterns (naming, how CRUD wrappers are built, how screens fetch data). Don't paste model code into it.

Every later spec reads baseline.md and updates it in its last task.

## 2. requirements.md

Follow `O11 SDD Base/templates/requirements.md`, or `templates/change-requirements.md` for a change spec. Each acceptance criterion says how it is checked: `Read-back` (a `get*` read proves it), `Browser` (needs the published app), or `BDD` (a BDDFramework test). Ask the model diff and usage questions (see model-diff.md and usage.md) before writing it.

## 3. design.md

Follow `O11 SDD Base/templates/design.md`. Before writing it, read `#o11-architecture` with your file tools. It must contain:

- Where each change goes: module, layer, and why.
- The element plan: one row per element, with create or change, the skill example to lift, and the read tool that verifies it. For each existing element that changes, what `getReferrers` found.
- Manual steps: every dependency I must add in Service Studio, and anything the Model API can't do (see the skill's "Known gaps").
- Merge points: one per task. Publish points: only where I'll be asked.
- Traceability: each AC to the elements and the check that proves it.

## 4. tasks.md

Each task that changes the module is one edit session (a chain), in this order:

1. Manual steps for this task first (for example add a dependency), and wait for me to say they're done.
2. `omlRefreshReferences` if a producer module changed. Only with no edit session open.
3. Model snapshot, before (only if `Model diff` is on). No edit session may be open.
4. Read the elements involved, and `getReferrers` for each existing element that will change.
5. `startOmlEditSession`.
6. Apply, one small lambda at a time. Save each lambda sent, with its exact text, as `Lambdas/<NNN>-<task>-<step>.cs`, numbered in the order sent. Verify each one (see o11-mcp-contract.md).
7. Layout pass on every flow that gained nodes.
8. `getValidationMessages`. No Errors before the merge.
9. Scope check: compare the lambdas in this chain with this task's rows in the element plan. Report anything extra or missing before the merge.
10. `omlMerge`. Tell me what to look at in the Compare and Merge window.
11. `endOmlEditSession`, once the last merge returned `merged: true`. If it reports `discardedChanges: true`, stop and tell me.
12. Model snapshot, after, and the model diff (only if `Model diff` is on).
13. Read-back checks for this task's ACs.
14. Publish: ask me. Only on my yes, `omlPublish`, or I publish from Service Studio.
15. Browser and BDD checks for this task's ACs, after the publish.

Stop for my review whenever a step finds something outside scope.

## 5. Fixes after the first build

A fix is its own chain with the same order. Log it in `Reports/interventions.md` (I-1, I-2 ...) with the lambda file names. Log manual Service Studio work as M-1, M-2, unplanned publishes as U-1, and platform problems (sidecar crash, merge failed, port taken) as P-1.
