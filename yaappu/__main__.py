"""CLI: python -m yaappu \"...\"  |  python -m yaappu --serve"""

from __future__ import annotations

import argparse
import json
import sys

from yaappu.venpaa import parse_venpaa


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="yaappu",
        description="Tamil Yaappu acoustic parser (Venpaa, Asiriyappa, Kalippa, Vanjippa).",
    )
    parser.add_argument("text", nargs="?", help="Unspaced Tamil (or stdin)")
    parser.add_argument("--json", action="store_true", help="Print ParseResult JSON")
    parser.add_argument("--serve", action="store_true", help="Start FastAPI playground")
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=43173)
    args = parser.parse_args(argv)

    if args.serve:
        import uvicorn

        from yaappu.api import app

        uvicorn.run(app, host=args.host, port=args.port)
        return 0

    text = args.text
    if text is None:
        if sys.stdin.isatty():
            parser.print_help()
            return 2
        text = sys.stdin.read()
    text = text.strip()
    if not text:
        print("empty input", file=sys.stderr)
        return 2

    result = parse_venpaa(text)
    if args.json:
        print(json.dumps(result.to_dict(), ensure_ascii=False, indent=2))
        return 0

    print(result.notation)
    if result.paa.get("tamil"):
        mark = "✓" if result.paa.get("fits") else "·"
        osai = result.paa.get("osai") or ""
        print(f"{mark} {result.paa['tamil']}" + (f" · {osai}" if osai else ""))
    if result.maathirai:
        print()
        print("மாத்திரை:")
        parts = [f"{m.glyph} {m.tamil}({m.clock})" for m in result.maathirai]
        print("  " + " · ".join(parts))
    if result.asais:
        print()
        print("அசை:")
        print(
            "  "
            + " · ".join(f"{a.glyphs} {a.template}" for a in result.asais)
        )
    if result.seers:
        print()
        print("சீர்கள்:", " · ".join(s.name for s in result.seers))
    if result.thalai:
        print()
        print("தளை:")
        for link in result.thalai:
            mark = "✓" if link.satisfied else "·"
            print(
                f"  {mark} {link.label} ({link.algorithm}): "
                f"{link.prev_name} → {link.rule} → {link.next_name}"
            )
    if result.adis:
        print()
        print("அடி:")
        for adi in result.adis:
            print(f"  {adi.index + 1} {adi.name} ({len(adi.seers)} சீர்)")
    if result.thodai:
        print()
        print("தொடை:")
        for hit in result.thodai:
            idxs = ",".join(str(i + 1) for i in hit.seer_indices)
            print(f"  {hit.tamil}: {hit.value} (சீர் {idxs})")
    if result.kutriyal:
        print()
        print("குற்றியலுகரம்:")
        for dec in result.kutriyal:
            print(f"  {dec.glyph} @ {dec.token_index}: {dec.reading}")
    if result.violations:
        print()
        print("violations:")
        for vio in result.violations:
            print(f"  - {vio.code}: {vio.message}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
