"""Compatibility entry point for Dead Cells CHZZK Bridge.

The canonical implementation lives in ``bridge/dead_cells_chzzk_bridge.py``.
This wrapper preserves the historical root-level launch command without
maintaining a second copy of the bridge logic.
"""

from pathlib import Path
import runpy


CANONICAL_ENTRYPOINT = Path(__file__).resolve().parent / "bridge" / "dead_cells_chzzk_bridge.py"


if __name__ == "__main__":
    runpy.run_path(str(CANONICAL_ENTRYPOINT), run_name="__main__")
