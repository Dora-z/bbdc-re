# 不背单词 V3 接口协议（逆向还原）

## 1. 目标与结论

- APK：`不背单词.apk`
  - SHA-256：`f3b994c371248904584e885da67ea0054b3f640f26d9702d6d6387068d20befc`
  - package：`cn.com.langeasy.LangEasyLexis`
  - versionName：`5.11.8` / versionCode `375`
- 业务接口基址：`https://api.beingfine.cn`
- 主要协议版本：V3（路径前缀 `/v3/`），它同时承载 `bb/*`、`2/*` 等 `type`。
- 少数旧接口仍走 V1（例如 `/v1/news/unread/num`，带 `v1time`/`v1sign`），未纳入当前客户端的核心实现。
- 本仓库的 Python 实现已用**线上真实接口**验证：签名、AES 解密、词书目录、切换词书、学习计划、首页汇总、进度查询与进度上报均返回 `result_code=200`；接口目录中 20 条服务路径标记为 `live-verified`，另有 2 条短信登录路径标记为 `live-error-verified`（请求到达官方业务校验并返回 30002 / 30164）。

> **一句话公式**
>
> - 请求签名：`md5( base64( AES_CBC_PKCS7( 按 key 排序的 "k=v&..." , key=secret, iv="IscoolInitVector" ) ) )`
> - 响应解密：`AES_CBC_PKCS7_DECRYPT( base64_decode(data_body), key=secret, iv="IscoolInitVector" )`

## 2. 请求

### 2.1 URL 与 HTTP 方法

V3 的 `service` 是类似 `bb/user/wordbooks` 的字符串（末尾没有参数时也不带 `/v3/` 前缀）。

```
GET  https://api.beingfine.cn/v3/{service}/{unix_ms}?{form_urlencoded_params}
POST https://api.beingfine.cn/v3/{service}/{unix_ms}
     Content-Type: application/x-www-form-urlencoded
     body = form_urlencoded_params
```

`{unix_ms}` 是请求时刻的毫秒时间戳。GET 的所有参数（含 `sign`）放在 query；POST 的所有参数放在 body。官方实现使用 `URLEncoder.encode(value, "UTF-8")`（空格→`+`）。

固定请求头（OkHttp 客户端）：

```
Referer: https://app.bbdc.cn
User-Agent: okhttp/4.12.0 bbdc/5.11.8
Accept-Encoding: gzip
```

### 2.2 公共参数

`CoolHttpClientV3.requestParams()` 为所有 V3 请求注入以下参数：

| 字段 | 示例/来源 | 说明 |
|---|---|---|
| `type` | `bb/user/wordbooks` | 即上面的 `service` |
| `app_id` | `600000001` | 不背单词 |
| `udid` | 24 字符设备标识 | 客户端生成并持久化 |
| `umid` | `ai...` | 客户端/统计设备标识 |
| `version` | `5.11.8` | versionName |
| `user_id` | 真实用户 id 或 `9999` | 访客固定为 `9999` |
| `channel` | `Baidu` | manifest/渠道，APK 为 Baidu |
| `device` | `SecurityUtils.apiParameterEncode(DeviceInfo)` | 设备指纹编码串 |
| `timestamp` | 毫秒 | 与路径时间戳同量级 |
| `timezone` | `480` | 东八区分钟偏移 |
| `pad` | `0` | 平板标识 |
| `token` | 会话 token | 访客模式为固定 guest token |
| `sign` | 32 位 hex | 见 2.3 |

`CoolHttpClientV3.appendLexiBookParams()` 还可在部分词书/学习接口追加 `mainbook`、`newword`、`matebook` 等参数。

### 2.3 签名（已用 native oracle 验证）

反编译后在 `WDTransAction.generateSign(Map, String)` 上是 native 方法，因此用预加载探针在 App 进程里直接调用了：

- `WDTransAction.getContent(Map)`：返回按 key 升序排序后、用 `&` 连接的 `key=value` 原值串（不带 `sign`）。
- `WDTransAction.generateSign(Map, secret)`：输出 32 位小写 hex。

测试向量（`tests/fixtures/sign_vector.json`）确认了：

```
content = "a=1&b=2&timestamp=123"
secret  = <32-byte session secret>
sign    = md5( base64( AES-256-CBC-PKCS7(content, key=secret, iv=IscoolInitVector) ) )
```

实现要点：

