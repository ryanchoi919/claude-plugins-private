import csv
import importlib.util
import json
from pathlib import Path

import pytest

SCRIPT = Path(__file__).parents[1] / "scripts" / "keyword_volume.py"
spec = importlib.util.spec_from_file_location("keyword_volume", SCRIPT)
kv = importlib.util.module_from_spec(spec)
spec.loader.exec_module(kv)

EN = "Keyword Stats 2026-12-26 at 12_00_00\nNovember 1, 2025 - October 31, 2026\n"


def planner(tmp_path, rows, *, header="Keyword\tCurrency\tAvg. monthly searches", enc="utf-16", preamble=EN):
    p = tmp_path / "planner.csv"
    p.write_text(preamble + header + "\n" + "\n".join(rows) + "\n", encoding=enc)
    return p


def run_import(capsys, csv_path, ledger, geo="US", *extra):
    code = kv.main(["import-planner", "--csv", str(csv_path), "--ledger", str(ledger), "--geo", geo, "--lang", "en", *extra])
    return code, json.loads(capsys.readouterr().out)


def load(ledger):
    with open(ledger, encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


@pytest.mark.parametrize("text,expected", [
    ("1,900", (1900, 1900)),
    ("0", (0, 0)),
    ("100 – 1K", (100, 1000)),
    ("10K - 100K", (10_000, 100_000)),
    ("100~1천", (100, 1000)),
    ("1만~10만", (10_000, 100_000)),
    ("1.5K", (1500, 1500)),
    ("", None), ("-", None), ("–", None), ("--", None),
])
def test_parse_volume(text, expected):
    assert kv.parse_volume(text) == expected


def test_parse_volume_rejects_garbage():
    with pytest.raises(ValueError):
        kv.parse_volume("lots")


def test_import_utf16_tab(tmp_path, capsys):
    ledger = tmp_path / "keywords.csv"
    code, out = run_import(capsys, planner(tmp_path, ["aigoo meaning\tUSD\t1,900", "aigo\tUSD\t"]), ledger, "US", "--expression", "아이고")
    assert code == 0 and out["imported"] == 2 and out["unknown"] == 1
    a, b = load(ledger)
    assert (a["query"], a["expression"], a["volume_min"], a["volume_max"], a["status"]) == ("aigoo meaning", "아이고", "1900", "1900", "exact")
    assert (b["volume_min"], b["volume_max"], b["status"]) == ("", "", "unknown")


def test_import_utf8_comma_min_max(tmp_path, capsys):
    p = planner(tmp_path, ["daebak meaning,100,1000"], header="Keyword,Min search volume,Max search volume", enc="utf-8-sig", preamble="")
    code, _ = run_import(capsys, p, tmp_path / "k.csv")
    row, = load(tmp_path / "k.csv")
    assert code == 0 and (row["volume_min"], row["volume_max"], row["status"]) == ("100", "1000", "range")


def test_import_korean_headers(tmp_path, capsys):
    p = planner(tmp_path, ["aigoo\tKRW\t320"], header="키워드\t통화\t월간 평균 검색수\t검색수: 2025년 11월")
    assert run_import(capsys, p, tmp_path / "k.csv")[0] == 0
    assert load(tmp_path / "k.csv")[0]["volume_min"] == "320"


def test_bucketed_export_becomes_ranges(tmp_path, capsys):
    p = planner(tmp_path, ["a\tUSD\t50", "b\tUSD\t5000", "c\tUSD\t"])
    _, out = run_import(capsys, p, tmp_path / "k.csv")
    a, b, c = load(tmp_path / "k.csv")
    assert (a["volume_min"], a["volume_max"], a["status"]) == ("10", "100", "range")
    assert (b["volume_min"], b["volume_max"]) == ("1000", "10000")
    assert c["status"] == "unknown"
    assert out["warnings"]


def test_mixed_values_are_not_treated_as_buckets(tmp_path, capsys):
    run_import(capsys, planner(tmp_path, ["a\tUSD\t50", "b\tUSD\t1900"]), tmp_path / "k.csv")
    assert [r["status"] for r in load(tmp_path / "k.csv")] == ["exact", "exact"]


def test_reimport_updates_and_blank_keeps_known_value(tmp_path, capsys):
    ledger = tmp_path / "k.csv"
    run_import(capsys, planner(tmp_path, ["Aigoo  Meaning\tUSD\t1900"]), ledger, "US", "--expression", "아이고")
    run_import(capsys, planner(tmp_path, ["aigoo meaning\tUSD\t2400"]), ledger)
    row, = load(ledger)
    assert (row["volume_min"], row["expression"]) == ("2400", "아이고")
    run_import(capsys, planner(tmp_path, ["aigoo meaning\tUSD\t"]), ledger)
    assert load(ledger)[0]["volume_min"] == "2400"


def test_regions_are_kept_apart(tmp_path, capsys):
    ledger = tmp_path / "k.csv"
    p = planner(tmp_path, ["aigoo\tUSD\t1900"])
    run_import(capsys, p, ledger, "US")
    run_import(capsys, p, ledger, "GB")
    assert {r["geo"] for r in load(ledger)} == {"US", "GB"}


@pytest.mark.parametrize("content,missing", [
    (EN + "Keyword\tCurrency\nx\tUSD\n", "volume"),
    (EN + "Term\tAvg. monthly searches\nx\t10\n", "keyword"),
    ("", "keyword"),
])
def test_missing_columns_leave_ledger_untouched(tmp_path, capsys, content, missing):
    ledger = tmp_path / "k.csv"
    run_import(capsys, planner(tmp_path, ["aigoo\tUSD\t1900"]), ledger)
    before = ledger.read_bytes()
    bad = tmp_path / "bad.csv"
    bad.write_text(content, encoding="utf-16")
    code, out = run_import(capsys, bad, ledger)
    assert code == 1 and missing in out["error"] and ledger.read_bytes() == before


def test_bad_volume_leaves_ledger_untouched(tmp_path, capsys):
    ledger = tmp_path / "k.csv"
    code, out = run_import(capsys, planner(tmp_path, ["ok\tUSD\t10", "bad\tUSD\tlots"]), ledger)
    assert code == 1 and "bad" in out["error"] and not ledger.exists()


def test_foreign_ledger_is_not_overwritten(tmp_path, capsys):
    ledger = tmp_path / "k.csv"
    ledger.write_text("a,b\n1,2\n")
    code, _ = run_import(capsys, planner(tmp_path, ["x\tUSD\t10"]), ledger)
    assert code == 1 and ledger.read_text() == "a,b\n1,2\n"


def test_suggest_adds_unknown_rows_without_erasing_volume(tmp_path, capsys, monkeypatch):
    ledger = tmp_path / "k.csv"
    run_import(capsys, planner(tmp_path, ["aigoo meaning\tUSD\t1900"]), ledger)
    monkeypatch.setattr(kv, "fetch_suggestions", lambda *a: ["aigoo meaning", "aigoo meaning in english"])
    assert kv.main(["suggest", "--seed", "aigoo", "--geo", "US", "--lang", "en", "--expression", "아이고", "--ledger", str(ledger)]) == 0
    rows = {r["query"]: r for r in load(ledger)}
    assert rows["aigoo meaning"]["volume_min"] == "1900" and rows["aigoo meaning"]["expression"] == "아이고"
    assert rows["aigoo"]["status"] == rows["aigoo meaning in english"]["status"] == "unknown"


def test_suggest_reports_failure_and_keeps_going(capsys, monkeypatch):
    def fake(seed, *a):
        if seed == "bad":
            raise OSError("offline")
        return ["good one"]
    monkeypatch.setattr(kv, "fetch_suggestions", fake)
    assert kv.main(["suggest", "--seed", "bad", "good", "--geo", "US", "--lang", "en"]) == 0
    out = json.loads(capsys.readouterr().out)
    assert out["errors"] == {"bad": "offline"} and out["queries"] == ["bad", "good", "good one"]
