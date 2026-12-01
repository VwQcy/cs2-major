# CS2 Major 竞猜（Pick'Em）预测项目

用户的目标：每届 CS2 Major 拿到竞猜钻石币（全部 11 项挑战；每个瑞士轮阶段 10 个竞猜至少对 5 个）。
我是分析师本人：预测和总结都用自己的数据和判断，不引用、不汇总任何主播或专家的作业。

## 数据怎么分、用哪段时间

- 每届 Major 一个文件夹：`cs2-majors/<年份>-<城市>/`（例如 `2026-singapore`），里面有 `major.json`（各阶段的
  bo3.gg 编号、战队名对照、总结页面链接）、`data/`、`icons/`、`stageN-summary.md`。总表见 `cs2-majors/README.md`。
- **选手数据只用这届 Major 自己的比赛**（Rating、KDA、ADR 等，`major_data.py`），不掺其他赛事，也不掺上一届 Major。
- **地图池胜率和战队状态用近三个月的全部正式比赛**（含这届 Major，`bo3_form.py` → `data/team_form.json`）：
  `pre` = Major 开赛前三个月（看赛前判断对不对），`cur` = 到今天为止的三个月（现在的地图胜率）。
- **排名用 HLTV 世界排名**：所有战队名字前面标 HLTV 排名（例如 #22 NIP），爆冷也按 HLTV 排名算。
  Valve 排名（VRS，majors.im 上的排名）只用来说明分组和对阵。
- 全局信息（HLTV 排名、HLTV 年度 Top 20 选手）放 `cs2-majors/info/`，不属于任何一届 Major。

## 总结页面 = 赛事库

一个自制网站：仓库根目录的 `site/`（“CS2 Major 赛事库”），不依赖 Claude，任何浏览器都能打开。
仓库是公开的 `VwQcy/cs2-major`，只放 CS2，其他私人项目不要放进来。
线上地址 https://vwqcy.github.io/cs2-major/ （`.github/workflows/pages.yml` 在推到 main 后自动发布）。本地直接双击 `site/index.html` 也能看。
原来的 Claude 网页（artifact）已经不用了，不要再往那里写。
- 文件：`site/index.html`（页面和绘制脚本）、`site/js/dash.js`（小型运行时：`dash.loader/calc/data/draw`）、
  `site/js/site.js`（主题切换、数据集清单）、`site/css/site.css`、`site/data/`（`sources.json` 列出每个数据集
  对应哪个数据文件；数据文件本身是 JSON）、`site/img/`（从 `cs2-majors/*/icons/` 复制，不要手改）。
- 网站数据 `site/data/singapore_2026.json` 由 `python3 cs2-majors/tools/site_data.py cs2-majors/<Major>` 从这届的 `data/`
  生成（同时刷新 `info.json` 里 32 支战队的战绩），不要手改；新数据集要在 `site/data/sources.json` 登记、在页面脚本里加 loader。
- 改完数据或图标后运行 `python3 cs2-majors/tools/build_site.py`：复制图标、生成 `site/data/data.js`、检查路径。
  然后用无头浏览器打开 `site/index.html` 截图检查（电脑宽度、手机宽度、浅色和深色），控制台不能有报错。
- 仓库公开：不要提交密码、令牌、个人邮箱或其他私人信息。
- 发布：用户允许直接推到 main（2026-11-30）。检查通过后在工作分支提交，再快进合并推到 `main`，
  Pages 工作流会自动发布；不用开 PR。
- 左侧“赛事库”：第一项是“赛事信息”（排第一，但不做置顶样式），下面每届 Major 一项，展开是各阶段总结。
  下一届 Major 开赛后在这里新增一项。任何屏幕宽度下赛事库都在屏幕左侧：电脑上是完整侧栏（« 可收成窄栏），
  平板上窄一点，手机上是一条窄栏（图标加短名字，底部“展开”从左侧拉出完整列表），不要改成顶部横条。
  侧栏里每一项可以展开/收起（当前打开的那一项自动展开），带“全部展开 / 全部折叠 / 回到顶部”；正文每一部分点标题栏可以折叠。
- “赛事信息”放：赛事概况（赛程、赛制、地图池、竞猜规则）、参赛战队、HLTV 世界排名、HLTV 年度 Top 20、
  近三个月地图胜率（不区分是不是 Major 的比赛，可按地图排序）、本届 Major 全部选手数据。
- 每个阶段的总结里，地图胜率只算这一阶段的比赛；完整选手表不放在阶段总结里，统一在“赛事信息”。
- 各阶段分清：阶段总结的速评、逐轮复盘、选手 Rating 只写这一阶段；战队背景（`data/team_profiles.json`：阵容和角色、打法、
  Major 之前的近况）只写 Major 之前的事，阶段内的表现不要写进背景。
