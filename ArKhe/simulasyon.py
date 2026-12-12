"""Renk körü gözüyle görünüm (yalnızca daltonlens) ve renk farkı ölçümü."""
import numpy as np
from daltonlens import simulate
from skimage.color import deltaE_ciede2000, rgb2lab

TURLER = {
    "deuteranopia": simulate.Deficiency.DEUTAN,
    "protanopia": simulate.Deficiency.PROTAN,
}
_simulator = simulate.Simulator_Vienot1999()


def simule_et(rgb: np.ndarray, tur: str = "deuteranopia") -> np.ndarray:
    """(yükseklik, genişlik, 3) uint8 görselin renk körü gözüyle halini döndürür."""
    return _simulator.simulate_cvd(rgb, TURLER[tur], severity=1.0)


def renk_farki(a, b) -> np.ndarray:
    """İki RGB (uint8) renk veya renk dizisi arasındaki algısal fark (CIEDE2000 ΔE)."""
    return deltaE_ciede2000(rgb2lab(np.asarray(a, np.uint8)), rgb2lab(np.asarray(b, np.uint8)))
