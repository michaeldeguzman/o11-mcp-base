# Design Document
## Overview
<Two or three sentences: how the requirements will be met in <Module>.>
## Placement
| Change | Module | Layer | Why here |
|---|---|---|---|
| <e.g. Order entity> | <Orders_CS> | <Core> | <Reused by two end-user modules> |
## Element plan
One row per element. Each task in tasks.md takes a set of rows, and its scope check compares the chain with them.

| # | Task | Element (kind/name) | Create or change | Example to lift | Verify with | ACs |
|---|---|---|---|---|---|---|
| E1 | 1 | <entity/Order> | Create | <examples/AddServerEntity.cs> | <getDataModel> | <AC-01> |
## Manual steps
| # | Task | Step in Service Studio | Why the MCP can't | Done by |
|---|---|---|---|---|
| M1 | <1> | <Add Order_CS > Order entity as a dependency of OrdersApp> | <New dependencies aren't supported> | <me \| UI driver> |
## Merge and publish points
- Task <n> ends with one merge. <What to look at in Compare and Merge.>
- Publish after task <n>, only on the user's yes.
## Checks
| AC | Check | Proven by |
|---|---|---|
| AC-01 | Read-back | <getDataModel shows Order.Status as a Text(50)> |
## Model diff
<If on: "Each chain uses the o11-model-diff skill. Scope file per task: Reports/modeldiff/scope-task<n>.txt, listing the E rows of that task." If off: the sentence from model-diff.md.>
## Risks
- <Known gaps from the skill that touch this design, e.g. block stylesheet edits that don't publish reliably.>
