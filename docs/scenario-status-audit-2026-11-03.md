# Scenario ledger recount — 2026-11-03

The current ledger has 122 unique scenario IDs. Normalized full acceptance
remains **13 PASS / 43 PARTIAL / 51 OPEN / 15 other**. `REFERENCE PASS` is a
sub-check, not a full scenario pass; two such rows remain `PARTIAL`. The 15
“other” rows are composite, inventory, or user-directed entries, not completed
tests.

An exact-cell scan of every scenario table row found 122 unique IDs and no
duplicates. The 43 per-ID `PARTIAL` entries were cross-checked against the
post-reset audit list; all 43 are still present. The count agrees with the
detailed per-ID audit in
[`scenario-status-audit-2026-10-28.md`](scenario-status-audit-2026-10-28.md)
and the post-package-2 recount recorded in
[`specification-completion-plan.md`](specification-completion-plan.md).
No scenario is promoted solely because its CFG function reached `F=178/178`.
The final function batch added local seeded evidence, not missing end-to-end,
natural-caller, physical-signal, or clone-acceptance evidence. Delta: **0
scenario status changes**.

Natural-only gaps already accepted as Tier B stay explicitly linked to their
OQs. This recount does not bulk-downgrade unrelated incomplete scenarios:
`OPEN-QUESTIONS.md` still contains Tier-A obligations, so treating every
remaining scenario as accepted would contradict the active risk ledger.

Detailed `PARTIAL` IDs and normalization rules are in the linked 2026-10-28
audit.
