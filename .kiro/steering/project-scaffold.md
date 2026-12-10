---
inclusion: always
---
# New project scaffold

When I start the first spec in a project root that has no `Lambdas/` and no `Reports/` folder, propose this structure before writing any spec file. Create nothing until I confirm.

```
<Project>/
  .kiro/steering/project-<name>.md   this project's rules: modules, environment, scope
  .kiro/specs/                       Kiro's specs
  Lambdas/                           every lambda sent to applyModelApiCode: 001-<task>-<step>.cs, 002-...
  Reports/                           checks, baseline.md and interventions.md
  Reports/build/                     scripts and working files
  Reports/screenshots/               browser-check screenshots, in <date>-<check>/ folders
  Reports/modeldiff/                 only if the model diff is on
  Reports/usage.md                   only if the usage record is on
  e2e/                               only if a spec has Browser checks to automate
  .gitignore                         keeps model snapshots and patches out of git
  README.md                          what the app is, its modules and which environment it uses
```

- Show the tree with the real project and module names, then ask: "Create this structure? Yes / No / Change it".
- On yes, create the folders and fill the files from the templates in `O11 SDD Base/templates/project/` (read them with your file tools). Replace `<App>`, `<Project>`, `<Module>` and `<name>`.
- Always create `.gitignore` from `O11 SDD Base/templates/project/.gitignore`. Model snapshots hold model code, which can include integration URLs. If the project already has a `.gitignore`, add only the missing lines, and tell me.
- Add `Reports/modeldiff/` only after the model diff answer is yes, or change specs only for a change spec.
- Add `Reports/usage.md` only after the usage answer is yes.
- On no, create nothing and don't ask again in this project.
- Never overwrite an existing file.
- Ask this before the baseline, model diff and usage questions.
