---
name: no-comments
description: "Review code comments for smells and relevance, and remove any that aren't clearly justified."
disable-model-invocation: true
---

# No comments

Review every comment in the codebase. Keep only these:

- Legal or license headers.
- Non-obvious behaviour forced by an external dependency, platform, vendor, or protocol that the project can't change. For a surprise in the project's own code, remove the comment and report a rename, extraction, type, or redesign that makes the code obvious.
- Lint suppressions for a faulty, pedantic, or style-only rule.
- Doc comments that define a public API contract.
- Issue or RFC links that explain a constraint the code can't express.

Treat `eslint-disable`, `@ts-ignore`, `@ts-expect-error`, and similar suppressions as smells. Look up the rule. If it protects correctness or safety, remove the suppression and report the exact symbol it hid.

Treat `IMPORTANT`, `do not remove`, `too risky`, `fine for now`, and long justifications as smells. Read the nearby code first. If the claim isn't obvious there, search the codebase for a proven exception. Without one, remove the comment.

Edit comments only; never change other code. Report each touched file, the deletion count, the skipped comments, and the refactor targets.
