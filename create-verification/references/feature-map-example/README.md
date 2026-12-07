# Notes verification map

Read this index, then use the matching feature file.

## Baseline

- Launch Notes at `http://127.0.0.1:4173` with `NOTES_DATA_DIR=/tmp/notes-verify-$RUN_ID`.
- Seed notes titled `Quarterly plan` and `Grocery list`.
- Put `control-notes` and `notes` on `PATH`.
- Run `control-notes doctor` and require the expected URL, data directory, and build.
- Drive only instances that this run started.

## Conventions

- Prefer ARIA roles and names over CSS selectors.
- Run browser actions with `control-notes browser` and terminal actions with `control-notes cli -- <command>`.
- Restore seeded data after a mutation and keep proof artifacts.

## Proof

- UI proof: an ARIA snapshot and a screenshot.
- Terminal proof: the command, stdout, stderr, and exit code.
- Mutation proof: a second, read-only view of the stored value.
- Record the feature ID and entry point with each artifact.
- Report an unreachable entry point as unverified, with the unmet precondition.

## Features

- [Create a note](./create-note.md)
- [Search notes](./search.md)