- 每个阶段总结有：总览、我的竞猜 vs 结果、逐轮复盘（每一轮发生了什么、对下一轮配对的影响，`data/stage_rounds.json`）、
  每场比分地图和本场最佳、这一阶段的地图胜负、战队速评（含背景和这一阶段每名选手的 Rating）、总结经验。
- 下一阶段开赛前在这届 Major 下面加“StageN 竞猜”：我的作业（10 个选择、理由、风险、概率）、第一轮逐场分析、
  逐轮推演（majors.im 分支截图）、概率表、战队背景。
- 每届 Major 用自己的数据文件和带前缀的数据集（新加坡：`site/data/singapore_2026.json` → `sg_*`；
  赛事信息：`site/data/info.json` → `info_*`），不同 Major 的数据不放进同一个数据集。
- 界面是 CS2 风格（深色 HUD 栏、CS2 橙色、#排名徽章、地图缩略图），浅色和深色主题都要能看。
- 逐轮形势照 majors.im 的样子做：每列一轮、按战绩分组、每张小卡一场比赛，本轮晋级/淘汰的战队单独框出来。

## 每次做预测

1. **必须用 majors.im 一轮一轮查看各种可能性**：majors.im 是瑞士轮模拟器。每次预测都按轮推演：
   把这一轮每场的胜负组合都设一遍，看下一轮会出现哪些对阵、每支战队的晋级/淘汰路径、可能被逼去打哪张图。
   `cs2-majors/tools/majors_view.js` 用无头浏览器打开 majors.im 并截图（在未开打的对阵上点选胜者，后面几轮会自动重算）；
   `cs2-majors/tools/majors_im.py` 只负责读出赛事数据（Valve 排名、已出比分）作为推演起点。
   答复里写明推演了哪几轮、哪些关键分支。
2. **用 bo3.gg 补数据**：`bo3_form.py` 拉各队近三个月的地图战绩，`major_data.py` 拉这届 Major 已打完的比赛和选手数据，
   `recent_players.py` 拉还没在本届出场的战队最近的选手 Rating 和赛事比分；第一轮赛前赔率从 bo3.gg 比赛接口的 `bet_updates` 读
   （只用未开赛比赛的赔率：已结束比赛存的是临场赔率，已经知道结果）。
   `swiss_model.py` 模拟整个阶段（地图战绩 65% + HLTV 积分 35%，第一轮向赔率靠拢一半），`pickem_opt.py` 找“至少对 5 个”
   概率最高的组合；换权重（`W_RES`、`R1_PULL`）重跑，只把稳定的选择当结论。`majors_click.js` 在 majors.im 上设分支截图。
   网页抓取（WebFetch）在这个环境里打不开任何外网页面，背景资料用网页搜索读。
3. 按 `cs2-majors/lessons.md` 的思路判断：近况比排名重要、BO1 看地图、BO3 看整体、3-0 看路径、
   名气和新阵容打折、亚洲 Major 的亚太战队、0-3 找“战绩有水分”的战队。
4. 输出完整 10 个选择（2 个 3-0、6 个 3-1/3-2、2 个 0-3），每个附一句理由和风险，并说明整体把握。
5. 竞猜在这一阶段第一场开打时锁定：先算清开赛时间（bo3.gg 赛程，换成新加坡时间），先把作业发给用户，再更新网站。
   第三阶段全部是 BO3。

## 用语

这是 CS2（射击游戏）的 Major。只用 CS2 用语：战队、地图、回合、BO1/BO3、晋级、淘汰、上半场/下半场、加时。
不要用球类用语（例如“赢球”“输球”“出线”“主场”）。
- 不用“种子”“种子顺位”：说战队名；比强弱说“HLTV 排名”，讲分组对阵时说“Valve 排名”。
- 爆冷 = HLTV 排名靠后的战队获胜。
- 战队名用这届 Major 的正式名称（以 majors.im 为准），例如 PVISION（也称 PARIVISION）、GOSH（也称 BC.Game）、
  The One（也称 1win）、BB Team（也称 BetBoom），对照写在 `major.json` 里。

## 每个阶段结束后

1. `python3 cs2-majors/tools/major_data.py cs2-majors/<Major>` 更新比赛、选手、这届的地图战绩；
   `python3 cs2-majors/tools/bo3_form.py cs2-majors/<Major>` 更新近三个月地图战绩；
   `python3 cs2-majors/tools/match_players.py cs2-majors/<Major> N` 生成每场比赛的选手数据和本场最佳。
   用户发来竞猜截图后写 `data/stageN_pickem.json`。
