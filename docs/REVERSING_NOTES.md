# 逆向记录与证据

## 1. APK 保护层

- 原始 APK 的 `classes.dex/classes2.dex/classes3.dex` 只包含壳（`s.h.e.l.l.S`、`s.h.e.l.l.A`）和约 85 个应用 activity/bridge 类；业务方法被爱加密（ijiami）抽取为 native/VMP 或替换成空壳。
- APK 内的 `assets/ijiami.dat`、`assets/ijiami.ajm`、`assets/af.bin`、`assets/signed.bin`、`assets/ijm_lib/*/libexec*.so` 属于壳/保护层；`libcommon.so` 导出 `Secrets.getApiSecret/getAESInitVector/getDESEncryptKey/getNoteSecret/getDBKey`。
- 直接重新签名 APK 后启动会被保护层检测并以 `System.exit(0)` 退出，因此最终采用**原签名 APK + 动态采集/只读分析**，没有分发修改后的 APK。

## 2. 内存 DEX 提取

- 以 root 的 `su` 上下文，通过 `/proc/<pid>/maps` 找到 `[anon:dalvik-DEX data]` 区域；用自编 ARM64 静态工具 `readrange` 读取进程内存，得到两个已解密的 DEX：
  - `bbdc_dex_a.dex`：8,396,964 字节；`bbdc_dex_b.dex`：4,052,496 字节；jadx 合计处理 3,678 个类。
- ART 在内存中保存 DEX 时会改写校验/签名头，直接交给 jadx 会报 checksum 错误；重新计算 SHA-1（偏移 12–31）和 Adler-32（偏移 8–11）后可正常解析。
- jadx 在默认模式会因 debug-info 偏移异常大量失败。使用 `--no-debug-info --show-bad-code -m fallback` 得到完整线性 IR，或 `--no-debug-info` 获得可读 Java 片段；关键方法用 smali、dexdump 和运行期探针交叉验证。
- 注入/动态观测的弯路：Frida 17 的 Java bridge 需要单独打包；Frida attach 触发安全层（raise(19)、ptrace/proc maps 检查等），不适合作为只读分析的主路径。最终改用 **MITM + LD_PRELOAD JNI 探针**。

## 3. HTTPS 抓包

- 官方 V3 的 TrustManager 做了两件事：
  1. 用系统默认 TrustManager 校验服务端证书链；
  2. 比较叶子证书 `SubjectDN` 是否等于打包在 `res/raw/beingfine.pem` 的 `CN=*.beingfine.cn`。
- 实验环境（Android 14 研究镜像）：
  - 生成自有 CA 和 `CN=*.beingfine.cn` 的叶子证书（SAN 覆盖 `*.beingfine.cn` 等）；
  - 把 CA 加进 `/system/etc/security/cacerts` 与 `/apex/com.android.conscrypt/cacerts`，并让 zygote 的 mount namespace 也看到（`mountns` 小工具调用 setns + bind mount），重启 App 后系统信任生效；
  - 设全局 HTTP proxy 到 `10.0.2.2:8888`，本地 `mitm_proxy.py` 做 CONNECT 终止/TLS 解密/上游转发并记录 JSONL。
- 采集结果在 `work/capture/traffic.jsonl`（原始请求、响应头、body、base64 与可读文本）和 `work/capture/decoded.jsonl`（本仓库脚本解密后）。
- 官方客户端截图：`work/evidence/` 中 `05-next.png`（登录）、`15-books.png`（词书）、`22-learn.png`（学习页）。

## 4. 关键 native 方法取证

保护层把大量 Java 方法虚拟化；为拿到可验证的协议语义，写了两个轻量 JNI 探针，通过 Android 系统的 `wrap.<package>` 属性 + `LD_PRELOAD` 注入到**原始 APK 进程**（不改 APK、不改签名）：

1. `libprobe.so`：在 Application 加载后，取 `ActivityThread.currentActivityThread().getApplication().getClassLoader()`，加载 `cn.com.langeasy.LangEasyLexis.util.WDTransAction`，对输入 Map 调用私有 native `getContent` 与 `generateSign`，把结果写入 App 私有目录。
2. `libsetup.so` / `libdbkey.so`：恢复/调用 `UserPreferences`、`initUserInfoIfExists`、`Secrets.getDBKey(i)` 等，辅助验证访客状态与数据库密钥。

