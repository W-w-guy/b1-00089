# -*- coding: utf-8 -*-
"""pytest — 专家版交付件自检（读包内文件，不 import 引擎）"""
import os, sys, json, re, hashlib, subprocess

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def rd(rel):
    with open(os.path.join(ROOT, rel), encoding="utf-8") as f:
        return f.read()


def jd(rel):
    return json.loads(rd(rel))


def test_brief_three_rounds_and_14_points():
    t = rd("brief.md")
    assert "R1" in t and "R2" in t and "R3" in t
    for i in range(1, 15):
        assert ("F%02d" % i) in t, "缺功能点 F%02d" % i
    assert len(re.sub(r"\s+", "", t)) >= 800


def test_data_parts_4_12_8():
    d = jd("data.json")
    assert len(d["divisions"]) == 4 and len(d["news"]) == 12 and len(d["jobs"]) == 8
    assert len(d["divisions"]) + len(d["news"]) + len(d["jobs"]) == 24


def test_data_keys_and_types():
    d = jd("data.json")
    assert all(set(x) == {"id","name","short","head","people","revenue_m","city","intro"} for x in d["divisions"])
    assert all(set(x) == {"id","year","division","title","date","status"} for x in d["news"])
    assert all(set(x) == {"id","title","division","city","headcount","status"} for x in d["jobs"])
    assert len(set(x["id"] for x in d["news"])) == 12


def test_data_has_closed_job_and_empty_combo():
    d = jd("data.json")
    assert any(j["status"] == "closed" for j in d["jobs"])
    years = sorted({str(n["year"]) for n in d["news"]})
    divs = [x["id"] for x in d["divisions"]]
    empty = [ (y, dv) for y in years for dv in divs if not any(str(n["year"]) == y and n["division"] == dv for n in d["news"]) ]
    assert empty, "必须留一个空组合，空态才可测"


def _rubric():
    rows = []
    for line in rd("rubric.md").splitlines():
        s = line.strip()
        if s.startswith("| Q-"):
            rows.append([c.strip() for c in s.strip("|").split("|")])
    return rows


def test_rubric_24_and_distribution():
    rows = _rubric()
    assert len(rows) == 24
    kinds = {}
    for r in rows:
        kinds[r[1]] = kinds.get(r[1], 0) + 1
    assert kinds == {"视觉": 6, "功能": 12, "定量": 6}


def test_rubric_yes_no_and_numeric():
    for r in _rubric():
        assert r[4] in ("是", "否"), r
        assert re.search(r"\d", r[2]), r
        assert r[3].strip(), r


def test_html_has_no_external_asset():
    h = rd("reference/index.html")
    assert "http://" not in h and "https://" not in h


def test_metadata_fields():
    m = jd("metadata.json")
    assert m["scene"] == "企业官网" and m["type"] == "Visual Coding 网站开发"
    assert re.fullmatch(r"\d{5}", m["code"]) and m["rubric_count"] == 24
    assert len(m["keywords"]) >= 3


def test_neighbors_disjoint():
    m = jd("metadata.json")
    nb = jd("neighbors.json")
    assert nb
    for code, kws in nb.items():
        assert not (set(m["keywords"]) & set(kws)), code


def test_sources_sha256_match_files():
    st = rd("SOURCES.md")
    for rel in ["data.json", "wireframes/wf_home.png", "wireframes/wf_news.png", "wireframes/wf_jobs.png"]:
        h = hashlib.sha256(open(os.path.join(ROOT, rel), "rb").read()).hexdigest()
        assert h in st, rel
    assert "训练" in st and "改写" in st


def test_gen_is_idempotent():
    before = open(os.path.join(ROOT, "data.json"), "rb").read()
    r = subprocess.run([sys.executable, os.path.join(ROOT, "tools", "gen.py")], cwd=ROOT,
                       capture_output=True, text=True, encoding="utf-8")
    assert r.returncode == 0, r.stderr
    after = open(os.path.join(ROOT, "data.json"), "rb").read()
    assert before == after, "gen.py 不幂等"


def test_no_crlf_in_text_files():
    for root, dirs, files in os.walk(ROOT):
        dirs[:] = [d for d in dirs if d not in ("__pycache__", ".pytest_cache", "docs", "dist")]
        for fn in files:
            if fn.endswith((".py", ".md", ".json", ".js", ".html", ".css", ".txt")):
                b = open(os.path.join(root, fn), "rb").read()
                assert b"\r\n" not in b, fn