2. 更新 HLTV 排名（见下），写 `data/hltv_ranks.json`；写 `data/stageN_notes.json`（每队一句话速评），再运行
   `python3 cs2-majors/tools/stage_data.py cs2-majors/<Major> N` 生成 `data/stageN_data.json`。
3. 做“StageN 总结”，放进这届 Major 在赛事库（`site/`）里的那一项：结果、我的竞猜 vs 最终结果、逐轮形势、每场比分和地图、
   这一阶段的地图胜负、每队一句话速评、总结经验。全部出场选手数据（Rating 从高到低，KDA、ADR 等，不列 K、D、A 三项）
   和近三个月地图胜率更新到“赛事信息”。
   战队、地图、选手都配图标（`majors_view.js --logos` + `cs2_icons.py`；`player_photos.py`）。总结写思路，不死板复述。
4. 写 `data/stage_rounds.json` 里这一阶段的逐轮复盘，需要时补 `data/team_profiles.json`；运行 `site_data.py`、`build_site.py`，截图检查网站。更新 `lessons.md`、`cs2-majors/README.md`，
   每周一 HLTV 排名更新后刷新赛事信息（`info_data.py`，再更新 `site/data/info.json`）。

## 计分规则（容易出错）

- 3-0 槽位：队伍必须 3-0；晋级槽位：必须 3-1 或 3-2（3-0 不算）；0-3 槽位：必须 0-3。
- 硬币：银币 4 项、金币 8 项、钻石币 11 项挑战（全部）。

## 数据来源与网络

- 云环境允许列表需要：majors.im、assets.majors.im、bo3.gg、api.bo3.gg、files.bo3.gg（已在 Default 环境里加好）；
  raw.githubusercontent.com 默认可访问。bo3.gg 网页本身有 Cloudflare 人机验证，只用 api.bo3.gg 和 files.bo3.gg。
- HLTV 拒绝这个环境（403），不要绕过。HLTV 排名和 Top 20 用网页搜索读取 HLTV 的排名页面（世界和各地区）、
  egamersworld.com 的 HLTV 排名镜像来核对，写进 `cs2-majors/info/hltv_teams.json`、`hltv_top20.json`，
  注明日期和来源；然后 `python3 cs2-majors/tools/info_data.py cs2-majors/info cs2-majors/<当前 Major>`。
- majors.im 的赛事数据打包在网页脚本里（Valve 排名、比分、HLTV 比赛编号），`majors_im.py` 负责解析。
- 队标以 majors.im 页面实际显示的为准（深色、浅色两版都要）；不在 Major 的战队用 bo3.gg 队标。
- bo3.gg 的公开接口：`/api/v1/tournaments?filter[tournaments.slug][eq]=…`、
  `/api/v1/matches?filter[matches.tournament_id][eq]=…&with=teams,games`、`/api/v1/games/{id}/players_stats`、
  `/api/v1/teams?filter[teams.name][eq]=…`、`/api/v1/players/<slug>`。第三阶段和淘汰赛在 bo3.gg 上同属一个赛事，
  用 `major.json` 里的 `bo3_stage_id` 区分。
- 选手照片：bo3.gg 选手资料照。无法确认是不是这届 Major 的官方定妆照，页面上要写明；用户提供官方照片时替换。
- Liquipedia 会封锁这个出口 IP（429）。
- 选手 Rating 用 HLTV 经典 Rating 1.0 公式按 bo3.gg 逐图数据计算，说明里要写清楚不是官方 Rating 3.0。

## 目录

- `site/`：赛事库网站（见“总结页面 = 赛事库”）
- `cs2-majors/README.md`：各届 Major 总表和文件说明
- `cs2-majors/lessons.md`：判断思路（每阶段更新，例子注明来自哪届 Major）
- `cs2-majors/info/`：HLTV 世界排名、HLTV 年度 Top 20、`data.json` 和图标（赛事信息页用）
- `cs2-majors/2026-singapore/`：新加坡 Major（`major.json`、`data/`、`icons/`、`stage1-summary.md`）
- `cs2-majors/tools/`：`majors_view.js`、`majors_im.py`、`major_data.py`、`bo3_form.py`、`stage_data.py`、
  `player_photos.py`、`cs2_icons.py`、`info_data.py`、`match_players.py`（每场选手数据）、`recent_players.py`（近期选手和赛事）、
  `swiss_model.py`（瑞士轮模拟）、`pickem_opt.py`（竞猜组合）、`majors_click.js`（majors.im 分支截图）、
  `site_data.py`（生成网站数据）、`build_site.py`（复制图标、生成 data.js）
