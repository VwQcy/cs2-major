# CS2 Major 总表

总结页面是一个自制网站“赛事库”：仓库根目录的 [`site/`](../site/)，线上地址 https://vwqcy.github.io/cs2-major/
（推到 main 后自动发布；本地双击 `site/index.html` 也能打开）。改完数据先运行 `python3 tools/site_data.py <Major 文件夹>`
生成网站数据，再运行 `python3 tools/build_site.py`。
左侧最上面置顶“赛事信息”（HLTV 世界排名、HLTV 年度 Top 20、当前 Major 的赛程赛制和全部战队），下面每届 Major 一项。
每届 Major 的数据单独存放（文件夹、数据文件、数据集都分开），规则见仓库根目录的 `CLAUDE.md`。

| Major | 文件夹 | majors.im | 进度 |
|---|---|---|---|
| PGL Major Singapore 2026（新加坡） | [`2026-singapore/`](2026-singapore/) | https://majors.im/2026/singapore | Stage1、Stage2 总结已完成（竞猜 2/10、4/10）；Stage3 作业 12/2 开赛前提交；选手数据截至第二阶段结束 |

## 全局信息：`info/`

- `hltv_teams.json`：HLTV 世界排名（日期、来源、名次和积分）。HLTV 拒绝这个环境，靠网页搜索读取并交叉核对后手写
- `hltv_top20.json`：HLTV 年度 Top 20 选手和第 21–30 名荣誉提名（目前是 2025 年版）
- `data.json`、`icons/`：`tools/info_data.py` 生成（是否参加当前 Major、选手现在的战队、照片、非 Major 战队的队标）

## 每届 Major 文件夹里有什么

- `major.json`：名称、各阶段日期和 bo3.gg 编号、战队名对照（majors.im 代码 → 本届正式名称 → bo3.gg 名称）
- `data/`
  - `majors_im.json`：majors.im 的赛事数据（Valve 排名、已出比分）
  - `matches.json`、`players.json`、`team_maps.json`：`major_data.py` 生成，只含这届 Major 的比赛（选手数据只用这些）
  - `team_form.json`：`bo3_form.py` 生成，32 支战队近三个月的地图战绩（`pre` 开赛前三个月，`cur` 到今天）
  - `hltv_ranks.json`：这届 Major 用的 HLTV 排名（开赛前一周的版本）
  - `stageN_notes.json`、`stageN_data.json`：每队一句话速评；`stage_data.py` 生成的阶段总结数据（爆冷按 HLTV 排名）
  - `stageN_pickem.json`：游戏里提交的竞猜（截图）和每个选择错在哪
  - `stageN_match_players.json`：`match_players.py` 生成，每场比赛每名选手的 Rating 和本场最佳
  - `stage_rounds.json`：逐轮复盘（每个阶段每一轮发生了什么、对下一轮配对的影响）
  - `team_profiles.json`：32 支战队的背景（阵容和角色、打法、Major 之前的近况）；只写 Major 之前的事，阶段内的表现写在各阶段速评里
  - `stage3_seeds.json`、`stage3_odds.json`：第三阶段的排位和第一轮对阵（majors.im）、第一轮赛前赔率（bo3.gg）
  - `stage3_model.json`：`swiss_model.py` 的模拟结果（各队各战绩概率、两两 BO3 胜率、模拟选图）
  - `stage3_recent.json`：`recent_players.py` 生成，第三阶段 16 支战队 10 月以来的选手 Rating 和 8 月中以来的赛事比分
  - `stage3_picks.json`、`stage3_paths.json`：第三阶段的竞猜（理由、风险、概率）和逐轮推演
  - `logos.json`、`players_sprite.json`：队标地址、选手头像拼图的索引
- `icons/`：队标（`team_<代码>.webp`，深色主题版另存 `team_<代码>-dark.webp`）、地图缩略图、选手头像拼图、majors.im 推演截图（`s3_branch_*.webp`）
- `stageN-summary.md`：阶段总结的文字版；`stage3-picks.md`：第三阶段竞猜作业的文字版

## 新的一届 Major 开始时

1. 新建 `cs2-majors/<年份>-<城市>/`，照着 `2026-singapore/major.json` 写一份新的 `major.json`
   （bo3.gg 编号用 `/api/v1/tournaments?filter[tournaments.slug][eq]=…` 查）。
2. `python3 tools/majors_im.py <majors.im 路径> <文件夹>/data/majors_im.json`
3. `NODE_PATH=$(npm root -g) node tools/majors_view.js <majors.im 路径> --logos <文件夹>/data/logos.json`，
   再 `python3 tools/cs2_icons.py <文件夹>/data/logos.json <文件夹>/icons`
4. `python3 tools/bo3_form.py <文件夹>`；比赛开打后 `python3 tools/major_data.py <文件夹>`、`python3 tools/player_photos.py <文件夹>`
5. 更新 `info/hltv_teams.json`，运行 `python3 tools/info_data.py info <文件夹>`
6. 在赛事库网站新增这一届：`site/data/` 里放这届自己的数据文件，在 `site/data/sources.json` 登记带前缀的数据集，
   在 `site/index.html` 的侧栏和正文加这一届；运行 `python3 tools/build_site.py`，在上面的总表里加一行。

## 每次做竞猜预测（工具）

1. `python3 tools/majors_im.py /2026/singapore <文件夹>/data/majors_im.json`，在 majors.im 上看排位和第一轮对阵，写 `stageN_seeds.json`；
   `NODE_PATH=$(npm root -g) node tools/majors_click.js /2026/singapore S3 out.png navi nemi` 把关键的第一轮结果设一遍、截图看第二轮配对。
2. `python3 tools/bo3_form.py <文件夹>`（近三个月战绩，同时缓存各队的 bo3.gg 比赛记录），`stageN_odds.json` 写第一轮赔率。
3. `python3 tools/recent_players.py <文件夹> <起始日> <战队…> --events <起始日> --out <文件夹>/data/stageN_recent.json`
4. `python3 tools/swiss_model.py <文件夹> N --sims 150000 --out <临时目录>/model.json`，
   `python3 tools/pickem_opt.py <临时目录>/model.json` 找“至少对 5 个”概率最高的组合；用 `W_RES`、`R1_PULL` 环境变量换权重重跑，看哪些选择稳定。
5. 把模型结果存为 `data/stageN_model.json`，写 `stageN_picks.json`、`stageN_paths.json`，`python3 tools/site_data.py <文件夹>`，`python3 tools/build_site.py`。