1. 去掉 `sign` 字段。
2. 将所有 `key`/`value` 转字符串，按 `key` 字典序排序。
3. 用 `&` 拼接 `key=value`（原值，不做 URL 编码；URL 编码只发生在传输层）。
4. 用 session secret 的 UTF-8 32 字节作为 AES-256 密钥，IV 为固定 `IscoolInitVector`，PKCS7 padding，CBC 加密。
5. 密文 Base64，再取 MD5 小写 hex。

Python 实现：

```python
from bbdc.protocol import generate_sign, sign_content
content = sign_content(params)
params["sign"] = generate_sign(params, session.secret)
```

> 常见误区：签名不是 `md5(content + secret)`，也不是 HMAC；签名内容先经过 AES，再对 Base64 密文做 MD5。

### 2.4 响应

所有接口返回 JSON 信封：

```json
{
  "result_code": 200,
  "data_kind": "dk",
  "data_version": "dv",
  "data_body": "<base64 ciphertext or JSON string/object>",
  "data_encrypted": 1,
  "v3_security": {"guest": 1, "token": "...", "secret": "..."},
  "v3_security_overwrite": 0,
  "error_body": {"user_msg": "...", "dev_info": "..."}
}
```

处理规则（与 `CoolHttpResponse` 对齐）：

1. `result_code != 200`：读取 `error_body.user_msg` / `error_body.dev_info` / `error_body.info`，不把响应当作成功。
2. `v3_security_overwrite == 1` 且带有 `v3_security`：先把其中的 `token`、`secret` 写回会话，再解密。
3. 解密密钥优先级：响应 `v3_security.secret` → 当前会话 secret。
4. `data_encrypted == 0`：`data_body` 可能是 JSON 字符串（需要 `json.loads`），也可能是空串或对象。
5. `data_encrypted == 1`：Base64 解码后 AES-256-CBC-PKCS7 解密，密钥为 secret 的 UTF-8 32 字节，IV=`IscoolInitVector`，明文为 JSON。

### 2.5 访客会话

APK 中 `CoolHttpClientV3` 硬编码了固定 guest token 与 guest secret；官方客户端在访客模式下发送 `user_id=9999`。客户端抓包和多次响应表明：本版本内所有 guest 响应的 `v3_security.token` / `v3_security.secret` 都是同一对值，且请求里的 `token` 与响应 `token` 一致。

真实 guest 凭据不包含在公开仓库中；请复制 [config/guest.official.json.example](../config/guest.official.json.example) 为本地 `config/guest.official.json`，填入自己的官方访客凭据后，用于免登录复现词书目录、词书选择和进度上报。

## 3. 已验证的接口

### 3.1 词书目录 `GET /v3/3/bb/wordbooks/for-guest/{ts}`

参数只需公共参数（`type=3/bb/wordbooks/for-guest`）。响应 `data_encrypted=0`，`data_body` 是 JSON 字符串。解析后：

```json
{
  "tabs": [
    {"lvl1Tag": {"id": 1, "name": "大学"}, "lvl2Tags": [
      {"id": 100, "name": "四级", "bookCount": 11, "codeList": ["HZBCET4", "..."]}
    ]}
  ],
  "books": [
    {"id": 843, "code": "HZBCET4", "name": "英语四级 你还在背单词吗（新版）",
     "desc": "...", "count": 6135, "cover": "/dicts/v3/img_....png",
     "url": "/dicts/v3/LangEasyLexisV3_HZBCET4.db", "version": 3, "bookVersion": 3,
     "sortBy": "seq_book", "exam": "CET4", "src": 0, "opt": 1}
  ],
  "last_update_time": "2026-12-20 03:44:31"
}
```

客户端 `BBDCClient.get_guest_wordbooks()` 直接返回该结构。仓库的 `data/catalog.json` 是此接口快照，含 1040 本书、7 个一级分类。

### 3.2 查询单本词书 `GET /v3/bb/wordbook/{ts}?book_code=...`

参数：`type=bb/wordbook`、`book_code`。来自 `LexisBooks.getBookByBookCode()` 的可读调用代码；本客户端提供 `client.get_wordbook(code)`，已对 `HZBCET4` 实测返回 `result_code=200`。

### 3.3 选择/同步当前词书 `POST /v3/bb/user/wordbooks/{ts}`

form 参数：

