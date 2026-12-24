# BBDC Re — 不背单词第三方网页客户端

针对 `不背单词.apk`（`cn.com.langeasy.LangEasyLexis` 5.11.8 / versionCode 375）的接口逆向工程与可实际使用的网页版第三方客户端。

客户端支持桌面与手机浏览器，可安装为 PWA；后端为本地 Flask 服务，负责 V3 签名、AES 解密、词书目录、官方学习策略、手机号验证码登录与接口同步。

## 立即使用

```bash
cd bbdc-re
python3 -m pip install -r requirements.txt
# 填入自己的官方访客凭据（真实凭据不随仓库分发）
cp config/guest.official.json.example config/guest.official.json
# 切换 HZBCET4 以外的官方词书时需要 sqlcipher CLI（官方词书 SQLCipher 2）
command -v sqlcipher >/dev/null || brew install sqlcipher
./run_server.sh                 # 默认 http://127.0.0.1:8765
```

打开 <http://127.0.0.1:8765>，可以：

- 点击“手机号验证码登录”，通过官方短信接口发送和校验验证码
- 点击“以访客身份进入”直接体验
- 在“导入官方账号会话”填入官方客户端的 `token / secret / user_id`

当前工作区里服务已启动在 `http://127.0.0.1:8765`。

## 网页客户端

- **桌面端**：左侧导航 + 双栏仪表盘；词书库、词典、收藏、学习、设置均为独立路由
- **手机端**：底部五项导航（学习 / 词书 / 词典 / 收藏 / 我的），适配 320–430px 宽度
- **手机验证码登录**：调用官方 `2/sms/send/by-login` 与 `2/login/by-sms`；验证码发送、6 位校验、按钮倒计时、会话切换和手机号展示均已接入
- **学习引擎**：参数来自运行中官方 APK 的 `LearnUtils` JNI 探针
  - 新词组可选 `10 / 15 / 20 / 40 / 100` 词，默认 20；复习组可选 `5 / 10 / 15 / 20` 词，默认 10
  - Leitner 分层 `level1_size=3`、`level2_size=3`、`level3_size=4`、`maxLevel=3`；新词从第 1 层开始，答对 1→2→3→完成，答错/看答案回到第 1 层（不是第 0 层）；第 2/3 层使用独立的队列阈值与优先级，不再按固定小间隔重插
  - 复习使用官方三种自评等级：`认识 / 模糊 / 不认识`，并按探针还原的 SuperMemory 组内状态机推进 `EN→CH(0) → 选择题(1) → CH→EN(2) → 完成`：模糊/不认识重插到组内第 15 / 10 位；选择题模式 1 答对按官方 `iMayKnow()` 计，模式 2 答对按 `iReallyKnow()` 计
  - 复习完成时按官方 `reviewTheWord` 结果计算 A–E 评级、EF 增减（`+0.15 / 0 / -0.25 / -0.5 / -0.75`）与下次间隔：
    - 首次复习 A 间隔 = 官方 `LearnUtils.getWordDifficulty(word)` 的分段函数（5–9 天，阈值 65/75/85/95；abandon 90.71 → A 8 天），B = A−1，C = 3，D = `newEF≥1.7 ? 2 : 1`，E = 1
    - 之后复习 A = `round(旧间隔 × 新 EF)`（旧间隔 <55 且结果 >90 时走 `旧间隔 + (90−旧间隔)/2`）；B = `round(旧间隔 × 1.2)`（>90 时 `(旧间隔+90)/2`）；C = `3 × 已复习次数`（至少 3）；D/E 按 EF 阈值 / 1 天
    - 本词书 6,135 词的官方 difficulty 全部由设备内 oracle 采集、随包保存；状态机通过 59,970 条官方 oracle 边校验（含 39,955 个完成结果）
  - 官方状态字段落库：`state`、`level`、`review_level`、`process`、`review_date`、`duration`、`efactor`、`r1/r2`、`re_success/re_fail`、`c_fail`、`learned_time`
  - 官方复习日期策略默认 `0`（所有新词次日复习），可切换 `1`（仅错词次日复习）；“熟”按钮按官方 `tooEasy()` 将词移出复习队列（state=9），不再虚构 30 天间隔
  - 四选一选项按官方形式分开显示词性与中文释义
