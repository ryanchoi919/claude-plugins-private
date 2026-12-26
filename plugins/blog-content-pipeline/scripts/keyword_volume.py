#!/usr/bin/env python3
"""Keyword ledger helper: autocomplete candidates and Keyword Planner imports.

Standard library only. Prints one JSON object. A volume that is not known is
stored as an empty value with status "unknown", never as 0 or an estimate.
`suggest` is an optional aid, so network failures are reported per seed with
exit code 0. `import-planner` exits 1 on any problem and leaves the ledger as
it was.
"""
import argparse
import csv
import io
import json
import os
import re
import tempfile
import urllib.parse
import urllib.request
from datetime import date
from pathlib import Path

FIELDS = ["query", "expression", "volume_min", "volume_max", "source", "geo", "lang", "checked_on", "status"]
UNITS = {"": 1, "k": 1_000, "m": 1_000_000, "천": 1_000, "만": 10_000, "십만": 100_000, "백만": 1_000_000}
NUMBER = re.compile(r"^([\d.]+)\s*(k|m|천|만|십만|백만)?$", re.I)


def _number(text):
    match = NUMBER.match(text.strip().replace(",", ""))
    if not match:
        raise ValueError(f"unreadable search volume: {text!r}")
    return round(float(match[1]) * UNITS[(match[2] or "").lower()])


def parse_volume(text):
    """Return (min, max), or None when the cell holds no value."""
    text = (text or "").strip()
    if not text.strip("-–—"):
        return None
    parts = re.split(r"\s*[-–—~]\s*", text)
    if len(parts) > 2:
        raise ValueError(f"unreadable search volume: {text!r}")
    low, high = _number(parts[0]), _number(parts[-1])
    if low > high:
        raise ValueError(f"unreadable search volume: {text!r}")
    return low, high


def normalize(query):
    return " ".join(query.split()).casefold()


def _decode(raw):
    if raw.startswith((b"\xff\xfe", b"\xfe\xff")):
        return raw.decode("utf-16")
    return raw.decode("utf-8-sig")


def _columns(cells):
    """Map a header row to column positions, in English or Korean."""
    found = {}
    for i, cell in enumerate(cells):
        name = " ".join(cell.split()).lower()
        if name in ("keyword", "키워드"):
            found["keyword"] = i
        elif name in ("min search volume", "최소 검색량"):
            found["min"] = i
        elif name in ("max search volume", "최대 검색량"):
            found["max"] = i
        elif name.startswith("avg. monthly searches") or ("평균" in name and "검색" in name and "월" in name):
            found.setdefault("avg", i)
    return found


def _is_bucket(value):
    return bool(re.fullmatch(r"50+", str(value))) and value >= 50