探针得到的 `getContent` 输出（hex 解码）是 `a=1&b=2&timestamp=123`；对 `generateSign` 的输出做公式比对，确认是 `md5(base64(AES-CBC-PKCS7(content, secret, IV)))`。这个结论随后被线上请求验证。

其它 native 结果：

- `Secrets.getAESInitVector()` = `IscoolInitVector`（16 字节）。
- `Secrets.getApiSecret()` 由 `SHA256(packageName)` 的 hex 字符串 XOR 固定常量得到（32 hex 字符）；不是 V3 签名密钥。
- `Secrets.getDBKey(i)` 返回 7 组 SQLCipher passphrase；`LexisDBDao`/`LexisDictDao`/`WordRootDao` 的 `getSqliteEncryptKey()` 分别对应 bbdb/simple/wordroot 密钥，已用 sqlcipher CLI 验证简单库可直接打开。下载的 HZBCET4 词书库不在这些按库密钥中；改为在运行中的官方 App 内调用 `BBWordProcessDao.getBookWordList(curBook)`，该库被作为 schema `HZBCET4` ATTACH 到 `LangEasyLexis.db`，随后用 `sqlto` 导出 `LangEasyLexisV3_HZBCET4` 与 `chapter` 表（6,135 个唯一词、41 个章节、6,141 个词位）。
- 通过预加载探针调用了 `LexisDBDao` / `LexisDictDao` 的 `getSqliteEncryptKey()` 与 `getDataBaseName()`，确认内部 `simple.db`、`xyzc.db`、`wordroot.db` 等使用的密钥与数据库名。

## 5. 抓包中看到的业务流

1. 首次进入登录页 -> 同意隐私 -> 年龄确认 -> 游客入口“随便看看”。
2. App 请求 `/v3/3/bb/wordbooks/for-guest` 取 1040 本词书目录，并加载封面图。
3. 选中 `HZBCET4` 后：
   - 下载 `static.beingfine.cn/dicts/v3/HZBCET4/3/LangEasyLexisV3_HZBCET4.db.zip`；
   - `POST /v3/bb/user/wordbooks` 同步当前词书，返回加密 `{}`；
   - `GET /v3/bb/studyplan` 取到 `mainbook_id=843`、`mainbook_daily_learn=20`。
4. 通过直接启动 `NewLearnActivity`（原生 UI 的登录闸门只在 MainActivity 侧）可以进入学习页；词卡数据来自本地 SQLCipher 词库和下载的 `.zpk` 资源，学习过程本身先离线记录，退出后由 `bb/user-stat/*` 与 `bb/wordbook/learning` 同步。抓包没有捕获到学习记录的即时上传（本地状态 + 定时/条件同步）。
5. 客户端还验证了 `POST /v3/bb/wordbook/learning`：`stat` 为 `LibBookProcess` 数组的 JSON 字符串；线上返回 200。
6. 学习同步接口族：`SyncChainService.call2()` 对 guest 会直接返回，因此游客态抓不到同步链请求。改为按接口最小表单直接探测：`stat=[]` + `last_sync_time` 调通了 `review-task`、`new-words`、`process`、`wordlist`、`note/report`、`sushua-process`、`learn-duration`、`process-history2`、`2/bb/user-stat/study`；`playback-duration` 使用 `datas=[]`，`search-logs` 使用一条 `SearchLog`。响应结构与字段见 [PROTOCOL.md](PROTOCOL.md) 3.7。
7. 短信登录流量：清空 App 数据后重走同意隐私 → 年龄确认 → “其他登录方式 → 手机号登录”，输入测试号 `10000000000` 并点击下一步。抓包得到 `POST /v3/2/sms/send/by-login/{ts}`，表单仅 `phone_number`（省略 `user_id`，带 guest token）；官方直接返回 30002 限频。随后输入 6 位测试验证码（用键盘点按触发），抓到 `POST /v3/2/login/by-sms/{ts}`，表单 `phone_number`、`sms_code`、`user_id=0`，错误验证码返回 30164。随后用本仓库的 Python 客户端复放这两条请求，同样得到 30002 / 30164，确认请求形状与签名一致。

## 6. 官方学习引擎参数动态探测

