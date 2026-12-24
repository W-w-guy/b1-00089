
(function () {
  "use strict";
  var DIVS = [], NEWS = [], JOBS = [];
  var state = { view: "home", div: "D1", year: "", ndiv: "", nsort: "date_desc", npage: 1, jq: "", jdiv: "" };
  var PAGE = 4;

  function $(id) { return document.getElementById(id); }

  function parseUrl() {
    var u = new URLSearchParams(location.search);
    var v = u.get("view") || "home";
    state.view = ["home", "divisions", "news", "jobs"].indexOf(v) >= 0 ? v : "home";
    state.div = u.get("div") || "D1";
    state.year = u.get("year") || "";
    state.ndiv = u.get("ndiv") || "";
    state.nsort = u.get("nsort") || "date_desc";
    state.npage = Math.max(1, parseInt(u.get("npage") || "1", 10) || 1);
    state.jq = u.get("jq") || "";
    state.jdiv = u.get("jdiv") || "";
  }

  function writeUrl() {
    var u = new URLSearchParams();
    u.set("view", state.view);
    if (state.div && state.view === "divisions") { u.set("div", state.div); }
    if (state.view === "news") {
      if (state.year) { u.set("year", state.year); }
      if (state.ndiv) { u.set("ndiv", state.ndiv); }
      if (state.nsort !== "date_desc") { u.set("nsort", state.nsort); }
      if (state.npage > 1) { u.set("npage", String(state.npage)); }
    }
    if (state.view === "jobs") {
      if (state.jq) { u.set("jq", state.jq); }
      if (state.jdiv) { u.set("jdiv", state.jdiv); }
    }
    history.replaceState(null, "", location.pathname + "?" + u.toString());
  }

  function divName(id) {
    for (var i = 0; i < DIVS.length; i++) { if (DIVS[i].id === id) { return DIVS[i].name; } }
    return id;
  }

  function filterNews(items, st) {
    return items.filter(function (n) {
      if (st.year && String(n.year) !== String(st.year)) { return false; }
      if (st.ndiv && n.division !== st.ndiv) { return false; }
      return true;
    });
  }

  function sortNews(list, key) {
    var out = list.slice();
    if (key === "date_asc") { out.sort(function (a, b) { return a.date < b.date ? -1 : a.date > b.date ? 1 : 0; }); }
    else { out.sort(function (a, b) { return a.date > b.date ? -1 : a.date < b.date ? 1 : 0; }); }
    return out;
  }

  function paginate(list, page, size) {
    var total = Math.max(1, Math.ceil(list.length / size));
    var p = Math.min(Math.max(1, page), total);
    return { total: total, page: p, rows: list.slice((p - 1) * size, p * size) };
  }

  function filterJobs(items, st) {
    var q = (st.jq || "").trim().toLowerCase();
    return items.filter(function (j) {
      if (st.jdiv && j.division !== st.jdiv) { return false; }
      if (q) {
        var hay = (j.id + " " + j.title + " " + j.city).toLowerCase();
        if (hay.indexOf(q) < 0) { return false; }
      }
      return true;
    });
  }

  function validateApply(v) {
    var errs = [];
    if (!String(v.name || "").trim()) { errs.push("请填写姓名"); }
    if (!/^1[3-9]\d{9}$/.test(String(v.phone || "").trim())) { errs.push("请填写 11 位手机号"); }
    if (!String(v.job || "").trim()) { errs.push("请选择岗位"); }
    return errs;
  }

  function nextSeq() {
    var n = 0;
    try { n = parseInt(window.localStorage.getItem("b1_apply_seq") || "0", 10) || 0; } catch (e) { n = 0; }
    n += 1;
    try { window.localStorage.setItem("b1_apply_seq", String(n)); } catch (e) {}
    return n;
  }

  function makeReceipt(seq) { return "RCPT-20260302-" + String(seq).padStart(4, "0"); }

  function renderHome() {
    var box = $("homeCards");
    box.innerHTML = "";
    DIVS.forEach(function (d) {
      var a = document.createElement("article");
      a.setAttribute("data-div", d.id);
      var h = document.createElement("h3"); h.textContent = d.name; a.appendChild(h);
      var p = document.createElement("p"); p.textContent = d.intro + "（" + d.people + " 人）"; a.appendChild(p);
      box.appendChild(a);
    });
  }

  function renderDivisions() {
    var tabs = $("divTabs");
    tabs.innerHTML = "";
    DIVS.forEach(function (d) {
      var b = document.createElement("button");
      b.type = "button";
      b.setAttribute("role", "tab");
      b.setAttribute("data-div", d.id);
      b.setAttribute("aria-selected", d.id === state.div ? "true" : "false");
      b.textContent = d.short;
      b.addEventListener("click", function () { state.div = d.id; writeUrl(); renderDivisions(); });
      tabs.appendChild(b);
    });
    var cur = null;
    DIVS.forEach(function (d) { if (d.id === state.div) { cur = d; } });
    var p = $("divPanel");
    p.innerHTML = "";
    if (!cur) { p.textContent = "未找到该事业部"; return; }
    var h = document.createElement("h3"); h.textContent = cur.name; p.appendChild(h);
    var t = document.createElement("p"); t.textContent = cur.intro; p.appendChild(t);
    var ul = document.createElement("ul");
    [["负责人", cur.head], ["员工数", cur.people + " 人"], ["年营收", cur.revenue_m + " 百万元"], ["所在地", cur.city]].forEach(function (kv) {
      var li = document.createElement("li"); li.textContent = kv[0] + "：" + kv[1]; ul.appendChild(li);
    });
    p.appendChild(ul);
  }

  function fillNewsFilters() {
    var ys = []; NEWS.forEach(function (n) { if (ys.indexOf(String(n.year)) < 0) { ys.push(String(n.year)); } });
    ys.sort();
    var sy = $("newsYear"); sy.innerHTML = "";
    var o0 = document.createElement("option"); o0.value = ""; o0.textContent = "全部"; sy.appendChild(o0);
    ys.forEach(function (y) { var o = document.createElement("option"); o.value = y; o.textContent = y; sy.appendChild(o); });
    sy.value = state.year;
    var sd = $("newsDiv"); sd.innerHTML = "";
    var o1 = document.createElement("option"); o1.value = ""; o1.textContent = "全部"; sd.appendChild(o1);
    DIVS.forEach(function (d) { var o = document.createElement("option"); o.value = d.id; o.textContent = d.short; sd.appendChild(o); });
    sd.value = state.ndiv;
    var ss = $("newsSort"); ss.innerHTML = "";
    [["date_desc", "日期降序"], ["date_asc", "日期升序"]].forEach(function (it) {
      var o = document.createElement("option"); o.value = it[0]; o.textContent = it[1]; ss.appendChild(o);
    });
    ss.value = state.nsort;
  }

  function renderNews() {
    fillNewsFilters();
    var filtered = filterNews(NEWS, state);
    var sorted = sortNews(filtered, state.nsort);
    var pg = paginate(sorted, state.npage, PAGE);
    state.npage = pg.page;
    var tb = $("newsBody"); tb.innerHTML = "";
    pg.rows.forEach(function (n) {
      var tr = document.createElement("tr");
      tr.setAttribute("data-news", n.id);
      [n.id, n.title, divName(n.division), n.date, n.status].forEach(function (v) {
        var td = document.createElement("td"); td.textContent = v; tr.appendChild(td);
      });
      tb.appendChild(tr);
    });
    $("newsCount").textContent = "共 " + filtered.length + " 条（全部 " + NEWS.length + " 条）";
    $("newsPage").textContent = "第 " + pg.page + "/" + pg.total + " 页";
    $("newsPrev").disabled = pg.page <= 1;
    $("newsNext").disabled = pg.page >= pg.total;
    $("newsTbl").hidden = filtered.length === 0;
    $("newsEmpty").hidden = filtered.length !== 0;
  }

  function fillJobFilters() {
    var sd = $("jobDiv"); sd.innerHTML = "";
    var o1 = document.createElement("option"); o1.value = ""; o1.textContent = "全部"; sd.appendChild(o1);
    DIVS.forEach(function (d) { var o = document.createElement("option"); o.value = d.id; o.textContent = d.short; sd.appendChild(o); });
    sd.value = state.jdiv;
    var sj = $("apJob"); sj.innerHTML = "";
    var o2 = document.createElement("option"); o2.value = ""; o2.textContent = "请选择岗位"; sj.appendChild(o2);
    JOBS.forEach(function (j) {
      if (j.status !== "open") { return; }
      var o = document.createElement("option"); o.value = j.id; o.textContent = j.title + "（" + j.city + "）"; sj.appendChild(o);
    });
  }

  function renderJobs() {
    fillJobFilters();
    var list = filterJobs(JOBS, state);
    var ul = $("jobList"); ul.innerHTML = "";
    list.forEach(function (j) {
      var li = document.createElement("li");
      li.setAttribute("data-job", j.id);
      li.textContent = j.id + " · " + j.title + " · " + divName(j.division) + " · " + j.city + " · 招 " + j.headcount + " 人 · " + (j.status === "open" ? "在招" : "已下线");
      ul.appendChild(li);
    });
    $("jobCount").textContent = "共 " + list.length + " 个岗位（全部 " + JOBS.length + " 个）";
    $("jobList").hidden = list.length === 0;
    $("jobEmpty").hidden = list.length !== 0;
  }

  function renderView() {
    ["home", "divisions", "news", "jobs"].forEach(function (v) { $("view-" + v).hidden = state.view !== v; });
    var map = { home: "navHome", divisions: "navDiv", news: "navNews", jobs: "navJobs" };
    Object.keys(map).forEach(function (k) {
      if (k === state.view) { $(map[k]).setAttribute("aria-current", "page"); }
      else { $(map[k]).removeAttribute("aria-current"); }
    });
  }

  function setView(v) { state.view = v; writeUrl(); renderView(); }

  function submitApply(ev) {
    ev.preventDefault();
    var v = { name: $("apName").value, phone: $("apPhone").value, job: $("apJob").value };
    var errs = validateApply(v);
    if (errs.length) {
      $("apErr").textContent = errs.join("; ");
      $("apReceipt").hidden = true;
      return false;
    }
    $("apErr").textContent = "";
    var r = makeReceipt(nextSeq());
    $("apReceipt").textContent = "回执号：" + r + "（已收到您的投递）";
    $("apReceipt").hidden = false;
    $("applyForm").reset();
    return true;
  }

  function bind() {
    $("navHome").addEventListener("click", function (e) { e.preventDefault(); setView("home"); });
    $("navDiv").addEventListener("click", function (e) { e.preventDefault(); setView("divisions"); });
    $("navNews").addEventListener("click", function (e) { e.preventDefault(); setView("news"); });
    $("navJobs").addEventListener("click", function (e) { e.preventDefault(); setView("jobs"); });
    $("newsYear").addEventListener("change", function () { state.year = $("newsYear").value; state.npage = 1; writeUrl(); renderNews(); });
    $("newsDiv").addEventListener("change", function () { state.ndiv = $("newsDiv").value; state.npage = 1; writeUrl(); renderNews(); });
    $("newsSort").addEventListener("change", function () { state.nsort = $("newsSort").value; state.npage = 1; writeUrl(); renderNews(); });
    $("newsPrev").addEventListener("click", function () { state.npage -= 1; writeUrl(); renderNews(); });
    $("newsNext").addEventListener("click", function () { state.npage += 1; writeUrl(); renderNews(); });
    $("jobDiv").addEventListener("change", function () { state.jdiv = $("jobDiv").value; writeUrl(); renderJobs(); });
    $("jobQ").addEventListener("keydown", function (e) {
      if (e.key !== "Enter") { return; }
      e.preventDefault();
      state.jq = $("jobQ").value;
      writeUrl();
      renderJobs();
    });
    $("applyForm").addEventListener("submit", submitApply);
  }

  function init() {
    parseUrl();
    bind();
    fetch("../data.json").then(function (r) { return r.json(); }).then(function (d) {
      DIVS = d.divisions; NEWS = d.news; JOBS = d.jobs;
      $("jobQ").value = state.jq;
      renderHome();
      renderView();
      renderDivisions();
      renderNews();
      renderJobs();
      window.__appReady = true;
    }).catch(function (e) { window.__appError = String(e); });
  }

  if (document.readyState === "loading") { document.addEventListener("DOMContentLoaded", init); }
  else { init(); }

  window.__b1 = { state: state, validateApply: validateApply, makeReceipt: makeReceipt, paginate: paginate };
})();
