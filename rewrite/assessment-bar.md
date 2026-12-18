# Smithy Nupp assessment bar

The guide's `rules.md` "Assessment bar" section says how
`smithy-nupp-rewrite-validate-architecture` holds the new SDK to the old SDK's locked
assessment, with the baseline [assignment.md](assignment.md) names. It
runs once, at the end; the checkpoints don't run it.
`assessment_bar.py bar` reads this file.

## Gaps

A MUST gap the owner signed off is `one-way door`, and its reason links
the owner's merged decision. A SHOULD miss is `miss`, with its reason.

| Clause | Disposition | Reason |
| --- | --- | --- |

## Probes

One row per scored clause with a `probe_needed` reason in the guide's
clause map, naming the oracle test that answers it and its result:
`pass`, `fail` or `not-run`.

| Clause | Oracle | Result |
| --- | --- | --- |