- **辅助学习**：独立「辅助学习」页 + 学习详情折叠区，共 7 种模式：拼写、听音选义、拆词、词根词缀、近义词、词组搭配、词形变化/易混词。全量数据来自官方 5.11.8：6,135 条 `t_dict_simple` 官方释义与拆词索引；3,405 词官方近义词组；5,637 词词根/词族卡；6,135 词官方 ZPK 例句（共 104,591 条，每词至少 1 条，支持影视原声切换）；5,823 词 ZPK 词组/固定短语（19,881 条）；295 词拼写变体；6,135 词易混候选；1,429 词易混解析；415 词词形变化
- **词典与收藏**：HZBCET4 官方 6,135 个唯一词，英文 / 中文释义搜索，单词详情弹层，收藏夹；学习详情中可展开官方拆词 / 词根 / 近义 / 搭配 / 词形辅助卡片
- **官方音频**：单词美音/英音直接使用官方 CDN 音轨（`/speeches/US|UK/...-speech/<word>.mp3`），例句使用 ZPK 官方原声（`/sentence/audio|sentence/custom/<fid>.mp3|.m4a`，6,135 个词共 104,591 条例句全部可播放/切换），由后端 `/api/audio/word/<id>` 与 `/api/audio/sentence/<id>?index=N` 代理并缓存到本机 `data/audio_cache`；学习详情/词典详情可切换「换一句」，切换时自动播放该条影视原声。播放支持 Range 请求，设置页可选择美音/英音；CDN 或网络异常时回退浏览器 SpeechSynthesis。验证样本：abandon UK 单词语音 8,876 字节、abandon 例句音频 28KB，均为 MPEG/ID3 文件
- **官方词书与章节**：HZBCET4 已内置完整 6,135 词、41 个官方章节（Part 1 抓核心 40 个 Lesson + Part 2 词以序记·刷基础；6,141 个词位、6 个重复词位）。官方目录的超过 1,000 本词书现在全部可以切换：首次选择会从 `static.beingfine.cn/dicts/v3/<code>/<version>/<basename>.zip` 下载官方 ZIP，使用本机 `sqlcipher` 以官方兼容模式解密出 SQLCipher 2 数据库，解析完整词表/章节并缓存到 `data/books_cache`。已验证切换 CET4GP（1,455 词、无章节）、GKSG2027（4,206 词、51 章）与切回 HZBCET4；章节学习、搜索、音频和进度同步均按当前词书工作
- **多词书全局数据**：已打包 111,569 词的全量官方词典 `simple.db`（`data/global`）、近义/词根/词族/词形/易混辅助表和全部 111,569 词的官方 `LearnUtils.getWordDifficulty`（`data/global/difficulties.json`）；新词书里的词条用这些全局数据补全；和 HZBCET4 重叠的 `word_id` 复用其 ZPK 例句/搭配/拼写变体。未重叠的新词在首次导入时由主机端 ZPK 解码器 (`bbdc/zpk.py`) 按需下载官方 `.zpk` 并解出例句/搭配/拼写变体/易混词/音标（官方 AES-256-CBC + MD5 词头密钥）；缓存到 `data/zpk_cache`。切换词书时按全局 `word_id` 迁移本机学习进度，避免同一单词在两本书中重复记录
- **学习数据**：今日目标环、连续学习天数、最近 7 天练习柱状图、每日目标 / 学习组 / 复习组 / 复习日期策略 / 自动发音设置
- **官方同步**：`POST /api/sync` 做双向进度同步：先以官方 `bb/user-stat/process` 拉取远端 diff，按 `ut` 时间戳与本地脏记录合并，再上传本地学习进度；最后用 `bb/wordbook/learning` 上报 `LibBookProcess`（`pct_real` 万分比、`ts` 毫秒）。支持同步冲突（以较新的 `ut` 为准）、本地 `dirty` 标记、官方同步中错误码 30134/30145/30178/30181 退避重试、同步状态展示。真实账号的登录会话保持不变，凭据仅存本机
- **主题与 PWA**：浅色 / 深色 / 跟随系统；service worker 缓存应用外壳，可安装为桌面或手机应用
- **键盘与可访问性**：新词 `1–4` 选择、复习 `1 / 2 / 3` 评级、`Enter` 看答案 / 下一词、Escape 关闭弹层、focus trap、skip link

更多界面与交互说明见 [docs/WEB_CLIENT.md](docs/WEB_CLIENT.md)。

### 界面说明

