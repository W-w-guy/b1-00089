# -*- coding: utf-8 -*-
"""inject.py — 4 处注入：交付物本身改坏，verify 必须变红（临时副本）"""
import os, sys, json, shutil, tempfile, subprocess, re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

INJ = [
    ("I01", "删掉 rubric.md", lambda d: os.remove(os.path.join(d, "rubric.md")), "V03/V25 必红"),
    ("I02", "data.json 删一条新闻", lambda d: _drop_news(d), "V02 必红"),
    ("I03", "SOURCES.md 改一位 sha", lambda d: _tamper(d), "V31 必红"),
    ("I04", "删掉 wireframes/wf_news.png", lambda d: os.remove(os.path.join(d, "wireframes", "wf_news.png")), "V05 必红"),
]


def _drop_news(d):
    p = os.path.join(d, "data.json")
    x = json.load(open(p, encoding="utf-8"))
    x["news"] = x["news"][:-1]
    open(p, "w", encoding="utf-8", newline="\n").write(json.dumps(x, ensure_ascii=False, indent=1) + "\n")


def _tamper(d):
    p = os.path.join(d, "SOURCES.md")
    s = open(p, encoding="utf-8").read()
    s2 = re.sub(r"[0-9a-f]{64}", lambda m: ("0" if m.group(0)[0] != "0" else "1") + m.group(0)[1:], s, count=1)
    open(p, "w", encoding="utf-8", newline="\n").write(s2)


def main():
    caught = 0
    for iid, desc, fn, expect in INJ:
        tmp = tempfile.mkdtemp(prefix="b1x_inj_")
        dst = os.path.join(tmp, "pkg")
        shutil.copytree(ROOT, dst, ignore=shutil.ignore_patterns("__pycache__", ".pytest_cache", "dist", "*.zip", "_*"))
        fn(dst)
        r = subprocess.run([sys.executable, os.path.join(dst, "tools", "verify.py")], cwd=dst,
                           capture_output=True, text=True, encoding="utf-8", timeout=400)
        fails = [l for l in r.stdout.splitlines() if l.startswith("[FAIL]")]
        if r.returncode != 0 and fails:
            caught += 1
            print("[CAUGHT ] %s %s | %s | %d 条 FAIL" % (iid, desc, expect, len(fails)), flush=True)
        else:
            print("[MISSED ] %s %s | rc=%s" % (iid, desc, r.returncode), flush=True)
    print("INJECT 抓到 %d/%d（每条 CAUGHT = 交付物改坏后 verify 正确地变红）" % (caught, len(INJ)), flush=True)
    return 0 if caught == len(INJ) else 1


if __name__ == "__main__":
    sys.exit(main())
