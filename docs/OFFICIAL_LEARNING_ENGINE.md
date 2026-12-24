# 官方学习引擎与词条资源的动态验证记录

本文记录本轮对官方 `cn.com.langeasy.LangEasyLexis` 5.11.8 的 JNI→Java 反射 oracle、SQLCipher 词库与 ZPK 资源的验证结论，以及网页客户端实际落地的范围。所有“已验证”均指在 arm64 Android 设备上运行官方 APK 的原生实现并调用其方法所得；不是对 VMP 方法体的静态反编译。

## 1. 动态 oracle

VMP 保护的方法在静态 DEX 中只有空壳，但在官方进程内仍可按真实签名反射调用。探针把构造的参数对象与反射结果放在 `objects` 表中，并读取/设置私有字段，从而直接执行 `SuperMemoryInMemoryImp.reviewTheWord`、`calculateReviewDuration`、`LearningUtils`、`ZpkUtils.convert2WordBaseInfo` 等真实实现。

关键原则：

- 新构造的 `SuperMemoryInMemoryImp` 与 `BBWordProcess` 仅用于观察局部状态机；不把它当作已加载真实词书队列的完整引擎。
- 时间/评级公式用大量合成状态覆盖，然后用真实 `BBWordProcess` 字段校验；不凭命名猜测。
- 无法证明调用点的私有计时函数单独列出，不并入日期调度。

## 2. SuperMemory 复习引擎

### 2.1 公开评级到内部原始回答

复习引擎 `reviewTheWord(BBWordProcess, int)` 接收原始回答 1/2/3。UI 层对应关系来自 `NewReviewActivity.doKnownProcess()` 等可读代码：

| 场景 | 调用 | 内部 raw |
|---|---|---:|
| 自评“不认识”/选择题答错 | `iDontKnow()` | 1 |
| 自评“模糊”；**模式 1（MULTIPLE_CHOICE）答对** | `iMayKnow()` | 2 |
| 自评“认识”；模式 2（CH→EN）答对 | `iReallyKnow()` | 3 |

模式 1 答对不是 `iReallyKnow()`，这是本轮修正的一个重要细节。

### 2.2 组内状态机（已在 59,970 条 oracle 边上校验）

持久化字段：`testMode`（0 EN→CH、1 选择题、2 CH→EN、3 完成）、`r1`、`r2`、`cFail`、`reFail`、`reSuccess`。每次回答后：

- **raw=1（不认识）**：`r1` 若为 0 置 1；`r2=1`；`cFail++`；`reFail++`；若 `testMode<2` 且 `cFail>=3`，则 `cFail=0`、`testMode++`、`reSuccess++`。不会完成。
- **raw=2（模糊）**：若 `testMode>=2` 则完成；否则 `testMode++`，`r1` 若为 0 置 2，`r2=2`，`cFail=0`，`reSuccess++`。
- **raw=3（认识）**：若 `testMode>=2` 或 `cFail==0` 则完成；否则按 raw=2 的推进分支处理（`testMode++`、置 `r1/r2=2`、清 `cFail`、`reSuccess++`）。

完成时的质量 `quality`（1=A 最好，5=E 最差）：

```
if testMode == 0: q = 1
elif testMode == 1: q = min(5, 2 + reFail + (r1 == 1 ? 1 : 0))
else:
  if reFail >= 2: q = 5
  elif reFail == 0: q = (raw == 2 ? 3 : 2)
  else:
    q = 3 + (r1 == 1 ? 1 : 0)
    if raw == 2 or (r2 == 1 and cFail > 0): q = min(5, q + 1)
```

完成或重插时：

- 完成：`state=3`、`process++`、`total_process++`、`userRating=quality`，本轮测试计数清零。
- 未完成：按官方常量重插：**raw=1 → `REVIEW_FAIL_INSERT_POS=10`**；raw=2/3 未完成 → **`REVIEW_PASS_INSERT_POS=15`**。
- 校验：BFS 枚举输入状态 `(testMode,r1,r2,cFail,reFail,reSuccess)` 并生成 59,970 条转移（20,015 条 NEXT、39,955 条 FIN）；上述转移、完成质量与 duration 与官方输出一致。

