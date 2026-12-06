import json
from pathlib import Path

GOLDEN = json.loads((Path(__file__).parent / "golden_dataset.json").read_text())
