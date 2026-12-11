# Contributing

Issues and pull requests are welcome. This is a personal project, so replies may take a while.

- Try changes on your own development environment, never a client or shared one.
- Keep the steering files short and in plain English. A rule that restates the Service Studio MCP contract belongs in `o11-mcp-contract.md` or `o11-spec-workflow.md`, so both can be checked when the contract changes.
- Don't edit `vendor/` by hand. Run `scripts/vendor.sh`; it records the source commits in `vendor/SOURCES.txt`.
- Change the model diff scripts in `kiro/skills/o11-model-diff/scripts/` only with a version bump in its SKILL.md and a note in MODEL-DIFF.md.
- `kiro/skills/servicestudio-ui-macos/` is a copy. Change the master in [servicestudio-ui-macos](https://github.com/michaeldeguzman/servicestudio-ui-macos) and copy it here.
- Never commit `.kiro/settings/mcp.json` or `.kiro/steering/personal.md`, host names, client module names, credentials or screenshots with them.
