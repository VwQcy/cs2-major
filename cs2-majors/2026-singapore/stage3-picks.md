# PGL Major Singapore 2026 · Stage3 竞猜作业

网站（赛事库 → 新加坡 Major → Stage3 竞猜）：https://vwqcy.github.io/cs2-major/#s3-picks
做于 2026-12-02 07:25（新加坡时间），第一场 12:00 开打、竞猜随之锁定。第三阶段全部 BO3。

## 10 个选择（#数字是 HLTV 世界排名，11 月 23 日版）

| 槽位 | 战队 | 模型概率 | 理由 | 风险 |
|---|---|---|---|---|
| 3-0 | #4 Vitality | 30% | ESL Pro League S24、StarSeries 冠军；第一轮对 G2 市场 76% | 最近三次输给 MOUZ；两队都 2-0 时第三轮很可能碰 FURIA |
| 3-0 | #1 FURIA | 29% | 最近 4 个赛事 3 个冠军，决赛 3-0 Spirit；第一轮对 NIP 市场 73% | IEM 北京输给 The MongolZ、BB Team；NIP 本届 7 场赢 6 场 |
| 晋级 | #2 MOUZ | 54% | IEM 北京 11-0 张图夺冠，进淘汰赛的概率 82% 全场最高 | 第一轮碰 FUT；打成 3-0（28%）就落空 |
| 晋级 | #3 Spirit | 50% | EWC、BLAST Open 冠军，BLAST Rivals 亚军；第一轮对 Astralis 市场 79% | 第二轮大概率碰 Aurora；也可能 3-0（26%） |
| 晋级 | #11 FUT | 50% | 第二阶段 3-0，dem0n 1.27；EWC 亚军，赢过 MOUZ、FURIA、Vitality | 第一轮先碰 MOUZ |
| 晋级 | #6 Aurora | 43% | StarSeries 亚军；第一轮对 The One 市场 63% | 11 月 4 日后没打过正式比赛 |
| 晋级 | #7 BB Team | 44% | Thunderpick 亚军、IEM 北京四强；第一轮输赢两条路都像 3-1/3-2 | 第一轮对 Nemiga 接近五五开 |
| 晋级 | #8 NAVI | 42% | IEM 北京四强；第一轮碰低迷的 Legacy（市场 70%） | 第二阶段 3-2，连续高强度 |
| 0-3 | #15 Legacy | 28% | 10 月以来 15 场 3 胜 12 负、4 连败，赛前换人；第一轮对 NAVI 只有 30% | 第二轮可能碰 100 Thieves，能拿一场 |
| 0-3 | #19 Astralis | 27% | 第一轮碰 Spirit（市场 21%），新指挥 siuhy 才来一个多月 | 第二阶段 3-1；BB Team 输掉第一轮时第二轮会碰 Legacy |

整体把握：15 万次模拟里至少猜对 5 个的概率约 35%，平均猜对 3.96 个。
同等把握的替换（差别都在 1 个百分点以内）：FURIA↔Spirit（3-0）、NAVI↔Falcons（晋级）、Astralis↔100 Thieves（0-3）。

## 推演过的轮次和分支

- **第一轮**：8 场逐一看了模型胜率和赛前赔率（thunderpick，12/2 07:10 读取，已去掉抽水），以及双方近三个月各图战绩推出的可能选图。
- **第二轮**（majors.im 截图在 `icons/s3_branch_*.webp`）：
  - 主线（BB Team、NAVI 赢）：1-0 组 MOUZ–NAVI、Vitality–Falcons、FURIA–BB Team、Aurora–Spirit；0-1 组 Legacy–100 Thieves、FUT–Nemiga、G2–Astralis、NIP–The One。
  - Nemiga 赢 BB Team：0-1 组 Legacy–Astralis 直接碰面，两个 0-3 最多对一个。
  - FUT 爆冷 MOUZ：FURIA 第二轮碰 FUT，MOUZ 掉进 0-1 组碰 100 Thieves。
- **第三轮**：四支热门都 2-0 时多半是 MOUZ–Spirit、Vitality–FURIA；Vitality、FURIA 两个 3-0 最多中一个，但“至少中一个”的概率 53.5% 在所有组合里最高。
- **第四、五轮**：中游的 BB Team、Aurora、NAVI、FUT 最常走 1-1 → 2-1/1-2 → 3-1/3-2，放进晋级槽位。

## 方法

`tools/swiss_model.py`：战队强度 = 近 120 天 bo3.gg 地图战绩（Bradley-Terry，45 天半衰期，B、C 级比赛降权）65% + HLTV 积分 35%，
第一轮每组再向赛前赔率靠拢一半；BO3 按 A 禁、B 禁、A 选、B 选、A 禁、B 禁、决胜图模拟选图；瑞士轮按战绩、Buchholz 分、开赛排位配对（和 majors.im 一致）。
`tools/pickem_opt.py` 在模拟结果上找“至少对 5 个”概率最高的组合。数据：`data/stage3_model.json`、`stage3_odds.json`、`stage3_recent.json`。
