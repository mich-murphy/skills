# Skills ablation brief

Base: clean `feat/patch-upstream-skills` at `caa7657` (two existing commits over `main` at `7aa8f79`, no PR). Preserve this branch's input-rooted, zero-fuzz patches and lock. Scope: “ablating as much as is justified for each of the skills” except “ignore the bro skil”. No Claude or self-hosted inference, external workloads, or edits to installed skills. Benefit sought: less instruction text without losing correct workflow decisions; identify and retain guidance that demonstrably changes outcomes.

Parent owns the experiment, graders, runs, review, changes, checks and PR. GPT-6.2-sol workers independently inspect disjoint skill families read-only and propose cuts and counterexamples. Pi supports background status and steering. Verify against the actual built package, not installed copies. Acceptance requires isolated paired trials, explicit limits, reviewed outputs, exact correspondence between shipped and measured changes, hooks and flake checks.

## Worker evidence

All five GPT-6.2-sol readers started (observed activity) and stopped normally: `203ecbd8-c856-436` pstack, `f92287de-ea71-40b` local, `827d6df3-268a-495` Hegel, `17a11fd8-5940-4cb` Antithesis, `092dee46-2d87-468` Bombadil. Each inspected the packaged sources and proposed contrast cuts and loss scenarios, not measured outcomes. No write ownership or worker-run gates. No corrections needed.

## Parent decisions

Read all 36 discovery responses. Checked proposed spans against the Nix output. Prefer cutting the Hegel introduction over deleting the blind-review handoff; keep Antithesis Research's output contract and probe its redundant purpose list instead. The three Bombadil skills are executable-guide stubs. Heading removal is a sensitivity probe only. See README for registration and boundaries. The full pilot found shell fences and a high ceiling. Kept literal grading; added multi-action, property review and manifest probes (registrations in README). Source review caught a stale reference in the proposed research trim. Its corrected arm still failed on artifact lists; the narrower Output trim passed. No worker claims used as trial evidence.

## Parent verification

[Results](results.md) records raw-reply locations, regressions, saturation and the six accepted changes. Compared the built package against measured variants and all other in-scope files. Final hook, flake and PR results belong to the delivery commit and its CI run. The experiment does not establish an irreducible minimum or production performance.
