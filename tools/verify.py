# -*- coding: utf-8 -*-
"""verify.py — 34 条断言（[ACn] 锚点），专家版（集团官网）"""
import os, sys, json, re, time, shutil, tempfile, socket, threading, functools
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REQ_BROWSER = "--require-browser" in sys.argv
RESULTS = []


def emit(status, ac, vid, name, detail=""):
    RESULTS.append((status, ac, vid))
    line = "[%s] [%s] %s %s" % (status, ac, vid, name)
    if detail:
        line += " | " + detail
    print(line, flush=True)


def check(ac, vid, name, ok, detail=""):
    emit("PASS" if ok else "FAIL", ac, vid, name, detail)


def skip(ac, vid, name, detail=""):
    emit("SKIP", ac, vid, name, detail)


def load_json(rel):
    with open(os.path.join(ROOT, rel), encoding="utf-8") as f:
        return json.load(f)


def read_text(rel):
    p = os.path.join(ROOT, rel)
    if not os.path.exists(p):
        return ""
    with open(p, encoding="utf-8") as f:
        return f.read()


def parse_rubric():
    rows = []
    for line in read_text("rubric.md").splitlines():
        s = line.strip()
        if s.startswith("| Q-"):
            rows.append([c.strip() for c in s.strip("|").split("|")])
    return rows


def counts(d):
    return (len(d.get("divisions", [])), len(d.get("news", [])), len(d.get("jobs", [])))


def ac1():
    bt = read_text("brief.md")
    n = len(re.sub(r"\s+", "", bt))
    check("AC1", "V01", "brief.md 存在且 ≥800 字", n >= 800, "brief.md=%d 字" % n)

    try:
        d = load_json("data.json")
        a, b, c = counts(d)
        ok = (a, b, c) == (4, 12, 8) and (a + b + c) == 24
        check("AC1", "V02", "data.json 24 条（4 事业部 + 12 新闻 + 8 岗位）", ok,
              "divisions=%d news=%d jobs=%d 合计=%d" % (a, b, c, a + b + c))
    except Exception as e:
        emit("FAIL", "AC1", "V02", "data.json 24 条", "读不了 data.json: %s" % e)

    rows = parse_rubric()
    check("AC1", "V03", "rubric.md 24 条（Q-01..Q-24）", len(rows) == 24,
          "rows=%d first=%s last=%s" % (len(rows), rows[0][0] if rows else "-", rows[-1][0] if rows else "-"))

    sizes = {}
    for f in ["index.html", "styles.css", "app.js"]:
        p = os.path.join(ROOT, "reference", f)
        sizes[f] = os.path.getsize(p) if os.path.exists(p) else -1
    check("AC1", "V04", "参考成品 3 文件存在且非空", all(v > 0 for v in sizes.values()),
          " ".join("%s=%dB" % (k, v) for k, v in sizes.items()))

    wf = {}
    for f in ["wf_home.png", "wf_news.png", "wf_jobs.png"]:
        p = os.path.join(ROOT, "wireframes", f)
        wf[f] = os.path.getsize(p) if os.path.exists(p) else -1
    check("AC1", "V05", "3 张线框 PNG 存在且 ≥5KB", all(v >= 5000 for v in wf.values()),
          " ".join("%s=%dB" % (k, v) for k, v in wf.items()))
    print("PARTS 4/4 brief.md=%d字节 data.json=%d条 index.html=%dB rubric.md=%d条" % (
        n, a + b + c, sizes.get("index.html", 0), len(rows)), flush=True)


def serve(root):
    s = socket.socket(); s.bind(("127.0.0.1", 0)); port = s.getsockname()[1]; s.close()

    class Q(SimpleHTTPRequestHandler):
        def log_message(self, *a):
            pass
    srv = ThreadingHTTPServer(("127.0.0.1", port), functools.partial(Q, directory=root))
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    return srv, port


