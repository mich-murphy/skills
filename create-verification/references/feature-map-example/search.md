# Search notes

Users find notes by title or body text and can tell no matches from a failed search.

## Sub-features

- `search-match` returns title and body matches.
- `search-empty` shows an empty state for no matches.
- `search-clear` restores the recent-notes view.
- `search-cli` returns matches from the terminal.

## How to get to it (user POV)

- Choose `Search` in the toolbar.
- Press `/` outside a text field.
- Run `notes search <query>`.

## Driving it with control-notes

Preconditions: `control-notes doctor` passes and `Quarterly plan` has the body `Draft budget`.

1. Run `control-notes browser click --role button --name "Search"`. The `Search notes` dialog opens.
2. Run `control-notes browser fill --role searchbox --name "Search notes" --value "budget"`. Results include `Quarterly plan` and exclude `Grocery list`.
3. Close the dialog and run `control-notes browser press --key "/"`. The same dialog opens.
4. Fill the searchbox with `volcano`. The `No matching notes` status appears.
5. Run `control-notes browser click --role button --name "Clear search"`. The `Recent notes` region returns.
6. Run `control-notes cli -- notes search "quarterly" --format json`. The exit code is `0` and stdout has one `Quarterly plan` object.
7. Run `control-notes browser screenshot --path artifacts/search/results.png` with results visible.

## Gotchas

- Pressing `/` in a text field types the character.
- Results are debounced. Wait for the list or empty status, not a fixed delay.
- Archived notes are hidden unless `Include archived` is on.
- `notes` defaults to human-readable output. Use `--format json` for assertions.
