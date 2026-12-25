"""Build an English, offline, self-contained comparison page from the Python results."""
import base64
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from edremit.analysis import DATA, analyse, cells, rows, verify


def main():
    verify()
    summary, tables = analyse()
    observed = dict(cells())
    points = []
    for record, diagnostics in zip(rows("sites.csv"), tables["sites.csv"], strict=True):
        row, col = int(record["row"]), int(record["col"])
        series = [r for r in tables["annual.csv"] if r["site"] == record["site"]]
        points.append(dict(row=row, col=col, values=observed[row,col], series=series, **diagnostics))
    data = dict(points=points, rules=tables["sensitivity.csv"], priority=summary["priority"])
    template = (ROOT / "tools/explore.template").read_text(encoding="utf-8")
    html = template.replace("@DATA@", json.dumps(data, allow_nan=False, separators=(",", ":")))
    for name in ("overview.jpg", "panels.png"):
        html = html.replace("@"+name+"@", base64.b64encode((DATA/name).read_bytes()).decode())
    out = ROOT / "build/explore.html"
    out.parent.mkdir(exist_ok=True)
    out.write_text(html, encoding="utf-8")
    print(out)


if __name__ == "__main__":
    main()