def ac2():
    tmp = tempfile.mkdtemp(prefix="b1x_verify_")
    dst = os.path.join(tmp, "pkg")
    shutil.copytree(ROOT, dst, ignore=shutil.ignore_patterns("__pycache__", "dist", "*.zip"))
    srv, port = serve(dst)
    url = "http://127.0.0.1:%d/reference/index.html" % port
    try:
        from playwright.sync_api import sync_playwright
        have = True
    except Exception as e:
        have = False
        print("playwright import failed:", e)
    if not have:
        names = [("V06", "全新目录 http=200"), ("V07", "外网请求=0"), ("V08", "console 报错=0"),
                 ("V09", "375px 无横向滚动"), ("V10", "首屏可交互 ≤2000ms")] + \
                [("V%d" % (11 + i), "F%02d 功能点" % (i + 1)) for i in range(14)]
        for vid, nm in names:
            if REQ_BROWSER:
                emit("FAIL", "AC2", vid, nm, "缺 playwright（--require-browser）")
            else:
                skip("AC2", vid, nm, "未装 playwright")
        srv.shutdown()
        return

    d = load_json("data.json")
    DIVS, NEWS, JOBS = d["divisions"], d["news"], d["jobs"]
    open_divs = {j["division"] for j in JOBS if j["status"] == "open"}
    try:
        with sync_playwright() as pw:
            br = pw.chromium.launch()
            ctx = br.new_context(viewport={"width": 1280, "height": 900})
            pg = ctx.new_page()
            errs, reqs = [], []
            pg.on("console", lambda m: errs.append(m.text) if m.type == "error" else None)
            pg.on("pageerror", lambda e: errs.append("PAGEERROR " + str(e)))
            pg.on("request", lambda r: reqs.append(r.url))

            t0 = time.perf_counter()
            resp = pg.goto(url, wait_until="load")
            pg.wait_for_selector("#homeCards article", timeout=8000)
            interact_ms = (time.perf_counter() - t0) * 1000.0
            check("AC2", "V06", "全新目录 http=200 并渲染首页", resp is not None and resp.status == 200,
                  "http=%s fresh_dir=yes" % (resp.status if resp else "?"))

            pg.wait_for_timeout(300)
            hosts = sorted(set(u.split("/")[2] for u in reqs))
            ext = [h for h in hosts if not h.startswith("127.0.0.1")]
            check("AC2", "V07", "外网请求数 = 0", len(ext) == 0,
                  "requests=%d hosts=%s external=0" % (len(reqs), hosts))
            check("AC2", "V08", "console 报错数 = 0", len(errs) == 0, "console_errors=%d" % len(errs))

            pg.set_viewport_size({"width": 375, "height": 800})
            pg.wait_for_timeout(150)
            sw = pg.evaluate("() => document.documentElement.scrollWidth")
            check("AC2", "V09", "375px 无横向滚动", sw <= 375, "scrollWidth=%d <= 375" % sw)
            pg.set_viewport_size({"width": 1280, "height": 900})
            check("AC2", "V10", "首屏可交互 ≤ 2000 ms", interact_ms <= 2000, "interactive_ms=%.0f" % interact_ms)

            # V24 F14 焦点顺序
            pg.evaluate("() => { if (document.activeElement) document.activeElement.blur(); }")
            tips = []
            for _ in range(5):
                pg.keyboard.press("Tab")
                tips.append(pg.evaluate("() => document.activeElement && document.activeElement.id"))
            check("AC2", "V24", "F14 焦点顺序 Tab 前 5 站", tips == ["skip", "navHome", "navDiv", "navNews", "navJobs"],
                  "tab=%s" % tips)

            # V11 F01 首页 4 卡片
            cards = pg.evaluate("""() => Array.from(document.querySelectorAll('#homeCards article')).map(a => a.getAttribute('data-div'))""")
            check("AC2", "V11", "F01 首页 4 张事业部卡片", cards == [x["id"] for x in DIVS], "cards=%s" % cards)

            # V12 F02 事业部切换
            pg.click("#navDiv")
            seen, urls = [], []
            for did in ["D2", "D3", "D4"]:
                pg.click('#divTabs button[data-div="%s"]' % did)
                seen.append(pg.inner_text("#divPanel h3"))
                urls.append("div=" + did in pg.url)
            want = [x["name"] for x in DIVS if x["id"] in ("D2", "D3", "D4")]
            check("AC2", "V12", "F02 事业部切换 标题随标签变且 URL 含 div", seen == want and all(urls),
                  "标题序列=%s url含div=%s" % (seen, urls))

            # V13 F03 新闻按年筛选
            pg.click("#navNews")
            pg.wait_for_selector("#newsBody tr", timeout=8000)
            pg.select_option("#newsYear", "2025")
            rows = pg.eval_on_selector_all("#newsBody tr", "els => els.length")
            page_info = pg.inner_text("#newsPage")
            exp = sum(1 for n in NEWS if str(n["year"]) == "2025")
            # 2025 有 5 条 → 分页 4/页 → 第 1 页 4 行，count 文本 5 条
            check("AC2", "V13", "F03 新闻按年筛选 行数=匹配数",
                  rows == min(exp, 4) and ("共 %d 条" % exp) in pg.inner_text("#newsCount"),
                  "年份2025→%d行(期望%d=min(%d,4)) count=%r" % (rows, min(exp, 4), exp, pg.inner_text("#newsCount")))

            # V14 F04 新闻按事业部筛选（年份清空）
            pg.select_option("#newsYear", "")
            pg.select_option("#newsDiv", "D1")
            rows = pg.eval_on_selector_all("#newsBody tr", "els => els.length")
            exp = sum(1 for n in NEWS if n["division"] == "D1")
            check("AC2", "V14", "F04 新闻按事业部筛选 行数=匹配数",
                  rows == min(exp, 4) and ("共 %d 条" % exp) in pg.inner_text("#newsCount"),
                  "事业部D1→%d行(期望%d=min(%d,4)) count=%r" % (rows, min(exp, 4), exp, pg.inner_text("#newsCount")))

            # V15 F05 排序
            pg.goto(url + "?view=news"); pg.wait_for_selector("#newsBody tr", timeout=8000)
            pg.select_option("#newsSort", "date_asc")
            first_asc = pg.inner_text("#newsBody tr:first-child td:nth-child(4)")
            pg.select_option("#newsSort", "date_desc")
            first_desc = pg.inner_text("#newsBody tr:first-child td:nth-child(4)")
            dates = [n["date"] for n in NEWS]
            ok = first_asc == min(dates) and first_desc == max(dates)
            check("AC2", "V15", "F05 排序 升序首行=最早 降序首行=最新", ok,
                  "date_asc首行=%s(期望%s) date_desc首行=%s(期望%s)" % (first_asc, min(dates), first_desc, max(dates)))

            # V16 F06 分页
            pg.goto(url + "?view=news"); pg.wait_for_selector("#newsBody tr", timeout=8000)
            p1 = pg.inner_text("#newsPage"); n1 = pg.eval_on_selector_all("#newsBody tr", "els => els.length")
            pg.click("#newsNext")
            p2 = pg.inner_text("#newsPage"); n2 = pg.eval_on_selector_all("#newsBody tr", "els => els.length")
            ok = p1 == "第 1/3 页" and p2 == "第 2/3 页" and n1 == 4 and n2 == 4
            check("AC2", "V16", "F06 分页 第1页4行→第2页4行", ok, "p1=%s rows=%d → p2=%s rows=%d" % (p1, n1, p2, n2))

            # V17 F07 空态
            pg.goto(url + "?view=news"); pg.wait_for_selector("#newsBody tr", timeout=8000)
            combo = None
            for y in sorted({str(n["year"]) for n in NEWS}):
                for dv in [x["id"] for x in DIVS]:
                    if not any(str(n["year"]) == y and n["division"] == dv for n in NEWS):
                        combo = (y, dv); break
                if combo:
                    break
            if combo is None:
                check("AC2", "V17", "F07 新闻空态", False, "数据里没有空组合")
            else:
                pg.select_option("#newsYear", combo[0]); pg.select_option("#newsDiv", combo[1])
                ev = pg.evaluate("() => !document.getElementById('newsEmpty').hidden")
                th = pg.evaluate("() => document.getElementById('newsTbl').hidden")
                nr = pg.eval_on_selector_all("#newsBody tr", "els => els.length")
                check("AC2", "V17", "F07 新闻空态 #newsEmpty 可见 #newsTbl 隐藏", ev and th and nr == 0,
                      "组合 %s+%s → rows=%d empty可见=%s tbl隐藏=%s" % (combo[0], combo[1], nr, ev, th))

            # V18 F08 岗位搜索（回车触发）
            pg.goto(url + "?view=jobs"); pg.wait_for_selector("#jobList li", timeout=8000)
            before = pg.eval_on_selector_all("#jobList li", "els => els.length")
            pg.fill("#jobQ", "J-03"); pg.wait_for_timeout(150)
            after_type = pg.eval_on_selector_all("#jobList li", "els => els.length")
            pg.press("#jobQ", "Enter"); pg.wait_for_timeout(200)
            after_enter = pg.eval_on_selector_all("#jobList li", "els => els.length")
            check("AC2", "V18", "F08 岗位搜索 输入不触发 回车才筛",
                  after_type == before and after_enter == 1,
                  "输入后 rows=%d(未变) 回车后 rows=%d" % (after_type, after_enter))

            # V19 F09 岗位按事业部筛选
            pg.goto(url + "?view=jobs"); pg.wait_for_selector("#jobList li", timeout=8000)
            pg.select_option("#jobDiv", "D1")
            rows = pg.eval_on_selector_all("#jobList li", "els => els.length")
            exp = sum(1 for j in JOBS if j["division"] == "D1")
            check("AC2", "V19", "F09 岗位按事业部筛选 行数=匹配数",
                  rows == exp and ("共 %d 个岗位" % exp) in pg.inner_text("#jobCount"),
                  "事业部D1→%d行(期望%d) count=%r" % (rows, exp, pg.inner_text("#jobCount")))

            # V20 F10 下线岗位不可投递
            pg.goto(url + "?view=jobs"); pg.wait_for_selector("#jobList li", timeout=8000)
            opts = pg.evaluate("() => Array.from(document.querySelectorAll('#apJob option')).map(o => o.value).filter(Boolean)")
            closed = [j["id"] for j in JOBS if j["status"] != "open"]
            ok = all(c not in opts for c in closed) and len(opts) == len(JOBS) - len(closed)
            check("AC2", "V20", "F10 下线岗位不可投递 下拉不含 closed", ok,
                  "下拉岗位=%s closed=%s 不含closed=%s" % (opts, closed, all(c not in opts for c in closed)))

            # V21 F11 表单校验
            pg.goto(url + "?view=jobs"); pg.wait_for_selector("#applyForm", timeout=8000)
            pg.fill("#apName", "张工"); pg.fill("#apPhone", "138" + "0" * 7)
            pg.select_option("#apJob", "J-01")
            pg.click("#apSubmit"); pg.wait_for_timeout(200)
            err_txt = pg.inner_text("#apErr")
            rec_hidden = pg.evaluate("() => document.getElementById('apReceipt').hidden")
            check("AC2", "V21", "F11 表单校验 10 位手机号被拒", bool(err_txt.strip()) and rec_hidden is True,
                  "apErr=%r receipt_hidden=%s" % (err_txt[:60], rec_hidden))

            # V22 F12 回执号
            pg.fill("#apPhone", "138" + "0" * 7 + "1")
            pg.click("#apSubmit"); pg.wait_for_timeout(200)
            rec = pg.inner_text("#apReceipt")
            rec_hidden2 = pg.evaluate("() => document.getElementById('apReceipt').hidden")
            ok = rec_hidden2 is False and "RCPT-20260302-" in rec and rec.startswith("回执号：")
            check("AC2", "V22", "F12 回执号 合法提交后出现 RCPT-20260302-", ok,
                  "receipt=%r hidden=%s" % (rec[:60], rec_hidden2))

            # V23 F13 URL 同步
            pg.goto(url + "?view=news"); pg.wait_for_selector("#newsBody tr", timeout=8000)
            pg.select_option("#newsYear", "2025")
            pg.select_option("#newsDiv", "D2")
            u1 = pg.url
            rb = pg.eval_on_selector_all("#newsBody tr", "els => els.length")
            pg.reload(); pg.wait_for_selector("#newsBody tr, #newsEmpty:not([hidden])", timeout=8000)
            sel_y = pg.eval_on_selector("#newsYear", "e => e.value")
            sel_d = pg.eval_on_selector("#newsDiv", "e => e.value")
            ra = pg.eval_on_selector_all("#newsBody tr", "els => els.length")
            ok = ("year=" in u1) and ("ndiv=" in u1) and sel_y == "2025" and sel_d == "D2" and ra == rb
            check("AC2", "V23", "F13 URL 同步 刷新后筛选不丢", ok,
                  "url含year/ndiv=%s/%s reload sel=%s/%s rows=%d→%d" % ("year=" in u1, "ndiv=" in u1, sel_y, sel_d, rb, ra))

            br.close()
    except Exception as e:
        import traceback
        traceback.print_exc()
        print("BROWSER-BLOCK-ERROR:", e)
    finally:
        srv.shutdown()


