# timeship v0.1 — time ships after Chrysalis

Arithmetic for the ships in the Chrysalis workbook: a 1 g torch, the wormhole
door, a Kerr parking orbit, and the three no-go designs (Gott strings, a warp
bubble, a sub-light mirror). Nothing here is a buildable ship. The numbers are
the audit's numbers.

This package is a reconstruction. `timeship-v0.1.zip` was delivered in another
session and never committed; `claude/timeship-audit.md` re-derived every
published figure without the source, and `claude/chrysalis-time-ships.xlsx` is
the workbook twin. The modules below are the calculations those two documents
specify. The original examples, figures, and test file were not described
closely enough to rebuild, so the tests here are the 24 audited checks rather
than a recovered suite. There is no Qiskit chronology bundle in this package.

Pure Python 3.11. No installs beyond pytest.

## Modules

| module | what it answers |
|---|---|
| `voyage` | torch and coast lead tables, the Tower's engine and prow, hyperbolic motion (`build_plan`, `state_at`, `advance`) |
| `lantern` | negative-mass bill, one-way margins, the 1,000 ly return going critical |
| `cradle` | Kerr ISCO dilation, Sgr A* and Gaia BH1 tides, the lit well, Parker perihelion |
| `harp` | Gott-string tension, deficit, critical boost |
| `wake` | Pfenning–Ford bubble, van den Broeck pocket, Everett's threshold, Hiscock's wall |
| `clocks` | GPS, ISS, Tower gradient, Chrysalis rim, Nautilus archive, Greylock, the solar well |

## Run it

```bash
cd timeship
pip install -e ".[dev]"
timeship report          # the audited figures, from the workbook's constants
timeship voyage proxima  # 2.3305 / 3.5421 / 5.8726 yr, arrival AD 2130
python -m pytest tests   # 24 checks
```

`voyage.py` is the module the Tower Cockpit's footer claims agreement with.
A Proxima torch at 1 g is 3.5421 years aboard, 5.8726 years on Earth, lead
2.3305 years, peak β = 0.949654 — the same integers Tessera copies in
`tessera/tessera/units.py`.