def read_planner(path):
    """Read a Keyword Planner export into [{query, volume}], plus warnings."""
    lines = _decode(Path(path).read_bytes()).splitlines()
    best = {}
    for index, line in enumerate(lines[:20]):
        for delimiter in ("\t", ","):
            cols = _columns(next(csv.reader([line], delimiter=delimiter), []))
            if len(cols) > len(best):
                best, start, sep = cols, index + 1, delimiter
    missing = [] if "keyword" in best else ["keyword"]
    if "avg" not in best and not {"min", "max"} <= best.keys():
        missing.append("search volume")
    if missing:
        raise ValueError(f"column not found: {', '.join(missing)}")

    rows = []
    for cells in csv.reader(io.StringIO("\n".join(lines[start:])), delimiter=sep):
        def cell(name):
            return cells[best[name]] if best[name] < len(cells) else ""
        query = normalize(cell("keyword"))
        if not query:
            continue
        try:
            if "min" in best and "max" in best:
                low, high = parse_volume(cell("min")), parse_volume(cell("max"))
                volume = (low[0], high[1]) if low and high else None
            else:
                volume = parse_volume(cell("avg"))
        except ValueError as exc:
            raise ValueError(f"{query}: {exc}") from None
        rows.append({"query": query, "volume": volume})
    if not rows:
        raise ValueError("no keyword rows found")

    warnings = []
    known = [r["volume"] for r in rows if r["volume"] and r["volume"] != (0, 0)]
    # Accounts with little ad spend export 50 / 500 / 5000 as stand-ins for
    # 10-100 / 100-1K / 1K-10K. Keep the range instead of a false exact number.
    if known and all(low == high and _is_bucket(low) for low, high in known):
        for row in rows:
            if row["volume"] and row["volume"] != (0, 0):
                value = row["volume"][0]
                row["volume"] = (value // 5, value * 2)
        warnings.append("every volume is 50, 500, 5000...: stored as ranges, because the planner "
                        "probably returned range placeholders instead of exact numbers")
    return rows, warnings


def load_ledger(path):
    path = Path(path)
    if not path.exists():
        return []
    with open(path, encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f)
        if reader.fieldnames != FIELDS:
            raise ValueError(f"{path} is not a keyword ledger (expected columns: {', '.join(FIELDS)})")
        return list(reader)


def save_ledger(path, rows):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp = tempfile.mkstemp(dir=path.parent, prefix=path.name)
    try:
        with open(fd, "w", encoding="utf-8", newline="") as f:
            writer = csv.DictWriter(f, FIELDS, lineterminator="\n")
            writer.writeheader()
            writer.writerows(rows)
        os.chmod(tmp, path.stat().st_mode & 0o777 if path.exists() else 0o644)
        os.replace(tmp, path)
    except BaseException:
        Path(tmp).unlink(missing_ok=True)
        raise


def merge(rows, incoming):
    """Merge by (query, geo, lang). An unknown volume never erases a known one."""
    key = lambda r: (normalize(r["query"]), r["geo"], r["lang"])
    merged = {key(r): dict(r) for r in rows}
    for new in incoming:
        old = merged.get(key(new))
        if old is None:
            merged[key(new)] = dict(new)
            continue
        expression = new["expression"] or old["expression"]
        if new["status"] != "unknown" or old["status"] == "unknown":
            old.update(new)
        old["expression"] = expression
    return list(merged.values())


def make_row(query, volume, source, args):
    status = "unknown" if volume is None else "exact" if volume[0] == volume[1] else "range"
    low, high = volume if volume else ("", "")
    return dict(zip(FIELDS, [normalize(query), args.expression, low, high, source, args.geo.upper(),
                             args.lang.lower(), date.today().isoformat(), status]))


def fetch_suggestions(seed, geo, lang):
    params = urllib.parse.urlencode(
        {"client": "firefox", "q": seed, "gl": geo.lower(), "hl": lang.lower(), "oe": "utf-8"})
    with urllib.request.urlopen(f"https://suggestqueries.google.com/complete/search?{params}", timeout=10) as r:
        return json.loads(r.read().decode("utf-8"))[1]


def cmd_suggest(args):
    queries, errors = {}, {}
    for seed in args.seed:
        queries[normalize(seed)] = None
        try:
            queries.update({normalize(q): None for q in fetch_suggestions(seed, args.geo, args.lang)})
        except (OSError, ValueError, LookupError, TypeError) as exc:
            errors[seed] = str(exc)
    if args.ledger:
        incoming = [make_row(q, None, "google-autocomplete", args) for q in queries]
        save_ledger(args.ledger, merge(load_ledger(args.ledger), incoming))
    return {"queries": list(queries), "errors": errors}


def cmd_import(args):
    planned, warnings = read_planner(args.csv)
    incoming = [make_row(r["query"], r["volume"], "google-keyword-planner", args) for r in planned]
    save_ledger(args.ledger, merge(load_ledger(args.ledger), incoming))
    return {"imported": len(incoming), "unknown": sum(r["status"] == "unknown" for r in incoming),
            "warnings": warnings}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = parser.add_subparsers(required=True)
    suggest = sub.add_parser("suggest", help="collect Google autocomplete queries")
    suggest.add_argument("--seed", nargs="+", required=True)
    suggest.add_argument("--ledger")
    suggest.set_defaults(func=cmd_suggest)
    planner = sub.add_parser("import-planner", help="merge a Keyword Planner CSV into the ledger")
    planner.add_argument("--csv", required=True)
    planner.add_argument("--ledger", required=True)
    planner.set_defaults(func=cmd_import)
    for command in (suggest, planner):
        command.add_argument("--geo", required=True, help="country the numbers are for, e.g. US")
        command.add_argument("--lang", required=True, help="search language, e.g. en")
        command.add_argument("--expression", default="", help="expression these queries belong to")
    args = parser.parse_args(argv)
    try:
        payload, code = args.func(args), 0
    except (OSError, ValueError, csv.Error) as exc:
        payload, code = {"error": str(exc)}, 1
    print(json.dumps(payload, ensure_ascii=False))
    return code


if __name__ == "__main__":
    raise SystemExit(main())