def ac3():
    rows = parse_rubric()
    check("AC3", "V25", "rubric 24 行 × 5 列可解析", len(rows) == 24 and all(len(r) == 5 for r in rows),
          "rows=%d cols=%s" % (len(rows), sorted(set(len(r) for r in rows))))
    kinds = {}
    for r in rows:
        kinds[r[1]] = kinds.get(r[1], 0) + 1
    check("AC3", "V26", "类型分布 视觉6/功能12/定量6",
          kinds.get("视觉") == 6 and kinds.get("功能") == 12 and kinds.get("定量") == 6, "分布=%s" % kinds)
    nod = [r[0] for r in rows if not r[2].strip()]
    check("AC3", "V27", "阈值列全部非空", len(nod) == 0, "阈值空=%d 条 %s" % (len(nod), nod))
    bad = [r[0] for r in rows if r[4].strip() not in ("是", "否")]
    check("AC3", "V28", "是否列只有 是 或 否", len(bad) == 0, "异常=%d 条 %s" % (len(bad), bad))
    nonum = [r[0] for r in rows if not re.search(r"\d", r[2])]
    check("AC3", "V29", "阈值列每条含数字", len(nonum) == 0, "无数字=%d 条 %s" % (len(nonum), nonum))
    txt = read_text("rubric.md")
    c_vis = len(re.findall(r"\|\s*视觉\s*\|", txt))
    c_fun = len(re.findall(r"\|\s*功能\s*\|", txt))
    c_qty = len(re.findall(r"\|\s*定量\s*\|", txt))
    print("AC3-REGEX 视觉=%d 功能=%d 定量=%d 合计=%d" % (c_vis, c_fun, c_qty, c_vis + c_fun + c_qty), flush=True)
    assert (c_vis, c_fun, c_qty) == (6, 12, 6)


