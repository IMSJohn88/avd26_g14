"""Compatibility import for earlier working notebooks. The retained module owns the figures."""
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "AVD_Group14_Artefacts"))
from _31_explanatory import (panel, finish, plan, contributions, causes, geography,
                            heat, weekdays, rates, timing, coverage)