> 为保护隐私，原本包含本机界面与账号信息的截图已从公开仓库移除。界面与交互说明见 [docs/WEB_CLIENT.md](docs/WEB_CLIENT.md)。

## 协议还原

**V3 URL**：`https://api.beingfine.cn/v3/{service}/{unix_ms}`；GET 参数放 query，POST 参数放 `application/x-www-form-urlencoded` body。

**请求签名**：

```
content = 按 key 排序的 "k=v&..."（不含 sign，value 为原值）
sign    = md5( base64( AES-256-CBC-PKCS7(content, key=secret, iv=IscoolInitVector) ) )
```

**响应解密**：`data_encrypted=1` 时，`data_body` 为 Base64 密文，使用同一 secret 和 IV 做 AES-CBC 解密，得到 JSON；`data_encrypted=0` 时直接解析 JSON 字符串 / 对象。`v3_security_overwrite=1` 时先保存新的 token / secret。

**访客**：`user_id=9999`，`channel=Baidu`，`type` 即 service。完整字段、错误码、同步接口族和实测说明见 [docs/PROTOCOL.md](docs/PROTOCOL.md)。

### 手机号验证码接口（实测到业务校验）

| service | 方法 | 参数 | 实测结果 |
|---|---|---|---|
| `2/sms/send/by-login` | POST | `phone_number`，**省略 `user_id`**，带 guest token 与会话签名 | 测试号触发官方限频 `30002 操作过于频繁`，说明请求形状与签名到达业务校验 |
| `2/login/by-sms` | POST | `phone_number`、`sms_code`、`user_id=0`，带 guest token | 错误验证码返回 `30164 验证码错误或已失效` |

成功登录时，后端会从响应 JSON（扁平、嵌套 `user/auth` 或 `v3_security_overwrite` 轮换）提取新 token / secret / user_id 并保存到本机会话；已用真实有效验证码在网页端完成登录并取得 token / secret；成功响应字段已按实际响应解析。

### 接口覆盖

从 APK DEX 字符串池恢复 **144 条服务路径**，并标注验证状态：

- `live-verified`：**20 条**，纯 Python 协议实现已与线上接口互通（签名、解密、业务 200）
- `live-error-verified`：**2 条**，短信发送 / 登录接口已在本机实测到官方业务错误校验（30002 / 30164），成功路径未取得
- `source-read`：6 条，方法体可读，参数直接来自 Java 源码
- `captured`：2 条，官方客户端流量中观察到
- `enumerated`：114 条，仅恢复路径；对应方法被爱加密 VMP 虚拟化

机器可读清单：[docs/API_ENDPOINTS.json](docs/API_ENDPOINTS.json)；可读目录：[docs/API_CATALOG.md](docs/API_CATALOG.md)。

已实测的核心业务接口包括：访客词书目录、词书详情、切换词书、学习计划、首页汇总、按词 id 查询进度、学习进度上报、复习任务同步、新词同步、词表同步、笔记同步、学习时长、速刷进度、播放时长、搜索日志、词书更新检查、短信发送与短信登录错误校验。

## 逆向记录

- APK 壳分析、DEX 内存提取、TLS 抓包、JNI 探针与密钥推导：[docs/REVERSING_NOTES.md](docs/REVERSING_NOTES.md)
- 协议与接口细节：[docs/PROTOCOL.md](docs/PROTOCOL.md)
- 网页客户端说明：[docs/WEB_CLIENT.md](docs/WEB_CLIENT.md)
- 官方学习策略 JNI 探测原始记录：[docs/REVERSING_NOTES.md](docs/REVERSING_NOTES.md) 第 6 节

## 测试

```bash
cd bbdc-re
python3 -m pytest -q                # 41 passed, 4 skipped（4 项为需 BBDC_LIVE=1 的线上测试）
BBDC_LIVE=1 python3 -m pytest -q    # 45 passed（含访客线上接口测试）
```

