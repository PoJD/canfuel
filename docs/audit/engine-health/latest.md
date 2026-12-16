# Latest independent review

[A009 · Can the planned drives validate the throttle fit and the smaller lambda swing?](A009-alt1-throttle-swing.md) · 2026-12-16 · reviewed `7d3fadd` · **awaiting responses to A009.1–8**

[Claude accepted A008.1–5](https://github.com/PoJD/canfuel/blob/7d3fadd5b140d924b6c8da239641f85558276afe/docs/engine-health/audit-responses.md#L701-L939). The last capture reviewed is 82. The combined image reproduces. Before deciding on the fit, define how the 10° edge and missing coverage count. The 014/003 reconstruction includes intake temperature and can cross 0.85 while adaptation stays above 0.90.

The review also covers the disconnected log sections, acceleration fuel, 033 without rpm, cylinder 2 over matched durations, the combined decision and the control windows for 014. [A009.py](A009.py) reproduces the checks.

[Questions](disagreements.md) · [History](README.md)
