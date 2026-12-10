# Model diff notes: task <n>, <short task name>

States only what the diff report shows. Anything else is marked "inference". The lambdas' intent comes from the spec and from Lambdas/, not from the module.

- Spec: `.kiro/specs/<spec>/`, task <n>
- Lambdas in this chain: `Lambdas/<NNN>` to `Lambdas/<NNN>`
- Merge: `merged: true` at <time UTC>. Accepted in full | in part (what was left out, as I said)
- Report: `Reports/modeldiff/task<n>-diff.md`

## Scope check (before the merge)
<"Matches the element plan", or each lambda that touched an element outside the task's rows, and each planned row with no lambda.>

## In scope
<Each in-scope change, one line, with the design.md row (E<n>) it belongs to.>

## Out of scope
<Each out-of-scope change, what it is, and the likely cause: a name suffixed because it was taken, a side effect of a lambda (inference), or a change made by hand in Service Studio. "None" if none.>

## Plan vs diff
- In the plan, not in the diff: <rows with no change, and why>
- In the diff, not in the plan: <same as Out of scope, or "None">

## Validation
<New and resolved messages. Any new Error blocks the publish.>

## Decision
<Publish | Fix first (I-n) | Reset and redo>, decided by <user>.