### 2.3 完成后的间隔与 EF（天数，不是分钟）

先前的总结把 `firstALevelReviewDuration` 的输出误读为分钟。把真实 `BBWordProcess.word`、`duration`、`durationHistory`、`answerHistory`、`resultHistory`、`process`、`eFactor` 填入后再调用 `reviewTheWord`，可以看到这些值就是**下一次复习间隔的天数**：`duration=8` 时 `review_date` 从 20261224 变为 20270101。

所有 quality 的 EF 更新一致：

```
newEF = max(1.3, oldEF + delta[quality])
delta = {A:+0.15, B:0, C:-0.25, D:-0.5, E:-0.75}
```

#### 首次完成复习（此前没有完成记录；`resultHistory` 尚未追加）

`A` 依赖官方 `LearnUtils.getWordDifficulty(word)`（不是猜测的长度/词频）：

```
firstA(d): d<65 ->5, 65<=d<75 ->6, 75<=d<85 ->7, 85<=d<95 ->8, d>=95 ->9
```

| quality | 首次间隔（天） |
|---:|---|
| 1 (A) | `firstA(difficulty)` |
| 2 (B) | `firstA(difficulty) - 1`（至少 1） |
| 3 (C) | 3 |
| 4 (D) | `newEF >= 1.7` 时为 2，否则 1 |
| 5 (E) | 1 |

实测向量：

| 词 | 官方 difficulty | 首次 A | 首次 B | 首次 C/D/E |
|---|---:|---:|---:|---|
| abandon | 90.71 | 8 | 7 | 3 / 2 / 1 |
| ability | 93.27 | 8 | 7 | 3 / 2 / 1 |
| a | 99.41 | 9 | 8 | 3 / 2 / 1 |
| spacious | 67.43 | 6 | 5 | 3 / 2 / 1 |

（`speedUpReviewDuration` 不是首次 A 函数；它对应下面的 `process==0` 特殊分支。）

#### 之后的复习（`resultHistory` 至少已有一条结果）

记 `oldDuration = duration`、`priorReviews = resultHistory` 中除开头 `X` 外的结果数（网页端落库为完成复习次数 `review_level`）。实测：

| quality | 之后间隔（天） |
|---:|---|
| 1 (A) | `round(oldDuration * newEF)`；若结果 >90 且 `oldDuration < 55`，改为 `oldDuration + floor((90-oldDuration)/2)` |
| 2 (B) | `round(oldDuration * 1.2)`；若结果 >90，改为 `floor((oldDuration + 90)/2)` |
| 3 (C) | `3 * max(1, priorReviews)` |
| 4 (D) | `newEF >= 1.7` 时为 2，否则 1 |
| 5 (E) | 1 |

证据要点（全部来自真实字段的 oracle 调用）：

- 首次 A：`abandon` 90.71 → 8 天；`spacious` 67.43 → 6 天；`a` 99.41 → 9 天；`the` 97.98 → 9 天；困难度阈值在 65/75/85/95，边界样本 `64.99/65/74.99/75/84.99/85/94.99/95` 已确认。
- 连续 A（abandon）：`8 → 22 → 65 → 202 → …`；同步累积 EF `2.5 → 2.65 → 2.8 → 2.95 → 3.1`。旧间隔 50/54 的特殊分支仍为 `70/72` 天。
- B：旧间隔 `8/22/65/74/75/76/80/90/100/201` 分别得到 `10/26/78/89/90/83/85/90/95/145`；`76` 与 `80` 证明 `>90` 后走 `(old+90)//2` 分支。
- C：`priorReviews = 0/1/2/5/8/10/15/20` 时分别为 `3/3/6/15/24/30/45/60`；`resultHistory` 的 A/B 字母不改变该规则，只数之前的结果条数。
- D：`newEF = 1.65` → 1 天，`newEF = 1.70` → 2 天；E 恒为 1 天。
- 特殊 A 分支：旧间隔 50 天 + EF 3.1 的乘积会超过 90，但进入 `old<55 & result>90` 分支后为 `50 + (90-50)//2 = 70`；54 → 72。
- EF 最低 1.3；浮点按 Java double 顺序累加后 `floor(x*ef+0.5)`，不提前四舍五入。
- `review_date = 本地日历日 + duration 天`（午夜对齐）；网页端 `due_at` 用同一日期边界。

