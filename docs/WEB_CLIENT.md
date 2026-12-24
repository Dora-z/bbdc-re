# BBDC Re — 不背单词第三方网页客户端

## 1. 概览

BBDC Re 是 `bbdc-re` 仓库里的网页版第三方客户端。后端是本地 Flask 服务，前端是无构建步骤的 Vanilla SPA；桌面端使用左侧导航与双栏仪表盘，手机端使用底部五项导航。界面支持浅色 / 深色 / 跟随系统主题，并带有 PWA manifest 与 service worker，可安装为桌面或手机应用。

- 本地地址：`http://127.0.0.1:8765`
- 启动：`cd bbdc-re && ./run_server.sh`
- 首次使用：登录页点击“手机号验证码登录”、“以访客身份进入”，或在“我的 / 导入官方账号会话”填写官方 `token / secret / user_id`
- 所有学习数据保存在本机的 `data/progress.sqlite3`；官方账号会话保存在 `data/session.json`（仅本机）
- 当前 service worker 缓存版本：`bbdc-re-v8`

## 2. 界面

### 界面

> 为保护隐私，界面截图已从公开仓库移除；交互和页面说明保留在本文档中。

## 3. 功能

### 手机号验证码登录

- 登录页主操作“手机号验证码登录”打开模态表单；支持 `+86`、空格、连字符归一化
- `获取验证码` 调用后端 `POST /api/auth/sms/send`，后端按官方形状请求 `POST /v3/2/sms/send/by-login/{ts}`（`phone_number`，省略 `user_id`）
- 登录调用 `POST /api/auth/sms/login`，后端请求 `POST /v3/2/login/by-sms/{ts}`（`phone_number`、`sms_code`、`user_id=0`）
- 成功后保存新的 `token / secret / user_id / phone`，页面切换为账号会话；错误时在表单内显示官方 `user_msg`（如 30002 操作频繁、30164 验证码错误）
- 已验证：请求形状 / 签名到达官方业务校验、错误路径与 UI 错误展示；并已用真实有效验证码完成一次网页端登录，成功签发并保存 user token / secret（凭据不入库、不随交付包分发）
- `我的` 页面保留“导入官方账号会话”作为手动备用入口

### 学习主链路（按官方 LearnUtils 与 SuperMemory oracle 探测结果）

- 新词学习组可选 `10 / 15 / 20 / 40 / 100` 词（默认 20）；复习组可选 `5 / 10 / 15 / 20` 词（默认 10）
- 新词为四选一，选项按官方样式分开显示词性（`n.` / `vt.`）与中文释义
- 官方 `LearnStrategy` 参数：`level1_size=3`、`level2_size=3`、`level3_size=4`、`maxLevel=3`
  - 答对：层级 `0 → 1 → 2 → 3`，按对应间隔（3 / 3 / 4）插入后续队列；第 3 层再次答对完成该词
  - 答错或看答案：回到第 1 层并追加到 listLevel1 末尾（不是回到第 0 层）；第 2/3 层答错也回第 1 层
  - “熟”：按官方 `SuperMemoryInMemoryImp.tooEasy()` 实测，移出当前组且状态置 `9 (FINISH)`，不再虚构长间隔
