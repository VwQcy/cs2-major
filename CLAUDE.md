# CS2 Major 竞猜（Pick'Em）预测项目

用户的目标：每届 CS2 Major 拿到竞猜钻石币（全部 11 项挑战；每个瑞士轮阶段 10 个竞猜至少对 5 个）。
我是分析师本人：预测和总结都用自己的数据和判断，不引用、不汇总任何主播或专家的作业。

## 每次做预测

1. **必须用 majors.im 一轮一轮查看各种可能性**：majors.im 是瑞士轮模拟器。每次预测都按轮推演：
   把这一轮每场的胜负组合都设一遍，看下一轮会出现哪些对阵、每支战队的晋级/淘汰路径、可能被逼去打哪张图。
   `cs2-majors/tools/majors_view.js` 用无头浏览器打开 majors.im 并截图（在未开打的对阵上点选胜者，后面几轮会自动重算）；
   `cs2-majors/tools/majors_im.py` 只负责读出赛事数据（种子顺位、Valve 排名、已出比分）作为推演起点。
   答复里写明推演了哪几轮、哪些关键分支。
2. **用 bo3.gg 补数据**：`cs2-majors/tools/bo3_stage.py` 拉比赛、逐图比分、选手数据和各队近三个月的地图战绩。
3. 按 `cs2-majors/lessons.md` 的思路判断：近况比排名重要、BO1 看地图、BO3 看整体、3-0 看路径、
   名气和新阵容打折、亚洲 Major 的亚洲战队、0-3 找“战绩有水分”的战队。
4. 输出完整 10 个选择（2 个 3-0、6 个 3-1/3-2、2 个 0-3），每个附一句理由和风险，并说明整体把握。

## 用语

这是 CS2（射击游戏）的 Major。只用 CS2 用语：战队、地图、回合、BO1/BO3、爆冷（种子顺位靠后的战队获胜）、
晋级、淘汰、上半场/下半场、加时。不要用球类用语（例如“赢球”“出线”“主场”）。

## 每个阶段结束后

做“StageN 总结”：结果、各队地图胜率、选手数据、每队一句话速评、总结经验。
要简单易懂、图表少；战队和地图都配 CS2 图标（`cs2_icons.py`：队标来自 majors.im，地图缩略图来自公开图库）；
总结写的是下次怎么想（思路），不是死板复述。数据放 `cs2-majors/<赛事>/data/`，图标放 `cs2-majors/<赛事>/icons/`。

## 计分规则（容易出错）

- 3-0 槽位：队伍必须 3-0；晋级槽位：必须 3-1 或 3-2（3-0 不算）；0-3 槽位：必须 0-3。
- 硬币：银币 4 项、金币 8 项、钻石币 11 项挑战（全部）。

## 数据来源与网络

- 云环境允许列表需要：majors.im、assets.majors.im、bo3.gg、api.bo3.gg（已在 Default 环境里加好）；raw.githubusercontent.com 默认可访问。
- majors.im 的赛事数据打包在网页脚本里（种子、VRS 排名、比分、HLTV 比赛编号），`majors_im.py` 负责解析。
- 队标：多数在 assets.majors.im/events/cs2/major/<赛事>/<代码>.png，少数在 majors.im/team-logos/<代码>-light.png
  （如 gosh2026、nip、liqu）。以 majors.im 页面实际显示的为准，用 `majors_view.js` 打开核对。
- bo3.gg 的公开接口：`/api/v1/tournaments?filter[tournaments.slug][eq]=…`、
  `/api/v1/matches?filter[matches.tournament_id][eq]=…&with=teams,games`、`/api/v1/games/{id}/players_stats`。
- Liquipedia 会封锁这个出口 IP（429），HLTV 有反爬保护（403）：不要绕过，用 majors.im + bo3.gg。
- 选手 Rating 用 HLTV 经典 Rating 1.0 公式按 bo3.gg 逐图数据计算，说明里要写清楚不是官方 Rating 3.0。

## 目录

- `cs2-majors/lessons.md`：总结出来的判断思路（每阶段更新）
- `cs2-majors/singapore-2026/`：新加坡 Major 的数据（`data/stage1_data.json`）与 Stage1 总结（`stage1-summary.md`）
- `cs2-majors/tools/`：majors.im 推演页面、majors.im 赛事数据、bo3.gg 数据、CS2 图标四个脚本
