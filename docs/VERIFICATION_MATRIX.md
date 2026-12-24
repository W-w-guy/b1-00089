# 验证矩阵（AC → 断言编号 → 硬阈值 → 复核命令）

| AC | 断言编号 | 硬阈值 | 复核命令 |
|---|---|---|---|
| AC1 | V01 V02 V03 V04 V05 | brief ≥800 字；data 4+12+8=24；rubric 24 行；reference 3 文件；PNG ≥5KB | python tools/verify.py |
| AC2 | V06 V07 V08 V09 V10 V11-V24 | http=200；外网 0；console 0；scrollWidth≤375；可交互≤2000ms；14 功能点逐条 | python tools/verify.py |
| AC3 | V25 V26 V27 V28 V29 | 24 行×5 列；6/12/6；阈值含数字；是/否 | python tools/verify.py |
| AC4 | V30 V31 V32 | 4 素材全列；含训练+改写；sha256 逐位；外部链接 0 | python tools/verify.py |
| AC5 | V33 V34 | code/scene/type/24；与其余 6 单关键词交集=0 | python tools/verify.py |

## 变异与注入（故意改坏 → 必须变红）

| 编号 | 改坏什么 | 预期结果 |
|---|---|---|
| M01 | app.js 新闻按事业部筛选失效 | V14 必红 |
| M02 | app.js 日期升序改降序 | V15 必红 |
| M03 | app.js 每页 4 改 6 | V16 必红 |
| M04 | app.js 手机号正则 11→10 位 | V21 必红 |
| M05 | app.js 下线岗位进入下拉 | V20 必红 |
| M06 | data.json 改一个新闻编号 | V31 必红 |
| I01 | 删 rubric.md | V03 必红 |
| I02 | data.json 删一条新闻 | V02 必红 |
| I03 | SOURCES.md 改一位 sha256 | V31 必红 |
| I04 | 删 wireframes/wf_news.png | V05 必红 |

