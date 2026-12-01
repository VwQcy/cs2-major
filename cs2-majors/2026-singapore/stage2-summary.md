# PGL Major Singapore 2026 · Stage2 总结

总结页面（赛事库 → 新加坡 Major → Stage2 总结）：https://vwqcy.github.io/cs2-major/#s2-overview（仓库里是 `site/index.html`）
数据在 `data/`（说明见 `../README.md`）。HLTV 世界排名是 11 月 23 日版本；选手数据只用这届 Major 的比赛；
赛前战绩用 Major 开赛前三个月的全部正式比赛（bo3.gg）。Rating 按 HLTV 经典 Rating 1.0 公式用 bo3.gg 逐图数据算，不是官方 Rating 3.0。

## 最终战绩（#数字是 HLTV 世界排名）

| 战绩 | 战队 |
|---|---|
| 3-0 | #11 FUT、#12 G2 |
| 3-1 | #14 The One、#19 Astralis、#22 NIP |
| 3-2 | #8 NAVI、#9 Nemiga、#33 100 Thieves |
| 2-3 | #10 The MongolZ、#16 MIBR、#61 FlyQuest |
| 1-3 | #13 PVISION、#17 Liquid、#21 Eternal Fire |
| 0-3 | #47 Lynn Vision、#51 Imperial |

The One 也称 1win，PVISION 也称 PARIVISION（本届正式名称以 majors.im 为准）。

## 我的竞猜 vs 最终结果（对 4/10，差 1 个）

| 槽位 | 竞猜 | 最终 | 对错 |
|---|---|---|---|
| 3-0 | The MongolZ | 2-3 | ✗ |
| 3-0 | NAVI | 3-2 | ✗ |
| 晋级 | FUT | 3-0（3-0 不算晋级槽位） | ✗ |
| 晋级 | G2 | 3-0（3-0 不算晋级槽位） | ✗ |
| 晋级 | The One | 3-1 | ✓ |
| 晋级 | NIP | 3-1 | ✓ |
| 晋级 | Nemiga | 3-2 | ✓ |
| 晋级 | PVISION | 1-3 | ✗ |
| 0-3 | Astralis | 3-1 | ✗ |
| 0-3 | Lynn Vision | 0-3 | ✓ |

FUT、G2 都打成 3-0，却放在晋级槽位；如果和 3-0 槽位的 The MongolZ、NAVI 互换，这一阶段能对 6 个。
每个竞猜错在哪写在 `data/stage2_pickem.json`。

## 关键数字

- 爆冷 11/33 场（33%），第一阶段是 16/33。第四轮 2-1 组三场全部爆冷（The One、Astralis、NIP）。
- 直邀战队对第一阶段晋级队 14-4；8 支直邀里 6 支晋级，第一阶段上来的只有 NIP、100 Thieves。
- BO1：HLTV 排名高的一方赢了 14/20 张图（70%），赛前这张图战绩更好的一方只赢 9/20（第一阶段是 75%）。
- BO3：HLTV 排名高的一方赢了 8/13 场，赛前地图胜率更高的一方只赢 5/13。
- 赛前三个月胜率最高的 FlyQuest（84%）、Imperial（68%）、Lynn Vision（66%）全部出局：
  FlyQuest、Imperial 那三个月一张 S/A 级赛事的地图都没打过，Lynn Vision 只有 6 张。
- 53 张图里 6 张加时，两张双加时（Liquid 19-17 Eternal Fire、NAVI 19-17 The MongolZ）。

## 逐轮复盘

1. **第一轮（BO1）**：8 场全是直邀对晋级队，直邀方赢 6 场；只有 NIP（Mirage 13-7 Nemiga）、100 Thieves（Cache 13-11 MIBR）赢了。
2. **第二轮（BO1）**：1-0 组 G2 13-10 NIP（r1nkle 24-10）、FUT 13-8 100 Thieves，The One 爆冷 The MongolZ，Astralis 在 NAVI 的强图 Ancient 13-11 爆冷；
   0-1 组三张加时。
3. **第三轮**：FUT、G2 都 2-0 晋级（3-0）；1-1 组 NAVI 13-2 Liquid（b1t 20-5）；0-2 组 Lynn Vision、Imperial 出局。
4. **第四轮（BO3）**：2-1 组三场全部爆冷（The One 2-1 Nemiga、Astralis 2-1 The MongolZ、NIP 2-1 NAVI）；1-2 组 Liquid、Eternal Fire、PVISION 出局。
5. **第五轮（BO3）**：Nemiga 2-0 MIBR（Ancient 16-14），100 Thieves 2-1 FlyQuest（决胜图 Ancient 13-1），NAVI 先丢 Cache、Nuke 双加时 19-17 扳平、Inferno 13-9 淘汰 The MongolZ。

每一轮的细节和本场最佳在 `data/stage_rounds.json`、`data/stage2_match_players.json`，网站上“逐轮复盘”一节。

## 选手 Rating（第二阶段）

saadzin（Imperial）1.33、r1nkle（G2）1.29、dem0n（FUT）1.27、dev1ce（100 Thieves）1.25、stavn（NIP）1.24、Nertz（G2）1.22、Techno4K（The MongolZ）1.19、nqz（MIBR）1.16、HeavyGod（G2）1.16、poiii（100 Thieves）1.15。
全部选手在网站“赛事信息 → 选手数据”和 `data/players.json`（`by_stage` 是分阶段数据）。

每队一句话速评见 `data/stage2_notes.json`，战队背景（阵容和角色、打法、赛前近况）见 `data/team_profiles.json`，
总结经验见 `../lessons.md`。
