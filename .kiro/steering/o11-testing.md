---
inclusion: manual
---

Use when a spec has `BDD` or `Browser` checks, or when choosing how to check an acceptance criterion.

## Pick the cheapest check that proves the criterion

1. Read-back: a structural fact (an entity has an attribute, an action has an input, a role exists). A `get*` read after the merge proves it. No publish needed.
2. BDD: server-side behaviour (validation, calculations, status changes). BDDFramework tests in a separate `<App>_Tests` module, which consumes public server actions. BDDFramework Client Side covers public client actions in Reactive and Mobile modules.
3. Browser: what a user sees and does. Playwright tests in e2e/, run against the published app in a development environment. Follow `#sftdd`: write the failing test first.

## Rules

- BDDFramework is a Forge component and is not supported in production environments. The `_Tests` module and its dependency stay out of any LifeTime deployment to production.
- Adding BDDFramework and the tested actions as dependencies is a manual step (Manage Dependencies).
- Building BDD test screens through the Model API is not yet proven in O11 SDD Base. Propose the scenarios in Gherkin in the spec; build them by lambda only if I ask, and log the result.
- Run BDD suites through their test page or REST endpoint from a script in Reports/build/, and record pass and fail counts per scenario.
- Use made-up data only. Tests that create records clean them up.
