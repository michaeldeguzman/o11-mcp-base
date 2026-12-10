---
inclusion: manual
---

Use when writing design.md, or deciding which module a change belongs in. These are the Architecture Canvas (3 Layer Canvas) conventions as commonly applied in O11. Where the project steering or the existing modules (Reports/baseline.md) follow a different convention, follow the project.

## Layers

- End-user: screens and user flows for one group of users. No reusable services.
- Core: reusable business services around one concept: entities, business rules, CRUD wrappers, reusable blocks.
- Foundation: business-agnostic services: themes, UI patterns, integration wrappers, technical libraries.

## Validation rules (strong references: actions, blocks, entities)

- No upward references: Foundation never references Core or End-user; Core never references End-user.
- No side references between End-user modules. Link between them with screen destinations, not shared blocks.
- No cycles between Core or Foundation modules.
- Loose references (service actions, screen destinations) are allowed across the rules above, but say so in design.md.

## Module suffixes

`_CS` core services, `_BL` business logic, `_IS` integration services, `_Th` theme, `_Pat` UI patterns, `_Lib` library, `_API` exposed API, `_Sync` synchronisation, `_Tests` tests. End-user modules usually have no suffix, since the module name is in the URL. AI Mentor Studio and Discovery classify modules by these suffixes, so a module without one may be reported in the wrong layer.

## Rules for the design

- Expose core entities read-only. Writes go through public CreateOrUpdate and Delete server actions in the `_CS` module, which also hold the validation.
- Make an action public only if another module consumes it, or a `_Tests` module tests it.
- If the right place for a change is a module that isn't open, say so in design.md and stop. Each module is its own chain and its own merge. I open the module in Service Studio.
- A new reference between modules is a manual step (Manage Dependencies), listed in design.md.
- After a merge that adds references, I can run AI Mentor Studio; the agent can't. Record its findings in the task's report if I give them.
