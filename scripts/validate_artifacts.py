import json, re
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
idx = json.loads((ROOT / "data/source-index.json").read_text())
assert isinstance(idx.get("bulletins"), dict), "source-index missing bulletins map"
for month, item in idx["bulletins"].items():
    assert re.fullmatch(r"20\d\d-(0[1-9]|1[0-2])", month), f"Bad month key: {month}"
    assert item.get("archive_page_url", "").startswith("https://"), f"Missing official archive URL for {month}"
status = json.loads((ROOT / "data/pipeline-status.json").read_text())
assert status.get("last_checked_at"), "Missing last_checked_at"
print(f"Validated {len(idx['bulletins'])} discovered bulletin records.")
