# 验收说明（ACCEPTANCE）

订单编号：8368 · 题号 #00089 · 企业官网 · Visual Coding 网站开发 · 专家

【验收证据（四元组）】

AC1 原文：一道完整的「企业官网·Visual Coding 网站开发·专家」题：原始需求、输入素材、参考成品、rubric 四部分齐全，放一个目录/仓库。
判定方式：一道完整的「企业官网·Visual Coding 网站开发·专家」题：原始需求、输入素材、参考成品、rubric 四部分齐全，放一个目录/仓库。 —— 对交付目录做清单断言：brief.md ≥800 字（R1→R3 三轮、14 条功能点 F01~F14）；data.json 24 条 = 4 事业部 + 12 新闻 + 8 岗位；rubric.md 24 条 Q-01..Q-24；reference/ 三文件非空；wireframes/ 三张 PNG ≥5KB。四部分都在磁盘上，逐项打印字节数。
复核命令：python tools/verify.py    # 34 条断言，逐条 [ACn] 锚点
实际输出原文：
[PASS] [AC1] V01 brief.md 存在且 ≥800 字 | brief.md=1567 字
[PASS] [AC1] V02 data.json 24 条（4 事业部 + 12 新闻 + 8 岗位） | divisions=4 news=12 jobs=8 合计=24
[PASS] [AC1] V03 rubric.md 24 条（Q-01..Q-24） | rows=24 first=Q-01 last=Q-24
[PASS] [AC1] V04 参考成品 3 文件存在且非空 | index.html=3028B styles.css=1971B app.js=11668B
[PASS] [AC1] V05 3 张线框 PNG 存在且 ≥5KB | wf_home.png=24074B wf_news.png=21620B wf_jobs.png=55615B

AC2 原文：参考成品能在干净环境启动运行，与原始需求逐条对应，达可交付水准。
判定方式：参考成品能在干净环境启动运行，与原始需求逐条对应，达可交付水准。 —— 把包复制到全新临时目录起 http 服务（python3 标准库），Playwright 真开浏览器：http=200、外网请求 0（只 127.0.0.1）、console 报错 0、375px 无横向滚动（scrollWidth ≤ 375）、可交互 ≤2000ms；再把 brief.md 的 14 条功能点逐条真点一遍：F01 首页四卡、F02 事业部切换、F03 新闻按年筛选、F04 新闻按事业部筛选、F05 排序、F06 分页、F07 新闻空态、F08 岗位搜索回车、F09 岗位按事业部筛选、F10 下线岗位不可投递、F11 表单校验、F12 回执号、F13 URL 同步、F14 焦点顺序。路径二：断言依据来自两侧——data.json 独立过滤算期望值（磁盘依据）vs 浏览器 DOM 行数、URL 与 disabled 读数（运行时依据）。
复核命令：python tools/verify.py    # 34 条断言，逐条 [ACn] 锚点
实际输出原文：
[PASS] [AC2] V06 全新目录 http=200 并渲染首页 | http=200 fresh_dir=yes
[PASS] [AC2] V07 外网请求数 = 0 | requests=4 hosts=['127.0.0.1:63902'] external=0
[PASS] [AC2] V08 console 报错数 = 0 | console_errors=0
[PASS] [AC2] V09 375px 无横向滚动 | scrollWidth=375 <= 375
[PASS] [AC2] V10 首屏可交互 ≤ 2000 ms | interactive_ms=217
[PASS] [AC2] V24 F14 焦点顺序 Tab 前 5 站 | tab=['skip', 'navHome', 'navDiv', 'navNews', 'navJobs']
[PASS] [AC2] V11 F01 首页 4 张事业部卡片 | cards=['D1', 'D2', 'D3', 'D4']
[PASS] [AC2] V12 F02 事业部切换 标题随标签变且 URL 含 div | 标题序列=['新能源事业部', '生命科学事业部', '数字科技事业部'] url含div=[True, True, True]
[PASS] [AC2] V13 F03 新闻按年筛选 行数=匹配数 | 年份2025→4行(期望4=min(5,4)) count='共 5 条（全部 12 条）'
[PASS] [AC2] V14 F04 新闻按事业部筛选 行数=匹配数 | 事业部D1→3行(期望3=min(3,4)) count='共 3 条（全部 12 条）'
[PASS] [AC2] V15 F05 排序 升序首行=最早 降序首行=最新 | date_asc首行=2024-08-19(期望2024-08-19) date_desc首行=2026-03-20(期望2026-03-20)
[PASS] [AC2] V16 F06 分页 第1页4行→第2页4行 | p1=第 1/3 页 rows=4 → p2=第 2/3 页 rows=4
[PASS] [AC2] V17 F07 新闻空态 #newsEmpty 可见 #newsTbl 隐藏 | 组合 2024+D1 → rows=0 empty可见=True tbl隐藏=True
[PASS] [AC2] V18 F08 岗位搜索 输入不触发 回车才筛 | 输入后 rows=8(未变) 回车后 rows=1
[PASS] [AC2] V19 F09 岗位按事业部筛选 行数=匹配数 | 事业部D1→3行(期望3) count='共 3 个岗位（全部 8 个）'
[PASS] [AC2] V20 F10 下线岗位不可投递 下拉不含 closed | 下拉岗位=['J-01', 'J-02', 'J-03', 'J-04', 'J-05', 'J-06', 'J-07'] closed=['J-08'] 不含closed=True
[PASS] [AC2] V21 F11 表单校验 10 位手机号被拒 | apErr='请填写 11 位手机号' receipt_hidden=True
[PASS] [AC2] V22 F12 回执号 合法提交后出现 RCPT-20260302- | receipt='回执号：RCPT-20260302-0001（已收到您的投递）' hidden=False
[PASS] [AC2] V23 F13 URL 同步 刷新后筛选不丢 | url含year/ndiv=True/True reload sel=2025/D2 rows=2→2

