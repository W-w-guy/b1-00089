# 验收 rubric（24 条）

> 评分者按本表逐条打「是 / 否」，不需要运行代码时按「判定方法」手工核对。
> 视觉 6 条 / 功能 12 条 / 定量 6 条。

| 编号 | 类型 | 阈值 | 判定方法 | 是/否 |
|---|---|---|---|---|
| Q-01 | 视觉 | 正文对比度 ≥ 4.5:1 | 取页面 3 处正文文本算 WCAG 对比度，最低值 ≥ 4.5 | 是 |
| Q-02 | 视觉 | 375px 宽无横向滚动 | 375px 视口下 document.documentElement.scrollWidth ≤ 375 | 是 |
| Q-03 | 视觉 | 新闻表头 5 列 | 读 #newsTbl thead th 数量 = 5 | 是 |
| Q-04 | 视觉 | 控件高度 ≥ 32px | 读 #jobQ / #newsYear / #apSubmit 的 boundingBox 高度，每个 ≥ 32 | 是 |
| Q-05 | 视觉 | 焦点可见：outline 宽度 ≥ 2px | Tab 到链接时 getComputedStyle(el).outlineWidth 解析后的像素 ≥ 2 | 是 |
| Q-06 | 视觉 | 首屏 h1 字号 ≥ 24px | 读 #h1 的计算字号 ≥ 24 | 是 |
| Q-07 | 功能 | F01 首页四张事业部卡片 | 数 #homeCards article 数量 = 4 且 data-div 集合 = D1..D4 | 是 |
| Q-08 | 功能 | F02 事业部切换：点标签后详情变该事业部 | 点 3 个不同标签，读 #divPanel h3 文本依次变化且 URL 含 div= | 是 |
| Q-09 | 功能 | F03 新闻按年筛选：行数 = data.json 匹配数 | 选年份 2025，数 #newsBody tr 行数，与 data.json 过滤结果比对 | 是 |
| Q-10 | 功能 | F04 新闻按事业部筛选：行数 = 匹配数 | 选事业部 D1（年份全部），数行数与 data.json 比对 | 是 |
| Q-11 | 功能 | F05 排序：切换升序后首行日期 ≤ 末行日期 | 选 date_asc，读首末行日期比对；再切 date_desc 反向 | 是 |
| Q-12 | 功能 | F06 分页：每页 4 条，第 2 页有 4 条 | 默认 12 条 → 第 1/3 页 4 行，点下一页 第 2/3 页 4 行 | 是 |
| Q-13 | 功能 | F07 新闻空态：#newsEmpty 可见 #newsTbl 隐藏 | 选一个无匹配组合，读 #newsEmpty 与 #newsTbl 的 hidden | 是 |
| Q-14 | 功能 | F08 岗位搜索：输入不触发、回车才筛 | 输入关键字读行数不变，按 Enter 后行数减少 | 是 |
| Q-15 | 功能 | F09 岗位按事业部筛选：行数 = 匹配数 | 选事业部下拉，数 #jobList li 行数与 data.json 比对 | 是 |
| Q-16 | 功能 | F10 下线岗位不可投递：下拉里不含 closed 岗位 | 读 #apJob option 的 value 集合，不含 J-08（closed） | 是 |
| Q-17 | 功能 | F11 表单校验：10 位手机号被拒且错误提示可见 | 填 10 位手机号提交，读 #apErr 非空且 #apReceipt 隐藏 | 是 |
| Q-18 | 功能 | F12 回执号：合法提交后出现 RCPT-20260302- 前缀 | 填合法三项提交，读 #apReceipt 文本前缀 | 是 |
| Q-19 | 定量 | data.json 24 条（4 + 12 + 8） | JSON.parse 后 divisions=4 news=12 jobs=8 合计 24 | 是 |
| Q-20 | 定量 | 首屏可交互 ≤ 2000 ms | 从 goto 到 #homeCards article 出现的耗时 ≤ 2000 | 是 |
| Q-21 | 定量 | 外网请求数 = 0 | 记录 page request，host 非 127.0.0.1 的计数 = 0 | 是 |
| Q-22 | 定量 | console error 数 = 0 | 记录 console type=error 的计数 = 0 | 是 |
| Q-23 | 定量 | 新闻总页数 = 3（ceil(12/4)） | 默认状态下 #newsPage 文本 = 第 1/3 页 | 是 |
| Q-24 | 定量 | 每页新闻行数 ≤ 4 | 第 1 页 #newsBody tr 数 == 4 | 是 |
