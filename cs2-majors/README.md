# CS2 Major 总表

总结页面是一个自制网站“赛事库”：仓库根目录的 [`site/`](../site/)，线上地址 https://vwqcy.github.io/cs2-major/
（GitHub Pages 开通后自动发布；本地双击 `site/index.html` 也能打开）。改完数据运行 `python3 tools/build_site.py`。
左侧最上面置顶“赛事信息”（HLTV 世界排名、HLTV 年度 Top 20、当前 Major 的赛程赛制和全部战队），下面每届 Major 一项。
每届 Major 的数据单独存放（文件夹、数据文件、数据集都分开），规则见仓库根目录的 `CLAUDE.md`。

| Major | 文件夹 | majors.im | 进度 |
|---|---|---|---|
| PGL Major Singapore 2026（新加坡） | [`2026-singapore/`](2026-singapore/) | https://majors.im/2026/singapore | Stage1 总结已完成；选手数据截至第二阶段第 2 轮（11 月 28 日） |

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
  - `logos.json`、`players_sprite.json`：队标地址、选手头像拼图的索引
- `icons/`：队标（`team_<代码>.webp`，深色主题版另存 `team_<代码>-dark.webp`）、地图缩略图、选手头像拼图
- `stageN-summary.md`：阶段总结的文字版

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