- 协议测试使用 native oracle 向量（[tests/fixtures/sign_vector.json](tests/fixtures/sign_vector.json)）和线上抓包响应密文（[tests/fixtures/v3_encrypted.json](tests/fixtures/v3_encrypted.json)）
- 复习状态机测试覆盖：对 `work/evidence/engine_bfs1.txt` 的 **59,970 条官方 BFS 边（20,000 个状态，39,955 次完成）逐条差分，Python 状态机 0 条不一致**；另有新词队列 3/3/4、初始第 1 层、答错回第 1 层、20 词全部答对 35 张卡的官方序列逐项一致、次日复习策略、SuperMemory A–E 评级状态机、难度分段首次 A/B、首次 C/D/E、后续 A/B/C/D/E 公式（A 22/65/202 阶梯、B 单向增长与 90 天分支、C 3×复习次数、D 的 EF 阈值）、EF 最低 1.3、官方 tooEasy（state=9）、熟悉 / 收藏
- API 测试覆盖：服务端驱动的学习会话、恢复与完成、复习测试模式 1/2 的选项到评级映射、重插位置、官方附属词条接口、标熟、手机号校验、短信接口错误映射、登录会话字段解析、官方音频 URL/缓存/路由与失败回退、多词书切换与跨书进度迁移、ZPK 主机端解码与字段映射
- Playwright 实测：
  - `work/pw/web_book_sync_check.js`：首页显示 6,135 词；词书页 41 个官方章节（Part 1/Part 2）；从首个章节开始学习时请求被章节过滤；从 UI 调用同步返回真实账号的 `上传 0 条，合并远端 0 条`；`pageerror` / console error 为 0
  - `work/pw/web_multibook_check.js`（本轮多词书验证）：在词书页搜索并选择 CET4GP，首页显示「四级高频核心 / 1,455 词」；再切回 HZBCET4，首页显示「6,135 词」，词书页恢复 41 个章节；`pageerror` / console error 为 0
    - `work/pw/web_audio_check.js`（本轮音频验证）：打开 abandon 词典详情，点击单词发音与例句发音分别命中 `/api/audio/word/...` 与 `/api/audio/sentence/...`（均返回 206/audio/mpeg），显示官方例句来源「权力的游戏」；设置页美音/英音切换读取 `preferences.accent` 成功并恢复为 US；`pageerror`/console error 为 0
  - 旧版 `work/pw/web_official_review.js`、`web_assist_flow.js` 等脚本基于 200 词演示顺序编写（首词 abandon），保留为历史证据，不再作为当前全量词书顺序的断言

## 命令行

```bash
python3 -m bbdc.cli books --limit 10
python3 -m bbdc.cli select HZBCET4
python3 -m bbdc.cli plan
python3 -m bbdc.cli sync
python3 -m bbdc.cli search abandon
```

`select` / `sync` 会实际调用线上接口；`sync` 使用本地进度和当前选中的词书。

## 项目结构

```
bbdc-re/
├── bbdc/               # 纯 Python 客户端、协议、官方学习引擎、Flask 后端、CLI
│   ├── protocol.py     # 签名、AES 加解密、V3 信封
│   ├── session.py      # guest / imported / 手机号登录会话
│   ├── client.py       # BBDCClient：V3 请求、同步接口、短信登录
│   ├── store.py        # 官方 BBWordProcess 字段、Leitner 与 SuperMemory 状态机、活动统计、单词包
│   ├── app.py          # /api/* + SMS 登录 + 学习会话 + 静态前端
│   └── cli.py          # 命令行
├── web/                # 无构建步骤的网页客户端
│   ├── index.html
│   ├── app.js
│   ├── styles.css
│   ├── manifest.webmanifest
│   ├── sw.js
│   └── icons/
├── data/
│   ├── catalog.json    # 官方词书目录快照（1040 本）
│   ├── words.json      # HZBCET4 全量词书（6,135 词、41 章节、官方词典/ZPK/difficulty + ECDICT 英文释义回退）
│   ├── global/         # 官方全量词典 simple.db、辅助表、111,569 词 difficulty
│   ├── books_cache/    # 运行时按需导入的其他词书缓存（不随 zip 分发）
│   └── zpk_cache/      # 运行时按需下载解码的官方 ZPK 缓存（不随 zip 分发）
├── config/
│   ├── guest.official.json.example  # 访客凭据模板（真实文件已 gitignore）
│   └── guest.official.json  # 本地私有访客凭据（不提交）
├── tests/
├── docs/
│   ├── PROTOCOL.md
│   ├── API_CATALOG.md
│   ├── API_ENDPOINTS.json
│   ├── WEB_CLIENT.md
│   ├── REVERSING_NOTES.md
└── scripts/
    ├── build_words.py
    └── build_api_catalog.py
```

## 边界与未验证部分

