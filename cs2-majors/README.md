# CS2 Major 总表

每届 Major 单独一个文件夹、单独一份数据和总结页面，数据不混用（规则见仓库根目录的 `CLAUDE.md`）。

| Major | 文件夹 | majors.im | 总结页面 | 进度 |
|---|---|---|---|---|
| PGL Major Singapore 2026（新加坡） | [`2026-singapore/`](2026-singapore/) | https://majors.im/2026/singapore | https://vwqcy.github.io/cs2-major/ | Stage1 总结已完成；数据截至第二阶段第 2 轮（11 月 28 日） |

## 每个文件夹里有什么

- `major.json`：名称、各阶段日期和 bo3.gg 编号、战队名对照（majors.im 代码 → 本届正式名称 → bo3.gg 名称）、总结页面链接
- `data/`
  - `majors_im.json`：majors.im 的赛事数据（世界排名、已出比分）
  - `matches.json`、`players.json`、`team_maps.json`：`major_data.py` 生成，只含这届 Major 的比赛
  - `stageN_notes.json`：每队一句话速评；`stageN_data.json`：`stage_data.py` 生成的阶段总结数据
  - `logos.json`、`players_sprite.json`：队标地址、选手头像拼图的索引
- `icons/`：队标（`team_<代码>.webp`，有深色主题版的另存 `team_<代码>-dark.webp`）、地图缩略图、选手头像拼图
- `stageN-summary.md`：阶段总结的文字版

## 新的一届 Major 开始时

1. 新建 `cs2-majors/<年份>-<城市>/`，照着 `2026-singapore/major.json` 写一份新的 `major.json`
   （bo3.gg 编号用 `/api/v1/tournaments?filter[tournaments.slug][eq]=…` 查）。
2. `python3 tools/majors_im.py <majors.im 路径> <文件夹>/data/majors_im.json`
3. `NODE_PATH=$(npm root -g) node tools/majors_view.js <majors.im 路径> --logos <文件夹>/data/logos.json`，
   再 `python3 tools/cs2_icons.py <文件夹>/data/logos.json <文件夹>/icons`
4. 比赛开打后：`python3 tools/major_data.py <文件夹>`、`python3 tools/player_photos.py <文件夹>`
5. 新建这届 Major 自己的总结页面，在上面的总表里加一行。
