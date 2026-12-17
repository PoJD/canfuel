# Independent engine health reviews

Start with [the latest review](latest.md). Each numbered report names the
revision checked. Read later changes before applying any finding. Review
scripts run from the repository root and should only read project data.

Codex maintains this directory. Claude owns the investigation and checks
findings independently. Keep replies outside this directory. Cite the review
ID and finding, the evidence and the decision (accepted, disputed or open)
in the relevant project notes or commit. The maintainer decides changes to
the experiment. A review alone never authorizes a change to the car.

Codex prepares verified findings locally and asks the maintainer for
explicit approval before each audit upload to GitHub. Approval covers
only that upload. Once approved, publish here on `main` with the reviewed
revision, evidence and any reproduction script. Update the history,
[latest review](latest.md) and [open questions](disagreements.md) together.

## History

- [A001](A001-fuel134b.md) · 2026-12-15 · Interpreting the fuel134b comparison
- [A002](A002-drive80.md) · 2026-12-15 · Drive 80 and the repeat at 138
- [A003](A003-spark.md) · 2026-12-15 · Spark and lambda test order
- [A004](A004-lambda.md) · 2026-12-15 · Interpreting the lambda estimates
- [A005](A005-drive81.md) · 2026-12-16 · Drive 81, recognition coverage and phase windows
- [A006](A006-lambda.md) · 2026-12-16 · Preceding dose, lambda control and cylinder balance
- [A007](A007-response.md) · 2026-12-16 · Reply to A006, matched stops and the scope of loop1
- [A008](A008-loop1-swing.md) · 2026-12-16 · loop1, the lambda decision, cylinder 2 and the throttle model
- [A009](A009-alt1-throttle-swing.md) · 2026-12-16 · alt1, the throttle fit, the 6 / 20 test and the combined decision
- [A010](A010-alt2-alt3.md) · 2026-12-17 · alt2 and alt3 before the write, pull coverage and the two stops on 84
- [A011](A011-image85-plan.md) · 2026-12-17 · Drive 85, cylinder identification, the fuel split, the gate and the spark forecast