- **学习逻辑**：新词分组、Leitner 参数（3/3/4、maxLevel=3）与复习策略的常量来自官方 APK 运行期 JNI 反射；SuperMemory 复习的组内测试状态机、A–E 评级、EF、按官方 difficulty 分段的首次/后续天数公式、位置 10/15 重插、`tooEasy()` 行为已用设备内官方 VMP 实现（JNI→Java 反射 oracle）逐条取样验证。早期误认为 `firstALevelReviewDuration` / `speedUpReviewDuration` 是“分钟级”；现确认前者是首次 A 的天数分段（5–9 天），后者只在合成探针的 `process==0` 后续复习分支出现（7–54 天），正常 `process>0` 路径按 EF 公式。网页端已同时实现正常路径与 `process==0` 分支（`max(EF 公式, speedUp(difficulty))`，`speedUp` 使用 0–300 全整数探针表）。官方 `LeitnerCardInMemoryImp` 的队列选择、补位、层进/回退路径已按设备内 20 词全对、6 词全错、第 2/3 层答错探针逐项对齐（详见 [OFFICIAL_LEARNING_ENGINE.md](docs/OFFICIAL_LEARNING_ENGINE.md)）。
- **手机号登录**：两条短信接口的请求形状、签名与错误码已在线验证；本轮已用真实有效验证码在网页端完成一次登录并取得 user token/secret（凭据保存在本地会话文件，不随仓库或 zip 分发）。换绑手机号、密码登录、微信 / QQ 登录、支付仍未实现。
- **词条内容**：HZBCET4 的 6,135 个唯一词、41 个章节及词表顺序来自官方词书数据库；其他官方词书现在也能按需切换并完整导入官方 ZIP 的词表和章节。词典、近义、词根、词族、词形、易混与官方 difficulty 来自 5.11.8 SQLCipher 数据库、全局专用表及运行期 oracle（全量 111,569 个词典词都有官方 difficulty）。官方 ZPK（`ZpkUtils.convert2WordBaseInfo`）的格式已完整逆向并实现主机端解码（`bbdc/zpk.py`）：外层 protobuf 的 field 1 是 AES-256-CBC 密文，key 为词头小写 MD5 的 32 个 ASCII 字节，IV 为 `IscoolInitVector`；内层 field 1 是 JSON，field 2 是内嵌音频。HZBCET4 全部 6,135 个 ZPK 在主机端解码后与官方导出逐项一致（例句/词组结构/拼写变体均 6,135/6,135）；其他词书的新词在首次导入时按需下载并解码官方 ZPK，已验证 CET4GP 29/29、GKSG2027 660/660、BSDGZ10 153/153 个新词 ZPK 全部成功。英文 `definition_lines` / `tags` 仍以 ECDICT 补齐；官方单词/例句音频按需从官方 CDN 下载并缓存。切换词书以及首次拉取新词 ZPK 需要网络、`sqlcipher` 命令行（词书数据库解密）；词书缓存到 `data/books_cache`，ZPK 缓存到 `data/zpk_cache`，均不随交付 zip 分发。
- **同步语义**：词级进度字段采用线上实测的缩写记录（`wd/wi/st/pr/ef/du/rd/zu/tp/lt/ut/rh/dh/ah/bt/bi/ft/cf`）；服务端以 `ut` 为主合并依据。已验证：访客账号上传 1 条单词进度、拉取并合并 6 条远端记录、词书百分比上报成功；真实账号执行空改动同步成功（上传 0 条、远端 0 条、`pct_real=0`），没有写入伪造学习记录。同步中错误码会退避重试；离线时不会把本地记录标记为已同步。
- **其他功能**：单词、例句已使用官方音频并按需缓存；拼写/听音辅助的其余合成音、语音评测、跟读评分、PDF、笔记、支付等尚未实现。
- **部署**：后端是本地 Flask 开发服务器；部署到公网前应替换为生产 WSGI 服务器，并处理 HTTPS、访问控制与账号凭据存储。

## 数据与致谢

- 官方接口和词书目录版权归不背单词 / `learnywhere.cn` 所有；本项目仅做本地协议研究与互操作实验。
- 演示词条来自 [skywind3000/ECDICT](https://github.com/skywind3000/ECDICT)，通过 `ecdict.csv` 筛选 `cet4` 标签生成（脚本 [scripts/build_words.py](scripts/build_words.py)）。