| 参数 | 示例 | 说明 |
|---|---|---|
| `book_code` | `HZBCET4` | 词书 code |
| `book_version` | `3` | 目录中的 `version` |
| `newword` | `0` | 是否附加“单词本”；`0/1` |
| 可选 `chapter_ids` | `[1,2]` | 按章节 id 选择 |
| 可选 `chapter_nos` | `[3]` | 按章节序号选择 |
| 可选 `opt_time` | `2026-12-20 03:00:00` | 本地变更时间 |
| 可选 `book_code2/book_version2` | — | 附加书 |

抓包请求包含 `book_version=3&newword=0&...&book_code=HZBCET4`。成功返回加密的 `{}`。本客户端 `BBDCClient.select_wordbook(book)` 已实测成功。

### 3.4 学习计划 `GET /v3/bb/studyplan/{ts}`

参数：公共参数 + `mainbook_id`（例如 HZBCET4 为 `843`）+ `mainbook_type`（例如 `0`）。缺这两个业务参数时线上返回 `30001 参数错误`。解密后：

```json
{"studyplan": {
  "mainbook_type": 0, "mainbook_id": 843, "mainbook_chapter_nos": null,
  "mainbook_daily_learn": 20, "matebook_id": null, "matebook_daily_learn": null,
  "newword": 0, "studymode": 1
}}
```

### 3.5 上报词书学习进度 `POST /v3/bb/wordbook/learning/{ts}`

来自 `LexisBooks.upLoadLearnProcess()`（可读 Java 源码）：

- 表单参数 `stat`：`List<LibBookProcess>` 的 JSON 数组字符串（Gson 风格，无多余空格）。
- `LibBookProcess` 字段：`code`（词书 code）、`pct_real`、`pct_threshold`、`src`、`ts`。

本客户端以 `[{"code":"HZBCET4","pct_real":56,"pct_threshold":10000,"src":0,"ts":...}]` 实测返回 `result_code=200`。官方客户端还用阈值比较决定是否上传（`pct_real` 单位是万分比）；官方设备的 `LibBookProcess.ts` 是 13 位毫秒时间戳，本客户端同步时使用毫秒。

### 3.6 其他可读/已抓包接口

| service | 方法 | 参数 | 说明 |
|---|---|---|---|
| `2/app-configs` | GET | 公共参数 | 应用配置（加密）；响应为复杂的业务 JSON |
| `bb/achievement-page/config` | GET | 公共参数 | 完成学习后的激励文案，含 `update_time` |
| `bb/share-study/article` | GET | 公共参数 | 分享学习文章 |
| `bb/wordbook/upgrades` | GET | `books=code,version;code,version`（分号分隔） | 词书更新检查；已实测 |
| `bb/user/remove-wordbook` | POST | `book_code`, `del_from` | 删除用户词书 |
| `bb/wordbook/search-logs` | POST | `logs`（SearchLog JSON 数组） | 词书搜索日志；已实测 |
| `bb/user-stat/process/lt/by-word-ids` | GET | `word_ids`（逗号分隔） | 按词 id 获取学习进度；本客户端以 `word_ids=1,2` 实测成功 |
| `bb/user-stat/note/report` | POST | `last_sync_time`, `stat` | 笔记同步；返回 diff/sync_time，已实测 |
| `bb/user-stat/sushua-process` | POST | `last_sync_time`, `stat` | 速刷进度同步；返回 diff/sync_time，已实测 |
| `bb/wallpapers/update` | GET | 依源码 | 壁纸更新 |
| `bb/wallpapers/by-ids` | GET | 依源码 | 按 ids 取壁纸 |
| `report/webview/action` | POST | 依源码 | WebView 行为上报 |
| `14-years-old/report` | POST | `under_14years_old` | 未成年人模式上报（抓包） |
| `bb/dashboard` | GET | 公共参数（可带 mainbook 参数） | 学习时长、签到、日历汇总；本客户端实测成功 |

### 3.7 学习同步接口族（已实测）

这一组接口都使用 V3 POST + 公共参数。除特别说明外，参数放在 form body；`stat` 是 JSON 字符串（不是 JSON object 的表单嵌套）。空数组是最小可验证请求。

