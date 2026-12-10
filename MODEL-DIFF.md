# Model diff (opt-in)

O11 SDD Base can record what each task really changed in the module. A script snapshots the module before the task's edit session and again after it ends, and compares the two by element against the task's scope.

It is opt-in. When Kiro creates `requirements.md` for a new spec, it asks:

> Do you want a model diff for each task?

Answer **Yes, every task**, **Only for change specs** or **No**. Kiro records the answer in `requirements.md` under "Verification", and `design.md` and `tasks.md` follow it.

## Why, when Compare and Merge already shows the change

Compare and Merge shows one merge to one person, once. It leaves no record, and on a long task it is easy to accept something the spec never asked for: an element renamed because its name was taken, or a side effect of a lambda. The model diff writes down what changed, element by element, marks what falls outside the task's rows in the element plan, and lists new validation messages. It is the O11 counterpart of SDD Base's graph diff.

## How it works

`kiro/skills/o11-model-diff/scripts/o11snap.py` connects to the Service Studio MCP server itself, over its HTTP transport, as its own client. It calls only read tools and writes each result to a file: the data model, structures, every server, client and service action, screens, blocks, themes, email templates, roles, events, timers, integrations, scripts, and the validation messages. `o11diff.py` compares two snapshots and writes a report with names and line counts only. Both print counts, never model content, so the module stays out of the chat.

## Cost

- Two connection prompts in Service Studio per task, one per snapshot. The script keeps its session token in the OS temp folder.
- One read per element. A module with hundreds of actions and screens takes a while. Narrow the work to smaller modules, or answer No for very large ones.

## Limits

- Snapshots must be taken with no edit session open, since reads during a session show its working copy.
- Site properties are not read, because on MCP contract 2 the read returns secret default values.
- The data model is one file, so entity changes show as line counts on `data/DataModel`.
- Indexes don't appear in `getDataModel`, so an index change needs a read-back.
- First run against Service Studio (11.55.100, December 2026) found that name lists arrive as JSON text inside a `result` string. 0.1.0 skipped them silently; 0.1.1 reads them, and records any list it can't read as an error.

## Setup

Copy `kiro/skills/o11-model-diff` into `~/.kiro/skills/`, as in the README. The scripts need Python 3.8 or later and nothing else.
