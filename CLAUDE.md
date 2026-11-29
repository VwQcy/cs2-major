# CS2 Major 竞猜（Pick'Em）预测项目

用户的目标：每届 CS2 Major 拿到竞猜钻石币（全部 11 项挑战；每个瑞士轮阶段 10 个竞猜至少对 5 个）。
我是分析师本人：预测和总结都用自己的数据和判断，不引用、不汇总任何主播或专家的作业。

## 每次做预测

1. **必须用 majors.im**：先用 `cs2-majors/tools/majors_im.py` 读出赛事的种子、VRS 排名和已出比分，
   推演前两轮最可能的对手（瑞士轮第二轮按种子配对，高种子碰低种子），在答复里写明用了哪些模拟结果。
2. **用 bo3.gg 补数据**：`cs2-majors/tools/bo3_stage.py` 拉比赛、逐图比分、选手数据和各队近三个月的地图战绩。
3. 按 `cs2-majors/lessons.md` 的思路判断：近况比排名重要、Bo1 看地图、Bo3 看整体、3-0 看路径、
   名气和新阵容打折、亚洲 Major 的亚洲队、0-3 找“战绩有水分”的队。
4. 输出完整 10 个选择（2 个 3-0、6 个 3-1/3-2、2 个 0-3），每个附一句理由和风险，并说明整体把握。

## 每个阶段结束后

做“StageN 总结”：结果、各队地图胜率、选手数据、每队一句话速评、总结经验。
要简单易懂、图表少；总结写的是下次怎么想（思路），不是死板复述。数据放 `cs2-majors/<赛事>/data/`。

## 计分规则（容易出错）

- 3-0 槽位：队伍必须 3-0；晋级槽位：必须 3-1 或 3-2（3-0 不算）；0-3 槽位：必须 0-3。
- 硬币：银币 4 项、金币 8 项、钻石币 11 项挑战（全部）。

## 数据来源与网络

- 云环境允许列表需要：majors.im、bo3.gg、api.bo3.gg（已在 Default 环境里加好）。
- majors.im 的赛事数据打包在网页脚本里（种子、VRS 排名、比分、HLTV 比赛编号），`majors_im.py` 负责解析。
- bo3.gg 的公开接口：`/api/v1/tournaments?filter[tournaments.slug][eq]=…`、
  `/api/v1/matches?filter[matches.tournament_id][eq]=…&with=teams,games`、`/api/v1/games/{id}/players_stats`。
- Liquipedia 会封锁这个出口 IP（429），HLTV 有反爬保护（403）：不要绕过，用 majors.im + bo3.gg。
- 选手 Rating 用 HLTV 经典 Rating 1.0 公式按 bo3.gg 逐图数据计算，说明里要写清楚不是官方 Rating 3.0。

## 目录

- `cs2-majors/lessons.md`：总结出来的判断思路（每阶段更新）
- `cs2-majors/singapore-2026/`：新加坡 Major 的数据（`data/stage1_data.json`）与 Stage1 总结（`stage1-summary.md`）
- `cs2-majors/tools/`：majors.im 与 bo3.gg 取数脚本