- 复习使用官方三种自评等级与官方组内状态机（`testMode/r1/r2/cFail/reFail/reSuccess`）：
  - 自评 `认识` → `iReallyKnow()`（raw=3）；`模糊` → `iMayKnow()`（raw=2）；`不认识` → `iDontKnow()`（raw=1）
  - 测试模式 0（EN→CH）→ 模式 1（选择题，`iMayKnow`：答对 raw=2、答错 raw=1）→ 模式 2（CH→EN，答对 `iReallyKnow` raw=3、答错 raw=1）→ 完成
  - `不认识` 使 `cFail/reFail` 增加，累计 3 次在 `testMode<2` 时推进模式；`testMode≥2` 时 `模糊` 或 `认识` 触发完成
  - 未完成的重插：不认识 → `REVIEW_FAIL_INSERT_POS=10`；模糊 / 答对但未完成 → `REVIEW_PASS_INSERT_POS=15`
  - 完成时按官方质量公式得到 `quality 1..5 (A..E)`，随后更新 EF（`+0.15/0/-0.25/-0.5/-0.75`，最低 1.3）与下次间隔：
    - 首次 A 用官方 `LearnUtils.getWordDifficulty` 分段（<65→5，65–75→6，75–85→7，85–95→8，≥95→9 天）；B=A−1；C=3；D 在 `newEF≥1.7` 时为 2 否则 1；E=1
    - 之后 A：`floor(旧间隔 × 新 EF + 0.5)`，旧间隔 <55 且结果 >90 时走 `旧间隔 + (90−旧间隔)//2`（实测 50→70、54→72）；B：`round(旧间隔×1.2)`，>90 时 `(旧间隔+90)//2`；C：`3×已复习次数`；D/E 同上
    - 本词书 6,135 词均附官方 difficulty（如 abandon 90.71 → 首次 A 8 天、ability 93.27 → 8 天、a 99.41 → 9 天）
    - 连续 A 实测 `6 → 17 → 50 → 70 → 227 → 772` 天；`review_date = 今日本地日历日 + 天数`
  - 完成时 `state=3`、`process+1`、本轮测试计数清零；官方状态字段落库：`state`、`level`、`review_level`、`process`、`review_date`、`duration`、`efactor`、`r1/r2`、`re_success/re_fail`、`c_fail`、`learned_time`
  - 以上组内状态机与评级/间隔公式在 59,970 条官方 oracle 转移（20,015 NEXT + 39,955 FIN）上校验；`01–10` 既有日期阶梯实现已删除
- 复习日期策略：`0` 全部次日复习（默认）/ `1` 仅错词次日复习（作用于新词完成后的首次复习日期）
- 学习会话由服务端持久化（`settings.official_session_learn/review`），刷新或离开后可继续；完成一组后清除

### 官方辅助学习

- 侧边栏新增「辅助学习」路由 `#/assist`，首页也有入口；另在学习结果与词典详情提供可折叠的辅助卡片
- 七种模式：`拼写`、`听音`、`拆词`、`词根`、`近义`、`搭配`、`词形`
- 数据全部来自官方 5.11.8 资源：
  - `simple.db.t_dict_simple`：全量 6,135 词官方释义、US/UK 音标、`division` 拆词索引（如 `0,3 → a·ban·don`）
  - `bbdb.db.t_synonym_datas/t_synonym_words`：3,405 词组近义词组（按词性展示）
  - `wordroot.db.card_info/word_family/...`：5,637 词词根卡/词族、记忆法/例句
  - 官方 ZPK（`ZpkUtils.convert2WordBaseInfo`）：6,135 词官方例句，5,823 词词组搭配/固定短语（19,881 条），295 词拼写变体，6,135 词易混候选
  - `t_dcbx_4client` / `t_confuse_parse_4client`：415 词词形变化、1,429 词易混解析
- 拼写：中文释义 + US/UK 浏览器朗读 + 输入检查 + 提示显示官方 `division` + 接受官方拼写变体
- 听音：单词使用官方美音/英音音轨，例句使用官方原声；后端代理并缓存，异常时回退浏览器 SpeechSynthesis；四选一释义
- 该页练习不写入正式学习进度，页面显示本轮练习正确数/次数
### 学习会话 API 驱动

- `/api/learning/start` 返回当前词（含 4 个选项或复习评级）、`done_count`、`total`、`early`、`current_level`
- `/api/answer` 由服务端验证当前词并推进队列，返回答题结果、下一词、完成状态与新统计；过期 / 不匹配会话返回 409
- 复习模式接受 `rating: "know" | "dim" | "unknown"`；测试模式 1/2 可提交 `selected_id`，服务端按官方 UI 映射（模式 1 答对 raw=2、模式 2 答对 raw=3、答错 raw=1）推进

