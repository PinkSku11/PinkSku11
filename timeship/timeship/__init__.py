"""timeship — the time-ship arithmetic after Chrysalis.

Reconstructed from claude/timeship-audit.md and the workbook twin
claude/chrysalis-time-ships.xlsx. The original timeship-v0.1.zip was
delivered in another session and never committed; this package is that
record's calculations, not a recovered blob.

    voyage    torch and coast kinematics, the prow, hyperbolic motion
    lantern   the wormhole door: bill, margins, the return-leg horizon
    cradle    Kerr ISCO orbits, tides, the lit well, Parker perihelion
    harp      a Gott cosmic-string pair
    wake      Alcubierre, van den Broeck, Everett, Hiscock
    clocks    GPS, ISS, the Tower gradient, Chrysalis, Nautilus, Greylock

Pure standard library.  `python -m timeship --help`.
"""
from . import clocks, cradle, harp, lantern, voyage, wake  # noqa: F401

__version__ = "0.1.0"