| service | 参数 | 返回结构 / 说明 |
|---|---|---|
| `bb/user-stat/review-task` | `stat` = `ReviewTaskInfo` 数组 JSON | 返回 `{}`。元素字段：`date`、`today`、`delay`、`review_task`、`time`、`today_currentBook`、`delay_currentBook` |
| `bb/user-stat/new-words` | `stat` = 数组 JSON，`last_sync_time` | 返回 `{diff, sync_time, updated_zpks}`；`diff` 元素含 `ui/wi/wd/oc/zu/ut` |
| `bb/user-stat/process` | `stat` = 紧凑 `BBWordProcess` 数组 JSON，`last_sync_time` | 返回 `{diff, sync_time}`；已实测字段：`wd` 单词、`wi` word_id、`cf` cFail、`st` state、`pr` process、`ef` EF、`du` duration、`rd` review_date、`zu` ZPK 名、`tp` total_process、`lt` learned_time、`ut` updatetime、`rh/dh/ah` 历史串、`bt/bi/ft` 书类型/书 id/学习特征；同步合并以 `ut` 为时间依据 |
| `bb/user-stat/process-history2` | `stat` = 数组 JSON | 返回 `{}` |
| `bb/user-stat/wordlist` | `stat` = 数组 JSON，`last_sync_time` | 返回 `{diff: {books, words}, sync_time}` |
| `bb/user-stat/note/report` | `stat` = 数组 JSON，`last_sync_time` | 返回 `{diff, sync_time}` |
| `bb/user-stat/sushua-process` | `stat` = 数组 JSON，`last_sync_time` | 返回 `{diff, sync_time}` |
| `bb/user-stat/learn-duration` | `stat` = JSON（空数组可） | 返回 `{today, total}`，每项含 `amount/duration/durationInSec` |
| `2/bb/user-stat/study` | `stat` = 数组 JSON | 返回 `{}` |
| `bb/user-stat/playback-duration` | `datas` = 播放记录数组 JSON | 返回 `{info: {goal, signin, signinToday, totalDays, continuousDays, duration, totalDuration}}`；元素含 `episode_id/begin_time/end_time/timezone/type/duration` |
| `bb/wordbook/search-logs` | `logs` = `SearchLog` 数组 JSON | 返回 `{}`；元素字段 `keyword/result/scene` |
| `bb/wordbook/upgrades` | GET，`books=code,version;code,version` | 返回 `{upgrades: [...]}` |

> 同步接口在高频连续调用时可能返回 `30145 数据同步中` / `30178 不背播放时长同步中` / `30181 数据同步中`。客户端应等待上一次同步完成或做退避重试。空 `stat` 请求用于验证签名、方法、参数名与响应结构；正式上传时应传入完整记录数组。

完整的 144 条服务路径见 [API_CATALOG.md](API_CATALOG.md)。

### 3.8 手机号验证码登录（抓包 + 本机实测到业务校验）

官方 5.11.8 的短信登录流程由 `SmsActivity` → `PhoneLoginService` 实现；相关 Java 方法体被 VMP 虚拟化，下面字段来自官方客户端抓包，并在本客户端用纯 Python 签名重放实测。

#### 发送登录验证码

```
POST /v3/2/sms/send/by-login/{unix_ms}
Content-Type: application/x-www-form-urlencoded

app_id=600000001&channel=Baidu&device=...&pad=0&phone_number=...&sign=...&timestamp=...&timezone=480&token=<guest>&type=2/sms/send/by-login&udid=...&umid=...&version=5.11.8
```

- 必填业务参数：`phone_number`（11 位手机号）。
- **省略 `user_id`**（与同目录其他 V3 请求不同）；带当前 guest token。
- 本机以测试号 `10000000000` 调用，官方返回 `result_code=30002`、`error_body.user_msg=操作过于频繁，请稍后再试`。这说明签名、参数名、方法已通过服务端校验并进入短信频控业务。
- `SmsActivity` 常量提示：`30146` 验证码相同、`30164` 验证码过期、`30148` 已绑定、`30002` 不可用/限频、`30165` 验证码错误。

#### 短信验证码登录

```
POST /v3/2/login/by-sms/{unix_ms}
Content-Type: application/x-www-form-urlencoded

app_id=600000001&channel=Baidu&device=...&pad=0&phone_number=...&sign=...&sms_code=...&timestamp=...&timezone=480&token=<guest>&type=2/login/by-sms&udid=...&umid=...&user_id=0&version=5.11.8
```

- 业务参数：`phone_number`、`sms_code`（6 位）。
- **`user_id=0`**，仍带 guest token 与会话 secret 签名。
- 错误验证码（测试号 + `000000`）返回 `30164 验证码错误或已失效`。
- 成功时预期：
  - 或响应 `v3_security_overwrite=1` 下发新的 `token/secret`；
  - 或解密后的 `data_body` 中含新账号信息与 `user_token/user_secret/user_id`。
