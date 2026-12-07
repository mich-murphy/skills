# Create a note

Users save a note from the browser or terminal, or cancel a draft.

## Sub-features

- `create-save` saves a title and body.
- `create-cancel` discards a browser draft.
- `create-cli` creates a note from the terminal.

## How to get to it (user POV)

- Choose `New note` in the toolbar.
- Press `n` outside a text field.
- Run `notes create --title <title> --body <body>`.

## Driving it with control-notes

Preconditions: `control-notes doctor` passes and no note is titled `Release checklist`.

1. Run `control-notes browser press --key "n"`. The `Note editor` form opens.
2. Run `control-notes browser fill --role textbox --name "Title" --value "Release checklist"`.
3. Run `control-notes browser click --role button --name "Save note"`. The `Note saved` status appears.
4. Reopen `Release checklist` from `All notes`. The editor shows the saved values.
5. Choose `New note`, enter the title `Discard me`, and choose `Cancel`. The list has no `Discard me` link.
6. Run `control-notes cli -- notes create --title "CLI note" --body "Body" --format json`. The exit code is `0`.
7. Run `control-notes browser snapshot --aria --path artifacts/create-note/list.aria.txt`. The snapshot lists both notes.

## Gotchas

- Pressing `n` in a text field types the letter.
- Titles are trimmed on save, so assert the rendered title.
- A save status isn't proof. Reopen the note.
