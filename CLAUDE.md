# CS2 Major 竞猜（Pick'Em）预测项目

用户的目标：每届 CS2 Major 拿到竞猜钻石币（全部 11 项挑战；每个瑞士轮阶段 10 个竞猜至少对 5 个）。
我是分析师本人：预测和总结都用自己的数据和判断，不引用、不汇总任何主播或专家的作业。

## 每届 Major 分开存放，数据不混用

- 每届 Major 一个文件夹：`cs2-majors/<年份>-<城市>/`（例如 `2026-singapore`），里面有
  `major.json`（各阶段的 bo3.gg 编号、战队名对照、总结页面链接）、`data/`、`icons/`、`stageN-summary.md`，
  以及自己的一份交互式总结页面。总表见 `cs2-majors/README.md`。
- 一届 Major 的数据和总结只用这届 Major 自己的比赛。选手 Rating、KDA、ADR、地图胜率都不掺其他赛事，
  也不掺上一届 Major。下一届 Major 开始时新建文件夹和新的总结页面，不要往旧的里面加。
- 赛前近况（其他赛事的战绩）只作为预测时的参考，用 `bo3_form.py` 放在临时目录，不写进 Major 的文件夹和总结。

## 每次做预测

1. **必须用 majors.im 一轮一轮查看各种可能性**：majors.im 是瑞士轮模拟器。每次预测都按轮推演：
   把这一轮每场的胜负组合都设一遍，看下一轮会出现哪些对阵、每支战队的晋级/淘汰路径、可能被逼去打哪张图。
   `cs2-majors/tools/majors_view.js` 用无头浏览器打开 majors.im 并截图（在未开打的对阵上点选胜者，后面几轮会自动重算）；
   `cs2-majors/tools/majors_im.py` 只负责读出赛事数据（世界排名、已出比分）作为推演起点。
   答复里写明推演了哪几轮、哪些关键分支。
2. **用 bo3.gg 补数据**：`major_data.py` 拉这届 Major 已打完的比赛和选手数据（前面阶段的表现）；
   `bo3_form.py` 看各队开赛前的近况（只作参考，不入库）。
3. 按 `cs2-majors/lessons.md` 的思路判断：世界排名只说明过去、BO1 看地图、BO3 看整体、3-0 看路径、
   名气和新阵容打折、亚洲 Major 的亚太战队、0-3 找“战绩有水分”的战队。
4. 输出完整 10 个选择（2 个 3-0、6 个 3-1/3-2、2 个 0-3），每个附一句理由和风险，并说明整体把握。

## 用语

这是 CS2（射击游戏）的 Major。只用 CS2 用语：战队、地图、回合、BO1/BO3、晋级、淘汰、上半场/下半场、加时。
不要用球类用语（例如“赢球”“输球”“出线”“主场”）。
- 不用“种子”“种子顺位”和 #数字：说战队名；需要比强弱时说“世界排名”（Valve VRS，majors.im 上的排名）。
- 爆冷 = 世界排名靠后的战队获胜。
- 战队名用这届 Major 的正式名称（以 majors.im 为准），例如 PVISION（也称 PARIVISION）、GOSH（也称 BC.Game）、
  The One（也称 1win），对照写在 `major.json` 里。

## 每个阶段结束后

1. `python3 cs2-majors/tools/major_data.py cs2-majors/<Major>` 更新这届 Major 的比赛、选手、地图战绩。
2. 写 `data/stageN_notes.json`（每队一句话速评，只用这届 Major 的数据），再运行
   `python3 cs2-majors/tools/stage_data.py cs2-majors/<Major> N` 生成 `data/stageN_data.json`。
3. 做“StageN 总结”：结果、各队地图胜率、全部出场选手数据（Rating 从高到低，KDA、ADR 等全部列出）、
   每队一句话速评、总结经验。要简单易懂、图表少；战队、地图、选手都配图标
   （`majors_view.js --logos` + `cs2_icons.py` 取 majors.im 实际显示的队标，深色和浅色主题各一版；
   `player_photos.py` 做选手头像）。总结写的是下次怎么想（思路），不是死板复述。
4. 同一届 Major 的各阶段总结放在这届 Major 自己的总结页面里；更新 `lessons.md` 和 `cs2-majors/README.md`。

## 计分规则（容易出错）

- 3-0 槽位：队伍必须 3-0；晋级槽位：必须 3-1 或 3-2（3-0 不算）；0-3 槽位：必须 0-3。
- 硬币：银币 4 项、金币 8 项、钻石币 11 项挑战（全部）。

## 数据来源与网络

- 云环境允许列表需要：majors.im、assets.majors.im、bo3.gg、api.bo3.gg、files.bo3.gg（已在 Default 环境里加好）；
  raw.githubusercontent.com 默认可访问。
- majors.im 的赛事数据打包在网页脚本里（世界排名、比分、HLTV 比赛编号），`majors_im.py` 负责解析。
- 队标：以 majors.im 页面实际显示的为准。`majors_view.js <路径> --logos logos.json` 读出每支战队的队标地址，
  `cs2_icons.py logos.json <icons 目录>` 下载；majors.im/team-logos/ 下的队标有深色、浅色两版，都要。
- bo3.gg 的公开接口：`/api/v1/tournaments?filter[tournaments.slug][eq]=…`、
  `/api/v1/matches?filter[matches.tournament_id][eq]=…&with=teams,games`、`/api/v1/games/{id}/players_stats`。
  第三阶段和淘汰赛在 bo3.gg 上可能同属一个赛事，用 `major.json` 里的 `bo3_stage_id` 区分。
- 选手照片：bo3.gg 选手资料照（files.bo3.gg）。无法确认是不是这届 Major 的官方定妆照，总结里要写明；
  用户提供官方照片时替换。
- Liquipedia 会封锁这个出口 IP（429），HLTV 有反爬保护（403）：不要绕过，用 majors.im + bo3.gg。
- 选手 Rating 用 HLTV 经典 Rating 1.0 公式按 bo3.gg 逐图数据计算，说明里要写清楚不是官方 Rating 3.0。

## 目录

- `cs2-majors/README.md`：各届 Major 总表（文件夹、总结页面、进度）
- `cs2-majors/lessons.md`：总结出来的判断思路（每阶段更新，例子注明来自哪届 Major）
- `cs2-majors/2026-singapore/`：新加坡 Major（`major.json`、`data/`、`icons/`、`stage1-summary.md`）
- `cs2-majors/tools/`：
  `majors_view.js`（majors.im 推演截图、读队标）、`majors_im.py`（majors.im 赛事数据）、
  `major_data.py`（一届 Major 的比赛、选手、地图战绩）、`stage_data.py`（一个阶段的总结数据）、
  `player_photos.py`（选手头像）、`cs2_icons.py`（队标和地图图标）、`bo3_form.py`（赛前近况，只作预测参考）