- 本客户端 `BBDCClient._apply_login_session()` 会解析扁平结构、嵌套 `user/auth/data` 结构以及 `v3_security_overwrite` 轮换，并拒绝仅重复未变化 guest 凭据的伪成功；但**尚无有效验证码，成功响应体实际字段未在线取得**。

### 3.9 官方学习引擎参数（运行期 JNI 反射）

通过 `LD_PRELOAD` 原生探针对运行中的官方 APK 调用 `LearnUtils` / `SuperMemoryInMemoryImp` 静态方法并读取 `LearnStrategy` 字段，得到以下值：

| 探测项 | 结果 |
|---|---|
| `createLearnConfigByType(0..6)` | `level1_size=3`、`level2_size=3`、`level3_size=4`、`level4_size=2147483647`、`maxLevel=3` |
| 学习组大小 `getAllLearnStrategy(false)` | `10 / 15 / 20 / 40 / 100` |
| 复习组大小 `getAllLearnStrategy(true)` | `5 / 10 / 15 / 20` |
| 默认学习策略 `getSettingLearnStrategy(false, false)` | `1` → 20 词/组 |
| 默认复习策略 `getSettingLearnStrategy(true, false)` | `3` → 10 词/组 |
| `getReviewDateStrategy()` | `0`（全部次日复习）；`1` 为“仅错过的单词次日复习” |
| `isReviewLearnByGroup()` / `isReviewDateNextDay()` | `true` / `true` |
| `getLearnChoiceType()` | `0`（CHOICE_TYPE_V1） |
| `defaultRatingLevel()` / `defaultTestMode()` | `0` / `0`（EN→CH） |
| `isSpellSplitEnabled()` / `isWordSplitMemory()` / `isSpellEnKeyboardLocked()` | `true` / `true` / `true` |
| `getStaticLearnModelStr()` | `丰富` |
| `getAssistTabOrderStr()` | `词组搭配 - 特殊变形 - 派生词 - 词根词缀 - 笔记 - 近义` |
| 单词难度示例 `getWordDifficulty()` | `abandon=90.71`、`space=88.38`、`spacious=67.43`、`the=97.98` |

`BBWordProcess` 状态常量（来自可读的 bean 类）：

- `PROCESS_STATE_*`：RE_LEARN=0、TO_LEARN=1、LEARNING=2、TO_REVIEW=3、REVIEWING=4、SPELLING=8、FINISH=9。
- `ANSWER_RIGHT=1`、`ANSWER_DIM=2`、`ANSWER_WRONG=3`。
- `BBCoreEngine.RESULT_ANSWER_*`：UNDO=0、KNOW=1、UNKNOWN=2、DIM=3、DELETE=4、CANCEL_DELETE=5。
- `SuperMemoryInMemoryImp` 常量：`HLR_DURATION=55`、`MAX_DURATION=90`、`REVIEW_FAIL_INSERT_POS=10`、`REVIEW_PASS_INSERT_POS=15`；`RATING_LEVEL_0..F` 共 7 级。

当前网页客户端使用这份探测结果实现了 4 个活动层（level0..3）的 Leitner 队列、队列阈值 3/3/4、`maxLevel=3`、第 1 层起步与三级复习评级；队列选择优先级、层2/3 溢出优先、层1 补位和答错回第 1 层均按官方运行期探针实现（见 [OFFICIAL_LEARNING_ENGINE.md](OFFICIAL_LEARNING_ENGINE.md) §3）。`efactor` 更新与复习天数阶梯是兼容实现，并非官方 VMP 方法体的完整反编译。


## 4. 错误码与判错

从 `CoolHttpClientV3`、`CoolHttpResponse` 和实际请求可确认：

