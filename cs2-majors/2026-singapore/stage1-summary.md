# PGL Major Singapore 2026 · Stage1 总结

总结页面（赛事库 → 新加坡 Major → Stage1 总结）：https://vwqcy.github.io/cs2-major/#sg-overview（仓库里是 `site/index.html`）
数据在 `data/`（说明见 `../README.md`）。HLTV 世界排名是 11 月 23 日版本；选手数据只用这届 Major 的比赛；
地图战绩用近三个月的全部正式比赛（bo3.gg）。

## 最终战绩（#数字是 HLTV 世界排名）

| 战绩 | 战队 |
|---|---|
| 3-0 | #22 NIP、#61 FlyQuest |
| 3-1 | #13 PVISION、#17 Liquid、#21 Eternal Fire |
| 3-2 | #33 100 Thieves、#47 Lynn Vision、#51 Imperial |
| 2-3 | #24 M80、#25 HEROIC、#46 Wildcard |
| 1-3 | #18 9z、#20 FaZe、#58 Chinggis Warriors |
| 0-3 | #34 DENDELE、#42 GOSH |

PVISION 也称 PARIVISION，GOSH 也称 BC.Game（本届 Major 的正式名称以 majors.im 为准）。

## 我的竞猜 vs 最终结果（对 2/10，没到 5 个）

| 槽位 | 竞猜 | 最终 | 对错 |
|---|---|---|---|
| 3-0 | PVISION | 3-1 | ✗ |
| 3-0 | 100 Thieves | 3-2 | ✗ |
| 晋级 | NIP | 3-0（3-0 不算晋级槽位） | ✗ |
| 晋级 | FaZe | 1-3 | ✗ |
| 晋级 | HEROIC | 2-3 | ✗ |
| 晋级 | Liquid | 3-1 | ✓ |
| 晋级 | Eternal Fire | 3-1 | ✓ |
| 晋级 | M80 | 2-3 | ✗ |
| 0-3 | Chinggis Warriors | 1-3 | ✗ |
| 0-3 | Lynn Vision | 3-2 | ✗ |

每个竞猜错在哪写在 `data/stage1_pickem.json`。赛前三个月地图胜率前四的战队全部晋级，竞猜里只选了其中的
100 Thieves（放在 3-0），还把 Lynn Vision 放进了 0-3。

## 关键数字

- 爆冷（HLTV 排名靠后的战队获胜）16/33 场（48%），第一轮 8 场里 4 场；HLTV 排名高的战队只赢了 17 场。
- BO1：赛前三个月在这张图上战绩更好的战队赢了 15/20 张图（75%），只看 HLTV 排名是 12/20（60%）。
- BO3：赛前三个月地图胜率更高的战队赢了 9/13 场，HLTV 排名高的一方只赢 5/13。
- 赛前三个月地图胜率前四（FlyQuest 84%、100 Thieves 70%、Imperial 68%、Lynn Vision 66%）全部晋级。

## 选手 Rating（新加坡 Major 至今，至少 3 张图）

poiii（100 Thieves）1.19、saadzin（Imperial）1.19、stavn（NIP）1.17、jottAAA（Eternal Fire）1.15、FL1T（PVISION）1.15、
frozen（FaZe）1.15、xKacpersky（NIP）1.14、EliGE（Liquid）1.11、Starry（Lynn Vision）1.11、nettik（FlyQuest）1.11。
全部 120 名出场选手（截至第二阶段第 2 轮）在总结页面和 `data/players.json` 里。
Rating 用 HLTV 经典 Rating 1.0 公式按 bo3.gg 逐图数据计算，不是 HLTV 官方 Rating 3.0。
选手照片取自 bo3.gg 的选手资料照，无法确认是不是这届 Major 的官方定妆照。

每队一句话速评见 `data/stage1_notes.json`，总结经验见 `../lessons.md`。
