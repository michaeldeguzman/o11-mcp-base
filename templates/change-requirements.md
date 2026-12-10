# Requirements Document
## Introduction
This spec is a change to the module <Module>. It <one sentence: what it adds or changes>.
`.kiro/specs/<main-spec>/requirements.md` stays the source of truth, if there is one. This spec describes only what changes. Requirement and AC numbering continues from that document (it ends at Requirement <N> and AC-<NN>). AC-01 to AC-<NN> must still pass after this change.
If there is no main spec (the module was built before O11 SDD Base), Reports/baseline.md is the reference, and numbering starts at 1.
## Glossary
Terms not listed here keep their meaning from the main requirements.
- **<New term>**: <Definition.>
- **<Existing term>** (changed): <What changes.>
## Requirements
### Requirement <N+1>: <Name>
**User Story:** As a <role>, I want <goal>, so that <reason>.
#### Acceptance Criteria
1. AC-<NN+1> (<short label>): Given <state>, When <action>, Then <observable result>.
   - Check: <Read-back | BDD | Browser>. <How.>
## Out of scope
- <Existing elements this change must not touch.>
## Verification
Model diff: <yes | no> (the main spec's answer is the default)
Usage: <yes | no> (the main spec's answer is the default)
## Last task
Update `.kiro/specs/<main-spec>/requirements.md`, if there is one, and Reports/baseline.md with this change. Keep this change spec as the record of what changed and why.