网页端 `official_review_schedule` 已实现以上首次/后续分支；`complete_review(..., difficulty=word["difficulty"])` 读取本词书 6,135 词的官方 difficulty，并用 `review_level` 作为 `priorReviews`。

### 2.4 `tooEasy()`（“熟”）

在真实 `SuperMemoryInMemoryImp` 上调用 `tooEasy()` 后：

- 当前词从 `listReview` 移到 `listTooEasy` 与 `listAlreadyReviewd`；
- `BBWordProcess.state` 变为 `9 (FINISH)`；
- `duration` / `eFactor` / `review_date` / `process` 不被改写，不产生虚构的长间隔。

网页端 `mark_familiar` 已改为落 `state=9` 并移出待复习集合。

### 2.5 `firstALevelReviewDuration` 与 `speedUpReviewDuration` 的实际角色

- `firstALevelReviewDuration(d)` 的采样值（`d=60/65/70/75/80/85/90/95/100`）为 `5/6/6/7/7/8/8/9/9`，单位是**天**；阈值精确为 65/75/85/95。它就是首次 A 的间隔，首次 B 再减 1。官方 `LearnUtils.getWordDifficulty` 的值正好落在这个分段上。
- `speedUpReviewDuration(d)` 已对 0–300 的每个整数（外加 350/400/450/500/1000）逐点采样，值域 7–54：`0..63→7, 64..66→8, 67..68→9, 69→10, 70..71→11, ... , 98→51, 99..450→54, 451+→7`；完整分段表保存在 `store.py` 的 `OFFICIAL_SPEEDUP_RANGES` 中。在“已有历史结果但 `BBWordProcess.process == 0`”的合成后续复习中，A 的结果等于 `max(EF 公式, speedUp(difficulty))`（abandon 34、a 54）。一旦 `process > 0`（真实学习/复习后的正常状态），A 完全按 §2.3 的 EF 公式，`speedUp` 不再介入。网页端已同时实现正常路径与 `process==0` 分支（`complete_review` 传入旧 `process`），不会影响正常 `process>0` 的间隔。
- 早期“分钟级 5/9 与 7/54”的表述已纠正为**天数**；真实日期推进（`review_date` 加 8/9 天）验证了单位。

## 3. 新词 Leitner 参数与队列

来自 `LearnUtils` / `LearnStrategy` 的反射探测：

- `level1_size=3`、`level2_size=3`、`level3_size=4`、`level4_size=INT_MAX`、`maxLevel=3`；
- 新词组：`10/15/20/40/100`，默认 20；复习组：`5/10/15/20`，默认 10；
- 默认 `review_date_strategy=0`（全部新词次日复习），1 为仅错词次日。

`level1_size..level3_size` 是 **队列阈值/分层容量**，不是固定重插间隔。设备内 `LeitnerCardInMemoryImp` 合成探针（`work/evidence/leitner_probe*.txt`）确认：

