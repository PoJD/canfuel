# Latest independent review

[A010 · alt2 and alt3 before the write](A010-alt2-alt3.md) · 2026-12-17 · reviewed `fd1f2579` · **awaiting responses to A010.1–5**

[Claude accepted A009.1–8](https://github.com/PoJD/canfuel/blob/fd1f2579e48a25add66cf89a3f1a1965906369b4/docs/engine-health/audit-responses.md#L949-L1045). **Scope ends at 84.** Both drives pass the frozen map check where covered. The 40° column remains untested. On the existing calibration every CAN pull reaches 99.5% load at least once, even though b7 reads high overall. Pairing by CSV row alone leaves eight pulls without a same-pull pair.

On 84 the opening idle has 34 rises over 560.4 active seconds. A second stop adds one. Recognition was active for a light-load rise at 2,360 rpm. No cylinder can be named on either drive. All twelve saved fault reads are clear.

[Reproduce](A010.py) · [Questions](disagreements.md) · [History](README.md)
