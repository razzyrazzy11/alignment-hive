"""Put scripts/lit-review on sys.path, as `uv run <script>` does for the scripts.

Run from the repo root:
    uv run --no-project --with pytest --with rapidfuzz pytest plugins/lit-review/tests/python
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "scripts" / "lit-review"))