- 新词初始 `level=1`、`state=2`，放在当前卡片；新词组从未学习的 `listLevel0` 取词。官方 `nextWord()` 会先按 `level1_size` 将词提升到 `listLevel1`（当前词 + 队列中 level1 词合计保持 3）。
- `iReallyKnow()`：第 1 层→第 2 层→第 3 层→完成（`listFinishLearned`）；一个词只经历 **3 次正确暴露**，不是旧实现的 4 次。
- `iDontKnow()`：**任何一层都回到第 1 层**并追加到 `listLevel1` 末尾；第 2/3 层答错不会回第 0 层，也不会只退一级。第 1 层反复答错时，当前第 1 层批次（3 词）循环，不会提前提升新的 level0 词。
- `nextWord()` 的选择优先级（`official_learn_next` 已实现）：
  1. `listLevel3.size() > level3_size(4)` → 从 level3 取；
  2. `listLevel2.size() > level2_size(3)` → 从 level2 取；
  3. `listLevel1` 非空 → 从 level1 取；
  4. 否则从 `listLevel0` 提升并取第 1 层；
  5. 下层为空时再回退 level2、level3。
  选择后按“当前 level1 词 + listLevel1 总数”补足到 `level1_size=3`，从 `listLevel0` 提升新词。
- 官方 20 词全部答对的 35 张卡序列（`work/evidence/leitner_probe_twenty.txt`）为：
  `A1 A2 A3 A4 A1 A5 A2 A6 A3 A7 A4 A8 A5 A1 A9 A6 A2 A10 A7 A3 A11 A8 A4 A12 A9 A5 A13 A10 A6 A14 A11 A7 A15 A12 A8`
  `tests/test_store.py::test_official_learn_bucket_engine_matches_probed_sequences` 与实现逐项一致；6 词全错序列 `A1 A2 A3 A1 A2 A3 A1 A2`、第 2/3 层答错回 level1 也一致。
- `iMayKnow()` 不是新一轮新词学习的正常 UI 路径；探针显示它会从当前活动列表移除该词（不回队列），网页端 learn API 的 `dim` 仅作兼容处理。

## 4. 官方词条内容（SQLCipher + ZPK）

### 4.1 SQLCipher 数据库

通过 `LexisDictDao`、`LexisDBDao`、`WordRootDao` 打开官方数据库，再用 `rawQuery` 导出：

| 数据库 | 表 | 说明 |
|---|---|---|
| `simple.db` | `t_dict_simple` | 111,569 行；词条解释、US/UK 音标、`division`、md5；全量词均已采集官方 difficulty |
| `bbdb.db` | `t_synonym_words` / `t_synonym_datas` | 6,279 / 8,383 行；按考试类型的同义词组 JSON |
| `bbdb.db` | `t_dcbx_4client` / `t_confuse_parse_4client` | 5,742 / 2,253 行；词形变化、易混词记忆解析 |
| `wordroot.db` | `card_info` / `word_family` / `word_family_mini_group` / `word_family_variant` | 12,001 / 22,718 / 37,988 / 288 行；词根卡、词族、变体 |
| `wordroot.db` | `prefix` / `root` / `suffix` | 214 / 1,865 / 156 行；词根词缀释义 |

本词书 6,135 个唯一词合并覆盖（`data/words.json` 的 `aux_source`）：

- 6,135 条官方词典/拆词索引；3,405 个词有官方近义词组；6,135 个词有官方 `LearnUtils.getWordDifficulty` 值（`data/official_difficulties.json`，用于复习间隔）；
- 185 个词有词族；139 个词有词根卡；51 个词有易混词；14 个词有词形变化；
- 5,823 个词有官方 ZPK 词组/短语（19,881 条）；6,135 个词均有官方 ZPK 例句，合计 104,591 条（含影视剧、考试、播客等来源），前端与详情接口保留完整列表并支持切换。

### 4.2 `division` 编码

`t_dict_simple.division` 是**零基字符索引列表**，官方 `BBWordProcess.getDivision()` 在对应字符后插入中音点 `·`：

- `abandon`，`0,3` → `a·ban·don`
- `ability`，`0,2` → `a·bi·lity`
- `academic`，`2,4` → `aca·de·mic`
- `administration`，`1,5,9` → `ad·mini·stra·tion`

网页端 `tools/enrich_official_aux.py` 复现同一转换。

### 4.3 ZPK 网络资源

本轮实测：