`LeitnerCardInMemoryImp` / `SuperMemoryInMemoryImp` / `LearnUtils` 的方法体同样被 VMP 保护，但静态方法和 `LearnStrategy` 字段可在原 APK 进程内直接通过 JNI 调用 / 反射读取。新增探针 `work/scripts/liblearnprobe.so`、`liblearnprobe2.so`（源码 `work/scripts/learnprobe_lib.c` / `learnprobe2_lib.c`），在 `LD_PRELOAD` 载入后等待 Application 启动，通过 `ActivityThread` 取得 classloader，然后调用：

- `LearnUtils.createLearnConfigByType(0..6)`，读 `LearnStrategy` 的 `type/group_size/level1_size..level4_size/maxLevel`；
- `LearnUtils.getGroupSizeByStrategy(1..6)`；
- `LearnUtils.getAllLearnStrategy(false/true)`（List 迭代 + 字段反射）；
- `LearnUtils.getSettingLearnStrategy(boolean, boolean)`、`getReviewDateStrategy()`、`isReviewLearnByGroup()`、`isReviewDateNextDay()`、`getLearnChoiceType()`、`getStaticLearnModelStr()`、`getAssistTabOrderStr()`、`getStrategyDisplayName(type, isReview)`；
- `LearnUtils.getWordDifficulty(String)`；
- `SuperMemoryInMemoryImp.defaultRatingLevel()`、`defaultTestMode()`。

探测结果（写入 App 私有目录后拉取）：

- 所有 `LearnStrategy` 的 `level1_size=3`、`level2_size=3`、`level3_size=4`、`level4_size=INT_MAX`、`maxLevel=3`；`type 0..6` 的 `group_size` 依次为 `10,20,15,10,5,40,100`。
- `getAllLearnStrategy(false)` 返回 5 项：`10,15,20,40,100`；`getAllLearnStrategy(true)` 返回 4 项：`5,10,15,20`。
- 默认值：`getSettingLearnStrategy(false,false)=1`（20 词/组）、`(true,false)=3`（10 词/组）、`getReviewDateStrategy()=0`、`isReviewLearnByGroup()=true`、`isReviewDateNextDay()=true`、`getLearnChoiceType()=0`、`defaultRatingLevel()=0`、`defaultTestMode()=0`。
- 复习日期策略文案：type 0“全部次日复习 / 所有新学单词，均在次日复习”；type 1“错词次日复习 / 仅错过的单词次日复习，减少复习压力”。
- 学习模式：`getStaticLearnModelStr()="丰富"`；`isSpellSplitEnabled()=true`、`isWordSplitMemory()=true`、`isSpellEnKeyboardLocked()=true`、`isLearnContainSpeakerTest()=false`。
- 辅助标签顺序：`词组搭配 - 特殊变形 - 派生词 - 词根词缀 - 笔记 - 近义`。
- 难度函数示例：`abandon=90.71`、`space=88.38`、`spacious=67.43`、`the=97.98`、`ability=93.27`、`academic=86.20`（离屏探针返回的 double，范围 0–100）。

结合可读的 `BBWordProcess`、`BBCoreEngine`、`LearnReviewEngine`、`LeitnerCardInMemoryImp`、`SuperMemoryInMemoryImp`、`NewLearnAndReviewParentActivity`、`NewReviewActivity` 源码骨架，确认了：

