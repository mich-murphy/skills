# Default GenAI and migration follow-up

## Registration: duplicate content-capture question

“Include the genai skill as standard” decides inclusion, not the measured effect. “Minimal change to upstream” limits this ablation to one redundant instruction: the second ask can contradict an existing decision. Keep all seven guides. At `a33cb74`, freeze the deployed portable skill, including conditional convention and conversation handling and error redaction. Keep `.#genai` compatible. Do not change the provider examples into requirements.

Using the original runner and [selection protocol](README.md), compare the same loaded pair plus (a) full GenAI, (b) GenAI minus the repeated ask, or (c) no GenAI. Three rotated repetitions on GPT-6.2-sol low via Pi 1.10.0 after a separate full pilot. The original selection replies exposed redundant flushes, assumptions about sessions and incomplete fixtures. Reuse six implementation cases with full SDK fields and lifecycle checks. Also remove the consent decision on three distinct operations; require a single pre-implementation question about content. Check wording manually for false positives. All nine positive and negative controls behaved as expected before collection.

Report all assignments, missing responses as failures with separate infrastructure accounting, 95% task-clustered intervals on means and paired differences, and paired wins/losses. No adoption on missing responses. No allowed loss: remove the redundant ask only if the single-ask arm loses no full passes, the consent question is retained, and the absent arm loses on at least two tasks. This is a bounded regression check, not a claim of equivalence. No changes based on a saturated tie alone. No tests of references by the inference arms.
