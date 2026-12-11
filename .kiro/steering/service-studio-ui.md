---
inclusion: manual
---

# Service Studio UI steps with the servicestudio-ui-macos server (macOS)

Use only if the servicestudio-ui-macos server (named ss-vision-mcp before 0.2.0) and its skill of the same name are installed, and I ask for UI steps. This base carries a copy of the skill in `O11 SDD Base/kiro/skills/servicestudio-ui-macos/`. Read that skill's SKILL.md before the first UI step. It covers what the Service Studio MCP can't do. On Windows, or without servicestudio-ui-macos, these steps stay manual for me.

## Which tool does which step

| Step | Use |
|---|---|
| Read, change, validate, refresh references, publish | Service Studio MCP, always |
| Open or close a module | Service Studio MCP `searchApps`, `openModule`, `closeModule` when the server lists them (Service Studio 11.55.99 or later). The UI driver's Flow B and Flow E only when they don't, or for a tab the MCP didn't open |
| Connect to an environment | UI driver, Flow A. I sign in myself |
| Add or remove a dependency (design.md's manual steps) | UI driver, Flow C, then confirm in the model with an MCP read |
| Remove unused dependencies | UI driver, consent flow in Flow C |
| Create an application or module | UI driver, Flow F, only with my yes to the exact names |
| Show an element in the editor | UI driver, Flow H, only when I want to see it |

## Rules that tie it to the spec

- Every UI step is a manual step in the spec. design.md lists it in "Manual steps" with "Done by: UI driver", and Reports/interventions.md logs it as M-n with what was clicked and the result. Don't write environment host names.
- UI steps happen before `startOmlEditSession` or after `endOmlEditSession`, never while an edit session is open. A working copy can't see UI changes, and a merge could undo them.
- After Manage Dependencies, the module is unsaved in Service Studio. Confirm the new references with an MCP read before the task's edit session starts.
- Never use the UI driver's Refresh or "Refresh all open Consumers" in place of `omlRefreshReferences`. The menu refresh can change other open modules.
- Never let the UI driver accept a Compare and Merge, answer the MCP connection prompt, choose Don't Save, or publish. Those stay with me.
- Save on Service Studio's close prompt does not save to the server. It opens a macOS save panel and writes a local `.oml` copy (Downloads by default). Before choosing it, check whether the changes are already published and ask me whether I want that copy and where. Log the file's folder in Reports/interventions.md without user or host names, and keep it outside the project.
- If the servicestudio-ui-macos server reports `actions_blocked`, tell me and stop. Never offer to change `SS_ALLOWED_ENVS`, `SS_TRUSTED_ENVS` or any MCP configuration.
- The UI driver's Allow dialogs only protect anything if Kiro has no other way to drive the Mac. Don't run `osascript`, `cliclick` or `peekaboo`, and don't edit MCP settings files.

## Setup for Kiro

`scripts/install.sh` in the servicestudio-ui-macos repo builds the server and, when Kiro is installed, copies the skill to `~/.kiro/skills/`. It registers the server with Claude Code only. For Kiro:

- Build it (`swift build -c release`) and add it to `~/.kiro/settings/mcp.json`:
  ```json
  { "mcpServers": { "servicestudio-ui-macos": {
      "command": "<path>/servicestudio-ui-macos/.build/release/servicestudio-ui-macos",
      "env": { "SS_ALLOWED_ENVS": "<your dev host>" } } } }
  ```
  Add `"SS_TRUSTED_ENVS": "<your personal host>"` only for a personal test environment. `"SS_TRUSTED_ACTIONS": "<your personal host>"` also skips the Allow dialog for Create App, Create Module and Don't Save there; Publish, Merge, Delete and Remove always ask. A workspace `.kiro/settings/mcp.json` overrides the user one and is ignored by git here, so trust settings in it stay on your machine. Edit these files yourself: keep agent edits to `.kiro/settings` denied in Kiro's permissions.
- Copy `O11 SDD Base/kiro/skills/servicestudio-ui-macos` (or `skill/servicestudio-ui-macos` from the servicestudio-ui-macos repo, if newer) into `~/.kiro/skills/`.
- Give Screen Recording and Accessibility permission to Kiro, since Kiro starts the server.
- Keep shell commands on approval in Kiro, and don't add desktop automation MCP servers to the same workspace. Kiro doesn't read the Claude Code deny rules that install.sh adds.
