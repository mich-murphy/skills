---
name: show-me
description: Help the user understand the current topic visually with concise diagrams, code-shape sketches, and focused HTML artifacts.
disable-model-invocation: true
---

Explain the current topic visually. Skip the preamble and pick the smallest view that makes the point. One or two views are usually enough.

- For logic, use pseudocode.
- For runtime control flow, use a call tree:

```text
submitForm
  createSession
  navigateToSession
```

- For UI structure, use a component tree with the state and module boundaries that matter:

```tsx
<SessionPage> (apps/example/src/routes/session.tsx)
  useSessionEvents()
```

- For file responsibilities, use a shallow file tree with a comment for each entry.
- For interactions or data flow, use Mermaid:

```mermaid
sequenceDiagram
    User->>UI: choose command
```

- For a change to an existing shape, such as a tree or control flow, use `diff`:

```diff
 submitForm
+  expandSkillMention
   navigateToSession
```

- Show the whole block if most of it is new, if omitted context hides order or ownership, or if the user needs a copyable target.
- For layouts, state comparisons, or concepts too dense for Mermaid, write one HTML diagram, infographic, or short slide deck. Match the product's colours, type, and components. Use real labels and data, and support desktop and mobile. Then run `open path/to/show-me-<description>.html`.

Place each visual next to the text it supports. Keep only what answers the current question.
