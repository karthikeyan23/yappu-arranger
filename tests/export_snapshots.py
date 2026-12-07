import json
import subprocess
import sys
from pathlib import Path

import pytest

from yaappu.venpaa import parse_venpaa as python_parse

ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "tests" / "fixtures" / "parse-snapshots.json"


def example_poems():
    page = (ROOT / "yaappu" / "static" / "alavi.html").read_text(encoding="utf-8")
    start = page.index("  const K1 =")
    end = page.index("  /* ───────── storage", start)
    source = page[start:end] + "\nconsole.log(JSON.stringify(SAMPLES.flatMap(g => g.items.map(x => ({ group: g.title, label: x.label, text: x.text })))));"
    completed = subprocess.run(
        ["node", "-e", source], check=True, capture_output=True, text=True
    )
    return json.loads(completed.stdout)


class SnapshotPlugin:
    def __init__(self):
        self.requests = {}
        self.test_id = ""
        self.python_parse = python_parse

    @staticmethod
    def key(text, ignore_gaps, meter):
        return json.dumps(
            {"text": text, "ignore_gaps": ignore_gaps, "meter": meter},
            ensure_ascii=False,
            sort_keys=True,
        )

    def add(self, text, ignore_gaps, meter, source):
        key = self.key(text, ignore_gaps, meter)
        if key not in self.requests:
            result = self.python_parse(
                text, ignore_gaps=ignore_gaps, meter=meter
            ).to_dict()
            self.requests[key] = {
                "text": text,
                "ignore_gaps": ignore_gaps,
                "meter": meter,
                "sources": [],
                "result": result,
            }
        sources = self.requests[key]["sources"]
        if source not in sources:
            sources.append(source)

    def pytest_runtest_setup(self, item):
        self.test_id = item.nodeid
        snapshot = self

        def capture(text, *args, _parse=python_parse, **kwargs):
            ignore_gaps = kwargs.get("ignore_gaps", False)
            meter = kwargs.get("meter")
            snapshot.add(text, ignore_gaps, meter, snapshot.test_id)
            return _parse(
                text, *args, ignore_gaps=ignore_gaps, meter=meter
            )

        capture.__snapshot__ = True
        for module in list(sys.modules.values()):
            if not module or not getattr(module, "__file__", None):
                continue
            if not str(module.__file__).startswith(str(ROOT)):
                continue
            for name, value in list(vars(module).items()):
                if value is self.python_parse and not name.startswith("_"):
                    setattr(module, name, capture)


def main():
    plugin = SnapshotPlugin()
    code = pytest.main(["-q"], plugins=[plugin])
    if code:
        return code
    for example in example_poems():
        source = f"example: {example['group']} / {example['label']}"
        plugin.add(example["text"], False, None, source)
    snapshots = sorted(
        plugin.requests.values(),
        key=lambda x: (x["text"], x["ignore_gaps"], x["meter"] or ""),
    )
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT.write_text(
        json.dumps(snapshots, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    print(f"Wrote {len(snapshots)} snapshots to {OUTPUT.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