### 词典、收藏与数据

- 本地 HZBCET4 全量 6,135 词，词条及拆词/词根/近义/搭配/词形附属内容已合并官方 5.11.8 SQLCipher 与全量 ZPK 数据；支持英文单词与中文释义查询；词书页展示 41 个官方章节并可从章节开始学习
- 单词详情弹层、官方单词/例句音频（异常回退浏览器语音合成）、辅助学习折叠区、收藏 / 取消收藏、收藏夹
- 首页今日目标环、连续学习天数、最近 7 天练习柱状图
- 设置每日目标、学习组、复习组、复习日期策略、自动发音；引擎参数卡展示 JNI 探测结果
- 清空本地进度、恢复访客会话、导入账号会话、同步进度

### 键盘与可访问性

- 新词：`1–4` 选择选项，`Enter` 看答案 / 下一词
- 复习模式 0：`1` 认识、`2` 模糊、`3` 不认识；模式 1/2：`1–4` 选择选项；`Enter` 下一词
- 辅助学习：拼写输入 `Enter` 检查；其他模式使用按钮操作
- 对话框：focus trap、Escape 关闭、显式 label
- 手机与桌面均提供 skip link、可见 focus 样式、44px 触控目标、`prefers-reduced-motion`

## 4. 前端结构

```
web/
├── index.html              # 应用外壳：侧栏、主内容区、底部导航、toast、modal 容器
├── app.js                  # 路由、状态、视图、SMS 弹层、服务端学习会话、PWA 注册
├── styles.css              # 设计 token、桌面/移动布局、浅/深色主题、评级与表单
├── manifest.webmanifest    # PWA 元数据与快捷方式
├── sw.js                   # 应用外壳缓存 v5
└── icons/
    ├── icon-180.png
    ├── icon-192.png
    └── icon-512.png
```

前端没有 npm / 构建步骤；Flask 直接提供 `web/` 下的静态文件。

## 5. 本地后端 API

| 方法 | 路径 | 说明 |
|---|---|---|
| GET | `/api/state` | 会话、当前词书、统计、偏好、7 天活动、连续天数 |
| GET / POST | `/api/settings` | 读取 / 保存 `daily_goal`、`learn_group_size`、`review_group_size`、`review_date_strategy`、`auto_speak` |
| GET | `/api/catalog` | 词书目录快照 |
| POST | `/api/catalog/refresh` | 调官方 for-guest 接口刷新目录 |
| POST | `/api/book/select` | 选择词书并同步官方 `bb/user/wordbooks` + `bb/studyplan` |
| POST | `/api/auth/sms/send` | 调用官方 `2/sms/send/by-login` 发送验证码（真实短信接口） |
| POST | `/api/auth/sms/login` | 调用官方 `2/login/by-sms` 校验验证码并切换会话 |
| POST | `/api/learning/start` | 创建 / 恢复官方策略学习或复习组 |
| POST | `/api/answer` | 提交四选一 / 看答案 / 三级复习评级，推进服务端队列 |
| POST | `/api/favorite` | 切换收藏 |
| POST | `/api/familiar` | 标熟，并从当前学习 / 复习组移除 |
| GET | `/api/assist/word?index=` | 辅助学习词条（含官方释义/拆词/词根/近义/搭配/词形与选项） |
| GET | `/api/word/<id>` | 单词详情 |
| GET | `/api/search?q=` | 词典搜索 |
| GET | `/api/favorites` | 收藏列表 |
| POST | `/api/sync` | 上报词书学习百分比到官方 |
| GET | `/api/activity` | 最近 50 条学习活动 |
| POST | `/api/session/import` | 导入账号会话 |
| POST | `/api/session/reset` | 恢复官方访客会话 |
| POST | `/api/progress/reset` | 清空本地进度 |