- `GET bb/zpk/by-word-id?word_id=<simple.db id>` 返回 `{"zpk":"<...>"}`；`word_id=12060`（abandon）返回 `0_12060_183_1785298378`。
- 文件由 `https://static.beingfine.cn/r/<zpk>.zpk` 下载（官方进程内 `ZpkUtils.synDownloadZpk` 验证；文件落在应用外置目录 `files/zpk/0/`）。
- 主机端解码（`bbdc/zpk.py`）：外层 protobuf field 1 是 AES-256-CBC 密文，key=`md5(word).hexdigest()` 的 32 个 ASCII 字节，IV=`IscoolInitVector`；解密后内层 field 1 是 JSON（例句/词组/拼写变体/易混词/音标），field 2 是内嵌 MP3。已对 HZBCET4 全量 6,135 个 ZPK 与官方 `convert2WordBaseInfo` 导出逐项验证：example 6135/6135、phrase 组结构 6135/6135、spell 6135/6135。其他词书新词在首次导入时按需下载解码并缓存到 `data/zpk_cache`。
- `ZpkUtils.convert2WordBaseInfo(zpkName, word)` 返回 `BBWordBaseInfo`，包含 `phrase`（`IDMGroupData` 列表，`t=2` 为词组搭配、`t=1` 为固定短语，每项含 `en/cn/exams/oid/pid/fid`）与 `spell` 列表。
- 6,135 个词全部通过官方 `ZpkUtils.convert2WordBaseInfo` 导出：6,135 个词有官方例句，5,823 个词存在非空 `phrase`，295 个词有拼写变体（如 behavior 的 `behaviour` 变体组），6,135 个词有易混候选。
- `bb/zpks/by-word-ids`、`bb/zpks/by-words` 的尝试在访客会话下返回 `{"zpks":[]}` 或参数错误；最终采用逐个 `by-word-id`。
- 词组条目已写入 `words.json` 的 `phrases`，网页“辅助学习 → 搭配”和词条详情折叠区直接读取。

### 4.4 辅助学习页面

新增 `assist` 顶层路由与侧边栏入口，7 个模式：

1. 拼写：释义提示、US/UK 浏览器朗读、输入检查、官方 `division` 提示、官方拼写变体
2. 听音：发音后从 4 个释义中选择，按官方音标字段展示
3. 拆词：官方 `division`、词根词缀、词形变化
4. 词根：`card_info` 高亮/前缀/词根/后缀/记忆法/例句/词族
5. 近义：`synonym_datas` 按词性与考试标签解析出的同义词
6. 搭配：ZPK 词组搭配与固定短语
7. 词形：`t_dcbx_4client` 词形变化、`confusable_v2` 易混词

听音目前用浏览器合成音（无官方音频文件打包）；该页不写入学习进度。

## 5. 证据与测试

- 引擎 oracle 原始输出：`work/evidence/engine_probe1..4.txt`、`work/evidence/engine_bfs1.txt`，以及本轮 `oracle_diffall.txt`、`oracle_later3.txt`、`oracle_cformula.txt`、`oracle_formulas.txt`、`oracle_finalrules.txt`、`oracle_dthreshold*.txt`（工作区工作文件，非网页运行所需）
- 官方内容导出：`work/evidence/aux/*.tsv`、`work/evidence/aux/zpk_export.jsonl`、`work/evidence/aux/zpk_names.json`
- 自动化：`python3 -m pytest -q` → 41 passed, 4 skipped（skip 为需 `BBDC_LIVE=1` 的线上 API 测试）；`BBDC_LIVE=1 python3 -m pytest -q` → 45 passed
- 状态机差分：`tests/test_store.py::test_official_review_state_machine_matches_all_bfs_edges` 对 `work/evidence/engine_bfs1.txt` 的 59,970 条官方 BFS 边逐条比较，当前 0 条不一致（20,000 状态 / 39,955 完成边）；39,955 条完成边的 `duration` 与 `eFactor` 也全部按首次复习公式逐条核对一致。
- Playwright 脚本：`work/pw/web_official_review.js`、`work/pw/web_assist_flow.js`（工作区脚本）