| code | 含义/处理 |
|---|---|
| `200` | 成功 |
| `10003` | 接口错误（客户端自造的 `SERVICE_ERROR`） |
| `10004` | 网络错误（客户端自造） |
| `30001` | 参数错误（例如 `bb/studyplan` 缺少 `mainbook_id` / `mainbook_type`） |
| `30101` | 时间/参数错误（错误信息提示检查系统时间）；`CoolHttpClientV3` 会显示 error_message |
| `30102`、`30104` | 账号登录过期，客户端清除登录态并重新登录 |
| `30000` | 业务参数错误（例如 `bb/user-stat/new-words` 缺少 `stat` / `last_sync_time` 时） |
| `30103` | access_denied（签名、时间窗或凭证校验失败；实测过期重放会得到该码） |
| `30137` | 同步失败（`bb/user-stat/review-task` 缺少 `stat` 时）；补齐 `stat` 后返回 200 |
| `30108`、`30109` | 账号已注销/已清空 |
| `30145` / `30178` / `30181` | 对应的同步任务正在进行，退避后重试 |
| `30175` | 账号不合法状态 |
| `30176` | 付费词书退款导致失效 |

> 服务端会校验时间窗；官方抓到的请求必须在有效期内重放，否则即使签名原文正确也会返回 30103/30101。因此本客户端每次重新生成 `timestamp` 与路径时间戳并重新签名。

## 5. 登录、鉴权与账号态

- 客户端把 `token` 存在 `sysData` 共享首选项的 `user_token`，`secret` 存在 `user_secret`；`user_id` 来自 `UserInfoBean.id`。
- `CoolHttpClientV3.requestParamsWithToken()` 在 `UserPreferences.isUserGuestOrEmpty()` 为真时改用固定 guest token。
- 短信登录已动态验证到官方业务校验：`2/sms/send/by-login`（30002 限频）、`2/login/by-sms`（30164 验证码错误）；字段与签名形状见 §3.8。客户端网页登录页已接入这两条接口，成功后保存新 `token/secret/user_id`。
- 仍缺一次有效验证码的成功样本：响应体成功字段由多形态解析器处理并做单元测试，但成功路径未在线确认。
- 其他登录路由从 DEX 字符串池恢复：`2/login/by-account`、`2/login/by-sns`、`2/login/by-umeng`、`login/verification`、账号绑定/换绑手机号等；这些仍只完成路径编目，客户端提供“导入官方账号会话”作为手动备用入口。
- 本客户端没有内置微信 / QQ / 一键登录 SDK，也没有内置支付；这些路由已列在接口目录中。

## 6. V1 旧接口与静态资源

- 抓包中能看到 `/v1/news/unread/num` 使用 `user_id、timezone、channel、udid、v1time、v1sign、app_id、version、device`，密文体量很短。V1 的 `v1sign` 与 V3 不同，`CoolHttpClient` 是旧实现；本项目核心客户端不依赖 V1。
- 词书内容通过静态资源接口下发加密词书数据库。官方 App 在选中词书后把下载库以词书 code 作为 schema ATTACH 到 `LangEasyLexis.db`；通过官方 `BBWordProcessDao.getBookWordList`/附加库导出 HZBCET4 的 6,135 个唯一词及 `chapter` 表 41 个章节（6,141 个词位）。本客户端已内置 HZBCET4，并支持其他词书按需下载、解密、导入完整词表/章节。

## 7. 快速复现

```bash
cd bbdc-re
python3 -m pip install -r requirements.txt
python3 -m pytest -q                   # 协议/调度单元测试
BBDC_LIVE=1 python3 -m pytest -q       # 另加线上访客词书测试
python3 -m bbdc.cli books --limit 20
python3 ../work/scripts/decrypt_capture.py  # 可选：对旧抓包做离线解密（脚本在 work/scripts）
```

（启动本地界面：`./run_server.sh`，打开 `http://127.0.0.1:8765`）


### 官方音频接口（已实测）

- 官方 App 的 `LexisFileSystem.wordUsSpeechMp3Url` / `wordUkSpeechMp3Url` 返回单词语音地址：
  `https://audio.beingfine.cn/speeches/US/US-speech/<word>.mp3`（英音把 US 换为 UK）。文件名保留原始大小写，空格 URL 编码为 `%20`；`abandon`、`Sunday`、`ice cream` 等已实测 200/audio/mpeg。
- ZPK 例句对象含 `u` 字段，如 `/sentence/audio/6395260592326689.mp3`，拼接 `https://audio.beingfine.cn` 可直接下载；例如 abandon 的例句音频为 28KB MP3。
- `CDNManager.getBaseAudioUrl()` 返回 `http://audio.beingfine.cn`，`getBaseStaticUrl()` 返回 `http://static.beingfine.cn`；实际播放可用 HTTPS。
- 本客户端的 `/api/audio/word/<id>` 与 `/api/audio/sentence/<id>?index=N` 为本地代理，缓存到 `data/audio_cache`；例句序号来自 ZPK 的完整 `examples[]` 列表，支持 `.mp3`/`.m4a` 与 `/sentence/custom/` 路径。官方音频不需要账号 token，但需带普通 User-Agent（缺少 UA 的静态/音频请求可能返回 403）。