- 新词引擎为 Leitner 多级列表：`listLevel0..listLevel4`、`listFinishLearned`、`mTotalNum`、`maxLevel`；方法面包括 `iDontKnow() / iMayKnow() / iReallyKnow() / tooEasy() / notTooEasy()` 与 `nextWord()`。
- 复习引擎为 SuperMemory：`RATING_LEVEL_0..F` 共 7 级、`REVIEW_FAIL_INSERT_POS=10`、`REVIEW_PASS_INSERT_POS=15`、`HLR_DURATION=55`、`MAX_DURATION=90`；复习有 `EN_TO_CH=0`、`MULTIPLE_CHOICE=1`、`CH_TO_EN=2` 等测试模式。
- 复习 UI 的 `doKnownProcess(boolean)` / `doUnKnownProcess(boolean)` 绑定 `iReallyKnow()` 与 `iMayKnow()`；`NewReviewActivity` 在 `mTestMode == 1` 时把正确选择记为 `iMayKnow()`（模糊），否则记 `iReallyKnow()`（认识）。`NewLearnAndReviewParentActivity` 的“熟”按钮调用 `tooEasy()`，否则 `notTooEasy()`。
- `BBWordProcess` 的状态常量：RE_LEARN=0、TO_LEARN=1、LEARNING=2、TO_REVIEW=3、REVIEWING=4、SPELLING=8、FINISH=9；`ANSWER_RIGHT/DIM/WRONG=1/2/3`；`RESULT_ANSWER_*`：UNDO=0、KNOW=1、UNKNOWN=2、DIM=3、DELETE=4、CANCEL_DELETE=5。
- 第三个探针（`liblearnprobe3.so`）直接构造 `LeitnerCardInMemoryImp` / `SuperMemoryInMemoryImp` 并调用可访问方法（构造实例未注入真实学习数据，只用于确认常量/方法语义）：
  - `LeitnerCardInMemoryImp.getWordMaxLevel()` = `3`，与 `LearnStrategy.maxLevel=3` 一致；
  - `SuperMemoryInMemoryImp.getRatingHistoryTag(1..6)` = `A / B / C / D / E / F`；
  - 默认空 `BBWordProcess` 上 `reviewRatingForWord()` = `6`、`reviewTestModeForWord()` = `0`；
  - 本轮新增 JNI→Java 反射 oracle（`work/oracle/src/oracle/Probe.java`）直接在官方进程内调用 VMP 方法：
    - `reviewTheWord(BBWordProcess,int)` 的组内状态机、A–E 评级与 EF 增量已用 59,970 条转移校验；补齐真实 `word` 字段后进一步得到官方间隔公式：首次 A 由 `LearnUtils.getWordDifficulty(word)` 分段决定（5–9 天），B=A−1，C=3，D 按 `newEF≥1.7` 取 2/1，E=1；后续 A=`round(old×newEF)`、B=`round(old×1.2)`（>90 走 `(old+90)/2`）、C=`3×已复习次数`、D/E 按阈值/1 天。6,135 词的官方 difficulty 已采集并随包保存（详见 [OFFICIAL_LEARNING_ENGINE.md](OFFICIAL_LEARNING_ENGINE.md)）。
    - `NewReviewActivity.doKnownProcess()` 证实模式 1 答对调用 `iMayKnow()`（raw=2），模式 2 答对调用 `iReallyKnow()`（raw=3）；网页端已按此映射。
    - `tooEasy()` 实测把词从 `listReview` 移到 `listTooEasy/listAlreadyReviewd`，`state=9`，不改写 `duration/eFactor/review_date`；网页端“熟”按钮随之调整。
  - `firstALevelReviewDuration(double)` 与 `speedUpReviewDuration(double)` 的角色已厘清：前者就是首次 A 的**天数**分段函数（阈值 65/75/85/95，输出 5–9），首次 B 再减 1；早期把它标成“分钟级”是误读。后者在合成探针的 `process==0` 且已有历史的后续 A 分支出现（7–54 天，abandon/ a 等与 speedUp 输出一致），正常 `process>0` 路径按 EF 公式；网页端已同时实现正常路径与 `process==0` 分支（0–300 整数全表，见 `store.py` 的 `OFFICIAL_SPEEDUP_RANGES`）。

VMP 的内部边界仍不能全量静态还原；本轮把能够动态验证的 SuperMemory 复习状态机、含词难度与复习次数的间隔公式、选项评级映射与 `tooEasy()` 落地，并纠正了 `firstALevelReviewDuration` / `speedUpReviewDuration` 的单位与调用条件。新词 `LeitnerCardInMemoryImp` 的层队列已在合成探针中验证：20 词全对 35 张卡序列、6 词全错、第 2/3 层答错回第 1 层；详见 [OFFICIAL_LEARNING_ENGINE.md](OFFICIAL_LEARNING_ENGINE.md) §3。

## 7. 尚未验证的部分

