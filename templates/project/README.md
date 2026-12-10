# <Project>

<One paragraph: what <App> does and who uses it.>

- O11 module(s): <Module>
- Environment: development (<env>)
- Built with Kiro through the Service Studio MCP, using O11 SDD Base.

## Where things are

- `.kiro/specs/`: requirements, design and tasks for each spec. Each change gets its own spec.
- `Lambdas/`: every Model API lambda sent to Service Studio, numbered in the order sent.
- `Reports/`: baseline.md, checks against the acceptance criteria, and `interventions.md`.
  - `Reports/build/`: scripts and working files.
  - `Reports/screenshots/`: browser-check screenshots, in `<date>-<check>/` folders.
  - `Reports/modeldiff/`, if the model diff is on: the diff report and notes for each task. The snapshots themselves are ignored by `.gitignore`.