AC3 原文：rubric 对视觉、功能、定量结果各有可判定（是/否）的达标条件。
判定方式：rubric 对视觉、功能、定量结果各有可判定（是/否）的达标条件。 —— 解析 rubric.md 表格 24 行 × 5 列（编号/类型/阈值/判定方法/是或否）：视觉 6、功能 12、定量 6；阈值列每条含数字；是否列只允许 是 或 否；判定方法列非空。路径二：另用正则从 rubric.md 原文重数三类条目（| 视觉 | 等），与解析结果逐条相等。
复核命令：python tools/verify.py    # 34 条断言，逐条 [ACn] 锚点
实际输出原文：
[PASS] [AC3] V25 rubric 24 行 × 5 列可解析 | rows=24 cols=[5]
[PASS] [AC3] V26 类型分布 视觉6/功能12/定量6 | 分布={'视觉': 6, '功能': 12, '定量': 6}
[PASS] [AC3] V27 阈值列全部非空 | 阈值空=0 条 []
[PASS] [AC3] V28 是否列只有 是 或 否 | 异常=0 条 []
[PASS] [AC3] V29 阈值列每条含数字 | 无数字=0 条 []

AC4 原文：附素材来源与授权说明（覆盖训练并允许改写）。
判定方式：附素材来源与授权说明（覆盖训练并允许改写）。 —— SOURCES.md 逐条列 4 个素材（data.json + 3 张线框 PNG），每条含 训练 与 改写 两词；对 4 个文件重算 sha256 与 SOURCES.md 里记的 sha256 逐位比对。路径二：正则扫 SOURCES.md/brief.md/README.md/BUILD.md 的外链，除 127.0.0.1 本机地址外必须为 0。
复核命令：python tools/verify.py    # 34 条断言，逐条 [ACn] 锚点
实际输出原文：
[PASS] [AC4] V30 SOURCES.md 列全 4 个素材且含训练改写 | 缺失=[] 含训练=True 含改写=True
[PASS] [AC4] V31 sha256 与盘上文件逐位一致 | 不一致=[]
[PASS] [AC4] V32 无外链/第三方素材 | 链接=2（其中本机 2 不计）外部=0 []

AC5 原文：属指定场景与题型，不与其他单重复。
判定方式：属指定场景与题型，不与其他单重复。 —— metadata.json 断言 code=00089（五位前导零原样）、scene=企业官网、type=Visual Coding 网站开发、rubric_count=24；本单选关键词集合与 neighbors.json 里其余 6 单的关键词集合求交集，必须为空。路径二：逐单打印关键词交集结果与题号，逐对象核对不与他单重复。
复核命令：python tools/verify.py    # 34 条断言，逐条 [ACn] 锚点
实际输出原文：
[PASS] [AC5] V33 metadata 场景/题型/题号/24条 | code=00089 scene=企业官网 type=Visual Coding 网站开发 rubric_count=24
[PASS] [AC5] V34 与相邻单选题选题词交集=0 | keywords=8 个 交集={}