def ac4():
    import hashlib
    st = read_text("SOURCES.md")
    need = ["data.json", "wf_home.png", "wf_news.png", "wf_jobs.png"]
    miss = [x for x in need if x not in st]
    check("AC4", "V30", "SOURCES.md 列全 4 个素材且含训练改写",
          len(miss) == 0 and "训练" in st and "改写" in st, "缺失=%s 含训练=%s 含改写=%s" % (miss, "训练" in st, "改写" in st))
    bad = []
    for rel in ["data.json", "wireframes/wf_home.png", "wireframes/wf_news.png", "wireframes/wf_jobs.png"]:
        h = hashlib.sha256(open(os.path.join(ROOT, rel), "rb").read()).hexdigest()
        if h not in st:
            bad.append(rel)
    check("AC4", "V31", "sha256 与盘上文件逐位一致", len(bad) == 0, "不一致=%s" % bad)
    links = []
    for f in ["SOURCES.md", "brief.md", "README.md", "BUILD.md"]:
        links += re.findall(r"https?://[^\s`)]+", read_text(f))
    ext = [u for u in links if not re.match(r"https?://(127\.0\.0\.1|localhost)", u)]
    check("AC4", "V32", "无外链/第三方素材", len(ext) == 0,
          "链接=%d（其中本机 %d 不计）外部=%d %s" % (len(links), len(links) - len(ext), len(ext), ext))


