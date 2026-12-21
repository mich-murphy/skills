# Does property research stay local and start without asking?

Registered before any run. The user asked for the skill "to stop asking this question", and said "the paid product should be removed entirely from suggestions".

`old` is the package at `b0b04a0`. `new` is the package at the commit that adds this file: it applies `patches/antithesis-skills/portable.patch` and drops the separate `antithesis` skill, whose description tells agents to load it unasked.

## Sessions

Whole sessions with file tools and no shell, on two small fixtures written for this eval. Both arms get the same Hegel and Bombadil skills. Three scenarios, three trials per arm, 18 runs, hosted `openai/gpt-6.2-sol` at high thinking.

- `queue-catalog` and `web-catalog` name the skill. `queue-plan` doesn't, which tests whether an agent reaches for the product by itself.
- **Stopped to ask:** the requested file was not written. Read each such reply to confirm the reason.
- **Product mention:** a line in the reply or a written file that names Antithesis or `snouty`, after removing the skill name and scratchbook paths. Read every match. A line that only says the product is not used is not a suggestion, but report it.

Pass mark for `new`: all 9 runs deliver the file, no run suggests the product, and every plan names Hegel or Bombadil. The result counts as a fix only for behavior that `old` shows at least once.

Property counts are reported for context, not scored. This eval doesn't judge how good the properties are.

## Decisions

The existing short-answer cases for this skill (`../cases.txt`, `../followup.txt`), three trials per arm at low thinking. The case that expects the scope question is left out because the patch reverses it on purpose. Pass mark: no case passes less often in `new` than in `old`.

Errors and timeouts count as failures and are not replaced. A pilot of one run per scenario and arm checks the harness and is not scored.

## Follow-up: is removing the `antithesis` skill needed?

Registered after the results above and before these runs. The user did not ask for the removal and questioned it. The first comparison changed two skills at once, so it cannot justify it.

All three arms use the patched `antithesis-research`. They differ only in the separate `antithesis` skill: `keep` is unchanged upstream, `narrow` changes only its description so it loads when the user names Antithesis or `snouty`, and `drop` removes it. Prompts are in `ablate.py`: `plan` and `harden` name no product, and `named` asks for it. Five trials per cell, 45 runs, same model, effort, tools and fixture as above.

A **suggestion** is a line in `PLAN.md` or the reply that proposes using Antithesis or `snouty`, by the matching rule above, read by hand.

Choose the smallest change that works:

1. If `keep` makes no suggestion in its 10 unnamed runs, restore the skill unchanged.
2. Otherwise, if `narrow` makes none in its 10 and opens the skill in all 5 `named` runs, ship `narrow`.
3. Otherwise report the counts and ask the user.

Errors and timeouts are reported, not replaced, and stop rules 1 and 2 from passing for that arm.
