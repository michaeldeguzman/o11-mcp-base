# O11 SDD Base

A Kiro base for changing OutSystems 11 (O11) modules through the Service Studio MCP server, with spec-driven development (SDD).

It is the O11 counterpart of [SDD Base](https://github.com/michaeldeguzman/odc-mcp-base) for ODC. The two work differently. On ODC, Kiro hands the build to Mentor, publishes, and checks the published revision. On O11 there is no Mentor: Kiro writes Model API lambdas itself, through `applyModelApiCode`, and every change waits for your review in Service Studio's Compare and Merge window. So this base puts the spec in charge of the lambdas: each task is one edit session, each lambda is saved, and each merge is checked against the task's scope.

It uses the official skill from [OutSystems/outsystems11-mcp](https://github.com/OutSystems/outsystems11-mcp) and adds steering, templates, an opt-in model diff and a few guardrail hooks. This is not an official OutSystems repo.

## What you get

| File | Loads | What it does |
| --- | --- | --- |
| `.kiro/steering/workspace-layout.md` | Always | Keeps project files in the project root and O11 SDD Base read-only |
| `.kiro/steering/project.md` | Always | Default rules: only the named modules, Reactive Web by default, no extensions, manual review in Compare and Merge, publish only on a yes, dependencies added by hand, made-up data, client environment names redacted |
| `.kiro/steering/o11-mcp-contract.md` | Always | The MCP rules that matter most, for contract 3: contract check, `listOpenModules` and `tabId`, edit sessions, read before write, verify every write, what throws work away |
| `.kiro/steering/o11-spec-workflow.md` | Always | The SDD flow for O11: baseline, requirements, design with an element plan, and the 15-step order of each task |
| `.kiro/steering/project-scaffold.md` | Always | On a new project, proposes `Lambdas/`, `Reports/`, project steering, `.gitignore` and README. Creates them only after you confirm |
| `.kiro/steering/model-diff.md` | Always | Asks whether you want a model diff per task, and makes the spec follow the answer |
| `.kiro/steering/usage.md` | Always | Opt-in: Kiro credits per step in `Reports/usage.md`. Adapted from SDD Base; not yet run on a build |
| `.kiro/steering/o11-architecture.md` | Manual (`#o11-architecture`) | Architecture Canvas layers, validation rules and module suffixes, for design.md |
| `.kiro/steering/o11-testing.md` | Manual (`#o11-testing`) | Read-back, BDDFramework and Playwright checks, and when to use which |
| `.kiro/steering/sftdd.md` | Manual (`#sftdd`) | Spec-First TDD for the Playwright tests in `e2e/` |
| `.kiro/steering/outsystems-ui.md` | Manual (`#outsystems-ui`) | OutSystems UI references in `vendor/outsystems-ui/docs-ai/` |
| `.kiro/steering/service-studio-ui.md` | Manual (`#service-studio-ui`) | Hands the steps the MCP can't do (connect, Manage Dependencies, create app or module) to the servicestudio-ui-macos server on macOS, if installed, and sets it up for Kiro. The server stays a separate repo; its skill is copied into `kiro/skills/servicestudio-ui-macos/` |
| `.kiro/hooks/o11-guardrails.json` | Hook | Reminders after each write and before publish, reference refresh, reset and end of session. Not yet run on a build |
| `kiro/skills/o11-model-diff/` | Skill | Snapshots the module before and after each task through a script, and reports changes by element against the task's scope. See [MODEL-DIFF.md](MODEL-DIFF.md) |
| `kiro/skills/servicestudio-ui-macos/` | Skill | Copy of the skill from the servicestudio-ui-macos repo: playbooks for the Service Studio UI steps on macOS. Needs the servicestudio-ui-macos server from the same repo. When the repo updates the skill, copy it here again |
| `templates/` | | Requirements, change-requirements and design templates, and the files the project scaffold creates |
| `vendor/` | | Read-only copies: the official O11 skill, OutSystems UI `docs-ai`, spec-first-tdd. Filled by `scripts/vendor.sh` |

There is no status watcher, unlike SDD Base. On O11 every tool call returns when its work is done (a merge waits for your review, a publish took 16 s in OutSystems' test), so there is nothing to poll.

## Requirements

- Kiro
- Service Studio 11.55.91 or later, with its MCP server (contract 3 in this base)
- git and bash, for `scripts/vendor.sh`
- Python 3.10 or later, only for the opt-in model diff
- Optional, macOS only: [servicestudio-ui-macos](https://github.com/michaeldeguzman/servicestudio-ui-macos), for the steps the Service Studio MCP can't do

## Setup

Use it as one root of a multi-root Kiro workspace, with your project as the other root.

1. **Service Studio 11.55.91 or later.** Open the module, go to **Edit > MCP Server**, check the port (default 41820) and click **Start MCP Server**. Turn on "Start when Service Studio opens" if you want it every session. Keep the write setting on manual review in Compare and Merge.
2. **Clone into a folder named exactly `O11 SDD Base`.** The steering files read their references by that folder name, because Kiro does not resolve relative file links across workspace roots.
   ```bash
   git clone https://github.com/michaeldeguzman/o11-mcp-base.git "O11 SDD Base"
   ```
3. **Refresh `vendor/` (optional).** The repo already carries the copies listed in `vendor/SOURCES.txt`. To take the latest, run `bash scripts/vendor.sh`. It clones the official O11 skill from upstream main and records the commit in `vendor/SOURCES.txt`. Add `--sdd-base "<path to SDD Base>"` to copy OutSystems UI and spec-first-tdd from SDD Base instead of cloning them.
4. **Install the skills for Kiro.** Copy `vendor/outsystems11-mcp/servicestudio-mcp-oml` and `kiro/skills/o11-model-diff` into `~/.kiro/skills/`. On macOS with the servicestudio-ui-macos server installed, also copy `kiro/skills/servicestudio-ui-macos`. The folder name must match the skill's `name`. Start a new Kiro session afterwards, since skills load when a session starts.
5. **Register the server.** Add it to `~/.kiro/settings/mcp.json`. Kiro uses `url` with no `type` field:
   ```json
   { "mcpServers": { "servicestudio": { "url": "http://127.0.0.1:41820/mcp" } } }
   ```
   `.kiro/settings/mcp.json.example` shows the same entry with the servicestudio-ui-macos server added (disabled until you set its path and host). A workspace `.kiro/settings/mcp.json` is ignored by git, so host names and trust settings in it stay on your machine.
6. **Open the workspace.** Add `O11 SDD Base` and your project folder to one Kiro workspace. Approve the connection prompt in Service Studio when the agent first calls it.
7. **Personal rules (optional).** Copy `.kiro/steering/personal.md.example` to `.kiro/steering/personal.md`, which is ignored by git, and put your own rules there: your server name, your Python, folders not to read.

On your first spec in a new project folder, Kiro offers the project structure, then a baseline of the module, then the model diff and usage questions.

## How a task runs

Each task in tasks.md that changes the module is one edit session:

manual steps, then reference refresh, then snapshot before, then reads and `getReferrers`, then `startOmlEditSession`, then one small lambda at a time (each saved in `Lambdas/` and verified), then flow layout, then validation, then a scope check against the element plan, then `omlMerge` and your review, then `endOmlEditSession`, then snapshot after and the model diff, then read-back checks, then publish only on your yes, then browser and BDD checks.

Acceptance criteria name their check: **Read-back** (a `get*` read proves it, no publish needed), **BDD** (BDDFramework, in a separate `_Tests` module) or **Browser** (Playwright).

## Keeping it current

The Service Studio MCP has a contract number. The vendored skill names the contract it is written for, and the server names its own when Kiro connects. When the server's is higher, the agent offers to update. Then re-run `scripts/vendor.sh`, copy the skill into `~/.kiro/skills/` again, and check whether the change touches `o11-mcp-contract.md` or `o11-spec-workflow.md`. Those restate the contract and must be updated by hand.

This base was written against contract 3 (upstream commit 7b4936f, December 2026). Contract 3 added edit sessions (`startOmlEditSession`, `endOmlEditSession`), module tools (`listOpenModules`, `searchApps`, `openModule`, `closeModule`) and the `getReferrers`, `getDataExposure` and `getObjectByCompoundKey` reads. An older clone of the upstream repo describes `listApps` and a reset that can be undone. Neither is true on contract 3.

## What is not proven yet

- The model diff ran on one end-to-end build (a two-module Reactive app, December 2026). Versions 0.1.1 to 0.1.3 fixed what that run found; see [MODEL-DIFF.md](MODEL-DIFF.md).
- The hooks use Kiro's v1 hook format and have not run on a build.
- Building BDDFramework tests through the Model API is not tried.

## Sources

| Part | Source | Licence |
| --- | --- | --- |
| `vendor/outsystems11-mcp/` | [OutSystems/outsystems11-mcp](https://github.com/OutSystems/outsystems11-mcp), commit in `vendor/SOURCES.txt` | MIT, OutSystems |
| `vendor/outsystems-ui/` (only `docs-ai/` and `LICENSE`) | [OutSystems/outsystems-ui](https://github.com/OutSystems/outsystems-ui) | BSD 3-Clause, OutSystems |
| `vendor/spec-first-tdd/` | [donnieprakoso/spec-first-tdd](https://github.com/donnieprakoso/spec-first-tdd) | MIT, Donnie Prakoso |
| `.kiro/`, `kiro/skills/o11-model-diff/`, `templates/`, `scripts/`, `e2e/`, `MODEL-DIFF.md`, this README | Written by me. The usage record, scaffold and templates are adapted from SDD Base | MIT |
| `kiro/skills/servicestudio-ui-macos/` | Copied from [servicestudio-ui-macos](https://github.com/michaeldeguzman/servicestudio-ui-macos) 0.2.0, written by me | MIT (servicestudio-ui-macos licence) |

Ideas taken from elsewhere: the baseline step borrows from brownfield Spec Kit workflows, which capture a codebase's existing patterns before planning. The layer rules follow OutSystems' Architecture Canvas.

## Contributing

Issues and pull requests are welcome; see [CONTRIBUTING.md](CONTRIBUTING.md). Redact environment host names and client module names before posting anything.

## License

MIT. See [LICENSE](LICENSE). The copies in `vendor/` keep their own licences. OutSystems is a trademark of its owner.
