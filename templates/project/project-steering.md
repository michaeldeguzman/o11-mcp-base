---
inclusion: always
---

- This project changes the O11 module(s): <Module> (<moduleType>). Environment: <env>, development only.
- Only change these modules. Read other modules only if they are loaded as references.
- Save every lambda sent to applyModelApiCode as a numbered file in `Lambdas/` (001-<task>-<step>.cs, ...), with the exact text sent, before reading the result.
- Write checks and reports in `Reports/`. Log every fix after the first build, any manual work in Service Studio, and any platform problem in `Reports/interventions.md`.

## Browser checks

- Read a result only after loading has settled. An empty table and a table still loading can look the same.
- To test a user without a role, use a separate test user without the role.
- Do not write test users' emails or other personal details in reports.
- Save screenshots in `Reports/screenshots/<date>-<check>/`, numbered in the order taken.