### 词书 ZIP 与 SQLCipher 解密（已实测）

- 词书下载路径：`https://static.beingfine.cn/dicts/v3/{code}/{version}/{basename(book.url)}.zip`，例如 `CET4GP/27/LangEasyLexisV3_CET4GP.db.zip`、`HZBCET4/3/<secret>.zip`、`GKSG2027/3/LangEasyLexisV3_GKSG2027.db.zip`。
- ZIP 中是一个加密 `.db` 文件；运行期 hook 捕获官方先设置 `PRAGMA cipher_default_compatibility = 2`。在本机 SQLCipher CLI 中使用以下步骤可导出明文库：
  ```sql
  PRAGMA key='arsenal iscool';
  PRAGMA cipher_compatibility = 2;
  ATTACH DATABASE '<plaintext.db>' AS plaintext KEY '';
  SELECT sqlcipher_export('plaintext');
  DETACH DATABASE plaintext;
  ```
  其中 `arsenal iscool` 是 `EncryptDB.getSqliteEncryptKey()` / 主库 key，兼容模式参数是关键；仅用默认 SQLCipher 4 会报 `file is not a database`。
- 已成功解出 HZBCET4（6,135 词、41 章）、CET4GP（1,455 词、无 chapter 表）、GKSG2027（4,206 词、51 章）的词表；词表列固定为 `id,word,main_word,seq_book,seq_az,seq_freq,seq_rand,zpk`，`chapter` 列为 `id,chapter_id,name,words`（`words` 是逗号分隔的 word id，部分词书没有 chapter 表）。
- 全量官方 `t_dict_simple` 有 111,569 行；`LearnUtils.getWordDifficulty` 已通过 oracle `batchdiff` 对全部 111,569 个词采样，结果保存在 `data/global/difficulties.json`。


### .zpk 资源格式与主机端解码（已实测）

- 下载：`https://static.beingfine.cn/r/{zpk_name}.zpk`（需要普通 User-Agent；文件名如 `0_85069_141_1786645884`）。
- 外层是一个 protobuf，field 1（wire type 2）是 AES-256-CBC 密文；密文长度是 16 的倍数，PKCS#7 填充。
- 解密参数：
  - key = `md5(word).hexdigest()` 的 32 个 ASCII 字节（例如 `space` 的 key 是其 MD5 hex；注意不是把该 hex 再解成 16 字节）。
  - IV = `Secrets.getAESInitVector()` = `IscoolInitVector`。
  - 算法 = AES-256-CBC。运行期 hook `libcrypto.so` 的 `EVP_CipherInit_ex` 确认 AES key（直接读取到的 32 字节就是 MD5 hex ASCII）和 IV。
- 内层 protobuf：
  - field 1 = UTF-8 JSON，键包括 `meta,word,us_pron,uk_pron,spell,confuse,confuse_exps,confuse_v2,interpret,interpret_v2,phrase,example,exam_sentences`。
  - field 2 = 内嵌音频（ID3/MP3 字节，可忽略）。
- `example` 字段本身是 JSON 字符串，结构 `data[].g[].s[]`，其中 `e/c/u/b/fid/i` 分别对应例句/译文/例句音频路径/来源/fid/剧照。一个词的 `data[].g[].s[]` 可能有多条（HZBCET4 合计 104,591 条），客户端按原顺序保留为 `examples[]` 并支持切换；`u` 可能是 `/sentence/audio/...` 或 `/sentence/custom/...`，扩展名可能是 `.mp3` 或 `.m4a`。
- `phrase` 是数组，元素 `{t,p}`；`t==2` 映射为搭配（collocation），其余为短语（phrase）；`p[].en/cn/exams/oid/pid` 对应客户端 `phrases` 字段。
- 本客户端 `bbdc/zpk.py` 使用以上参数在主机端解码，不需要 Android/官方 App；已对 HZBCET4 全部 6,135 个 ZPK 与官方 `convert2WordBaseInfo` 导出逐项对照：`example` 全等 6,135/6,135、`phrase` 组结构 6,135/6,135、`spell` 全等 6,135/6,135。