## 6. PWA 与离线

- `manifest.webmanifest`：`display: standalone`、`start_url: /#/home`，含 192/512 图标与“继续学习 / 查词”快捷方式。
- `sw.js` 缓存 `/`、`/index.html`、`/styles.css`、`/app.js`、manifest 与图标。导航请求网络优先，离线时回退缓存的 `/`；静态资源缓存优先并后台更新。
- `/api/*` 不进入 service worker 缓存，保证本地服务返回的数据实时。
- 当前激活缓存名为 `bbdc-re-v4`。

## 7. 验证记录

- `python3 -m pytest -q` → `41 passed, 4 skipped`（4 项为需 `BBDC_LIVE=1` 的线上测试）；`BBDC_LIVE=1 python3 -m pytest -q` → `45 passed`
- Playwright 实测：
  - 官方复习流程（`work/pw/web_official_review.js`）：2 词新词组完整走完并进入提前复习；首词 `模糊` 后重插、次词 `认识` 记官方评级 A / 8 天（ability difficulty 93.27）；模式 1 错选后重插，再答对推进模式 2；模式 2 答对完成并记 C / 3 天；完成页 `2 / 2`，`pageerror` / console error 均为 0
  - 辅助学习（`work/pw/web_assist_flow.js`）：拼写错/对/提示、听音正确选择、拆词 `a·ban·don`、词族、近义词 `desert`、6 条官方搭配（含 `abandon a match / 中止比赛` 与固定短语 `abandon yourself to sth`）、易混词、下一词切换、词典详情辅助折叠区；全部通过，无页面错误
  - 手机辅助学习（`work/pw/web_assist_mobile.js`，390×844）：辅助学习页无横向溢出（scrollWidth=innerWidth=390），搭配列表正常，pageerror / console error 为 0
  - 原有短信弹层、访客首页、设置、手机 390×844 布局回归；无 pageerror / console error
  - service worker 缓存升级为 `bbdc-re-v8`
- 截图：

## 8. 范围说明

- 复习完成路径的组内状态机、A–E 评级、EF、按官方 difficulty 分段的首次/后续天数公式、重插位置与 `tooEasy()` 已按官方 VMP 实现的运行期 oracle 验证并落地（详见 [OFFICIAL_LEARNING_ENGINE.md](OFFICIAL_LEARNING_ENGINE.md)）。`firstALevelReviewDuration` 已确认是首次 A 的天数函数；`speedUpReviewDuration` 只在合成探针的 `process==0` 后续 A 分支出现，正常 process>0 路径使用 EF 公式。网页端已实现 `process==0` 分支（`max(EF 公式, speedUp(difficulty))`）和 0–300 整数 `speedUp` 分段表，不影响正常 `process>0` 学习/复习。
- 手机号短信发送与登录已实测成功完成一次真实登录；换绑、密码、微信 / QQ 登录未实现。
- 词书：HZBCET4 已内置全量 6,135 词、41 章节与全量 ZPK；其他超过 1,000 本官方目录词书首次选择时下载官方 ZIP、解密并缓存完整词表/章节，需要网络与 `sqlcipher` CLI。全局词典、近义、词根、词族、词形、易混与 111,569 词官方 difficulty 已内置。其他词书的新词在首次导入时由主机端 ZPK 解码器（MD5 词头密钥 + AES-256-CBC）按需下载解码官方 `.zpk`，补充官方例句/搭配/拼写变体/易混词/音标；HZBCET4 重叠词直接复用。单词与例句音频按需从官方 CDN 代理并缓存，离线/异常时回退浏览器语音合成。
- 学习进度同步：`POST /api/sync` 先拉取并合并 `bb/user-stat/process` 的远端 diff（按官方 `ut` 合并），再上传本地脏记录，最后上报 `bb/wordbook/learning`。同步状态、上次同步时间与错误写入本地设置并展示在首页/我的。
- 后端为本地 Flask 开发服务器；公网部署前需替换生产 WSGI 服务器并处理 HTTPS、访问控制与凭据存储。

