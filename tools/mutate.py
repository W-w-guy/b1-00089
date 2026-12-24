# -*- coding: utf-8 -*-
"""mutate.py — 6 处变异：改坏引擎后 verify 必须变红（临时副本）"""
import os, sys, json, shutil, tempfile, subprocess

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

MUT = [
    ("M01", "reference/app.js",
     'if (st.ndiv && n.division !== st.ndiv) { return false; }',
     'if (false) { return false; }', "新闻按事业部筛选失效 -> V14 必红"),
    ("M02", "reference/app.js",
     'if (key === "date_asc") { out.sort(function (a, b) { return a.date < b.date ? -1 : a.date > b.date ? 1 : 0; }); }',
     'if (key === "date_asc") { out.sort(function (a, b) { return a.date > b.date ? -1 : a.date < b.date ? 1 : 0; }); }', "日期升序变降序 -> V15 必红"),
    ("M03", "reference/app.js",
     'var PAGE = 4;',
     'var PAGE = 6;', "每页 4 -> 6 -> V16 必红"),
    ("M04", "reference/app.js",
     'if (!/^1[3-9]\\d{9}$/.test(String(v.phone || "").trim())) { errs.push("请填写 11 位手机号"); }',
     'if (!/^1[3-9]\\d{8}$/.test(String(v.phone || "").trim())) { errs.push("请填写 11 位手机号"); }', "手机号 11 -> 10 位 -> V21 必红"),
    ("M05", "reference/app.js",
     '      if (j.status !== "open") { return; }\n',
     '', "下线岗位进入下拉 -> V20 必红"),
    ("M06", "data.json",
     '"id": "N-2026-01"',
     '"id": "N-2026-01X"', "改一个新闻编号 -> V31 必红"),
]


def main():
    caught = 0
    for mid, rel, old, new, desc in MUT:
        tmp = tempfile.mkdtemp(prefix="b1x_mut_")
        dst = os.path.join(tmp, "pkg")
        shutil.copytree(ROOT, dst, ignore=shutil.ignore_patterns("__pycache__", ".pytest_cache", "dist", "*.zip", "_*"))
        p = os.path.join(dst, rel)
        src = open(p, encoding="utf-8").read()
        if old not in src:
            print("[INVALID] %s 锚点没命中: %s" % (mid, rel), flush=True)
            continue
        open(p, "w", encoding="utf-8", newline="\n").write(src.replace(old, new, 1))
        r = subprocess.run([sys.executable, os.path.join(dst, "tools", "verify.py")], cwd=dst,
                           capture_output=True, text=True, encoding="utf-8", timeout=400)
        fails = [l for l in r.stdout.splitlines() if l.startswith("[FAIL]")]
        if r.returncode != 0 and fails:
            caught += 1
            print("[CAUGHT ] %s %s | %s | %d 条 FAIL: %s" % (mid, desc, rel, len(fails), fails[0][:110]), flush=True)
        else:
            print("[MISSED ] %s %s | rc=%s" % (mid, desc, r.returncode), flush=True)
    print("MUTATION 抓到 %d/%d（每条 CAUGHT = 故意改坏后 verify 正确地变红）" % (caught, len(MUT)), flush=True)
    return 0 if caught == len(MUT) else 1


if __name__ == "__main__":
    sys.exit(main())