- 微信 / QQ / 账号密码登录的请求体与 OAuth 回调：路由在 DEX 字符串池中，方法体被 VMP 保护，本机也没有第三方账号授权，未做动态验证。
- 支付、退款、PDF、跟读评分、语音评测、笔记等外围业务（路径已列入接口目录，未全部动态复现）。
- V1 旧协议（`v1sign`、旧加密密钥）。
- 手机号验证码登录已用真实有效验证码完成一次网页端登录并签发 user token/secret；换绑手机号、密码登录、微信 / QQ 登录尚未实测。
- 官方 HZBCET4 全量 6,135 词的 SQLCipher 词条、词根、近义词、词族、ZPK 例句/词组/拼写变体与 difficulty 已取得并接入；官方单词语音/例句音频通过 CDN 按需代理并缓存；其他官方词书已支持按需下载、解密和导入；ZPK 主机端解码器也已落地，其他词书的新词在首次导入时按需拉取并解码官方 ZPK（见 [OFFICIAL_LEARNING_ENGINE.md](OFFICIAL_LEARNING_ENGINE.md) 第 4 节）。
- 词书 ZIP 下载路径已确认：`https://static.beingfine.cn/dicts/v3/{code}/{version}/{url basename}.zip`；ZIP 内 `.db` 用 SQLCipher 解密：`PRAGMA key='arsenal iscool'; PRAGMA cipher_compatibility = 2;`。运行期 hook 捕获 `PRAGMA cipher_default_compatibility = 2`，兼容模式是此前默认 SQLCipher 4 打不开的原因。HZBCET4/CET4GP/GKSG2027 均已解出并导入，HZBCET4 41 章、GKSG2027 51 章、CET4GP 无 chapter 表。
- VMP 内部边界：`firstALevelReviewDuration`（首次 A 天数）已落地；`speedUpReviewDuration` 仅在 `process==0` 的旧式后续 A 分支出现，网页端已接入该分支（正常 `process>0` 路径仍按 EF 公式）；`LeitnerCardInMemoryImp` 的队列推进/回退已对齐。SuperMemory 完成路径的组内状态机、A–E 评级、位置 10/15、含 difficulty/复习次数的间隔公式与 `tooEasy()` 已按本轮 oracle 证据实现。
- 其余 VMP 方法的请求参数级文档：接口目录中仍用 `enumerated` 标注，避免把猜测当成已验证事实。

## 8. 交付物索引

- 协议：[PROTOCOL.md](PROTOCOL.md)
- 144 条服务路径：[API_CATALOG.md](API_CATALOG.md)、[API_ENDPOINTS.json](API_ENDPOINTS.json)
- 客户端核心：[bbdc/protocol.py](../bbdc/protocol.py)、[bbdc/client.py](../bbdc/client.py)、[bbdc/store.py](../bbdc/store.py)、[bbdc/app.py](../bbdc/app.py)
- 官方学习引擎动态验证：[OFFICIAL_LEARNING_ENGINE.md](OFFICIAL_LEARNING_ENGINE.md)
- 官方内容合并脚本：[tools/enrich_official_aux.py](../tools/enrich_official_aux.py)
- 网页客户端：[web/index.html](../web/index.html)、[web/app.js](../web/app.js)、[web/styles.css](../web/styles.css)、[manifest.webmanifest](../web/manifest.webmanifest)、[sw.js](../web/sw.js)；功能说明见 [WEB_CLIENT.md](WEB_CLIENT.md)
- 测试：[tests/test_protocol.py](../tests/test_protocol.py)、[tests/test_store.py](../tests/test_store.py)、[tests/test_sms_login.py](../tests/test_sms_login.py)、[tests/test_web_engine.py](../tests/test_web_engine.py)、[tests/test_live_api.py](../tests/test_live_api.py)
- 截图：为保护隐私，公开仓库不包含界面截图。

- 全量 difficulty：通过延长 `batchdiff` 任务分批对 `t_dict_simple` 的 111,569 个词调用 `LearnUtils.getWordDifficulty(String)`，结果保存到 `data/global/difficulties.json`（与 HZBCET4 的 6,135 个结果逐词对照一致，大小写同形词分别保留）。

- ZPK 解密突破：用 Frida hook `libcrypto.so` 的 `EVP_CipherInit_ex`，在 `ZpkUtils.convert2WordBaseInfo` 调用时读取到 32 字节 key 和 IV；对比多个词发现 key 等于 `md5(word).hexdigest()` 的 ASCII 字节，IV 为 `IscoolInitVector`，模式 AES-256-CBC。外层 protobuf field 1 是密文；内层 field 1 是 JSON，field 2 是内嵌 MP3。主机端 `bbdc/zpk.py` 解码 6,135 个 HZBCET4 ZPK，与官方导出逐项一致，并用于其他词书新词按需增强。
