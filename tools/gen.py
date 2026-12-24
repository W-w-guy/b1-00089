# -*- coding: utf-8 -*-
"""gen.py — 从 metadata.json 的 data 块重新生成 data.json（幂等）"""
import os, json
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

def main():
    m = json.load(open(os.path.join(ROOT, "metadata.json"), encoding="utf-8"))
    d = m["data"]
    with open(os.path.join(ROOT, "data.json"), "w", encoding="utf-8", newline="\n") as f:
        f.write(json.dumps(d, ensure_ascii=False, indent=1) + "\n")
    print("gen ok divisions=%d news=%d jobs=%d" % (len(d["divisions"]), len(d["news"]), len(d["jobs"])))
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