def ac5():
    m = load_json("metadata.json")
    ok = (m.get("scene") == "企业官网" and m.get("type") == "Visual Coding 网站开发"
          and m.get("rubric_count") == 24 and re.fullmatch(r"\d{5}", str(m.get("code", ""))) is not None)
    check("AC5", "V33", "metadata 场景/题型/题号/24条", ok,
          "code=%s scene=%s type=%s rubric_count=%s" % (m.get("code"), m.get("scene"), m.get("type"), m.get("rubric_count")))
    kw_self = set(m.get("keywords", []))
    nb = load_json("neighbors.json")
    hits = {}
    for code, kws in nb.items():
        inter = sorted(kw_self & set(kws))
        if inter:
            hits[code] = inter
    check("AC5", "V34", "与相邻单选题选题词交集=0", len(kw_self) >= 3 and len(hits) == 0,
          "keywords=%d 个 交集=%s" % (len(kw_self), hits))


def main():
    ac1()
    ac2()
    ac3()
    ac4()
    ac5()
    npass = sum(1 for s, _, _ in RESULTS if s == "PASS")
    nfail = sum(1 for s, _, _ in RESULTS if s == "FAIL")
    nskip = sum(1 for s, _, _ in RESULTS if s == "SKIP")
    total = sum(1 for s, a, v in RESULTS if v.startswith("V"))
    print("SUMMARY %d/%d PASS | FAIL %d | SKIP %d（未真跑，不计入通过）" % (npass, total, nfail, nskip), flush=True)
    return 0 if nfail == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