### 多词书按需导入

- 官方目录中的任意词书都可以在「词书」页搜索并选择；`/api/book/select` 返回 `ok:true` 后，`state.selected_book`、`state.pack`、章节和后续学习会话全部切换到新词书。
- 首次选择非 HZBCET4 词书时，服务端在 `bbdc/bookpack.py` 中执行：
  1. 请求官方 ZIP：`https://static.beingfine.cn/dicts/v3/{code}/{version}/{url basename}.zip`。
  2. 解压出 SQLCipher 数据库，用 `PRAGMA key='arsenal iscool'; PRAGMA cipher_compatibility = 2;` 和 `sqlcipher_export` 转成临时明文 SQLite。
  3. 解析词表 `id,word,main_word,seq_book,seq_az,seq_freq,seq_rand,zpk` 及可选 `chapter(id,chapter_id,name,words)`。
  4. 用 `data/global/simple.db`、辅助 TSV 与 `difficulties.json` 补全词条；与 HZBCET4 同 `word_id` 的词复用 ZPK/difficulty/增强数据。
  5. 新词由 `bbdc/zpk.py` 并发下载官方 `https://static.beingfine.cn/r/<zpk>.zpk`，以词头小写 MD5 的 32 个 ASCII 字节为 AES-256-CBC key、`IscoolInitVector` 为 IV 解密，解析内层 protobuf JSON（例句/搭配/拼写变体/易混词），结果缓存到 `data/zpk_cache`。
  6. 将 pack 缓存到 `data/books_cache/<code>.json`（schema_version=2），下次选择直接加载。
- 验证：CET4GP 1,455 词（无章节）、GKSG2027 4,206 词（51 章）、切回 HZBCET4 6,135 词（41 章）；三个词书所有词均已有官方例句（CET4GP 1,455/1,455、GKSG2027 4,206/4,206）；新增验证 BSDGZ10 300 词（无章节、300/300 例句、153 个新词 ZPK 成功）；切换时本地进度按全局 `word_id` 迁移。
- 运行时依赖：本机 PATH 中的 `sqlcipher` 命令和访问官方静态 CDN 的网络；HZBCET4 已打包，不需要这些步骤。

### 官方音频

- 单词语音：`GET /api/audio/word/<word_id>?accent=US|UK`，转发官方 `https://audio.beingfine.cn/speeches/<accent>/<accent>-speech/<word>.mp3`，保留大小写/空格。
- 例句语音：`GET /api/audio/sentence/<word_id>?index=N`。每个词条保留官方 ZPK 的全部例句（`examples[]`，含 `text/zh/audio/source/fid/image`）；6,135 个词合计 104,591 条，其中 611 条为 `.m4a`，也支持 `/sentence/custom/...` 自定义例句音频路径。
- 例句详情/新词和复习答题详情显示「例句」区块：来源（如「权力的游戏」「疑犯追踪」）、官方原声播放按钮、`‹ 1 / 26 ›` 切换和「换一句」按钮；切换后自动播放该条原声。
- 后端 `bbdc/audio.py` 校验音频内容（ID3/MPEG/RIFF/OggS/MP4 ftyp），按扩展名缓存并在 `send_file` 中返回 `audio/mpeg` 或 `audio/mp4`；支持 Range/206 与 ETag。
- 前端 `speakWord`/`speakText`/自动发音和例句播放均优先走上述官方接口；CDN 返回非 200、网络失败或音频解码失败时才回退 SpeechSynthesis，并优先选择对应的英文系统语音。
- 设置页「发音口音」保存 `preferences.accent`（默认 US）。例句来源显示在 `example-source` 中，例如 abandon 的「权力的游戏」「疑犯追踪」「简·爱」等 26 条。
