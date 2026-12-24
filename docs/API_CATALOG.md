# 接口目录（不背单词 5.11.8）
本目录把 **APK DEX 字符串池中可恢复的全部服务路径** 与 **官方客户端实抓流量** 合并。安卓包使用了爱加密 VMP/方法虚拟化：许多方法的 Java 代码已被抽成 native，因此路径可以恢复，但并非每个接口的字段都已确认。状态图例：
| 状态 | 含义 |
|---|---|
| `live-verified` | 本项目的纯 Python 协议实现已与线上接口互通（签名、解密均验证） |
| `live-error-verified` | 本机对线上实测到达业务错误校验（如短信限频 30002 / 验证码错误 30164）；成功路径尚未取得 |
| `source-read` | 方法体未被虚拟化，方法、参数从反编译源码直接读取 |
| `captured` | 官方客户端流量中观察到该请求 |
| `captured-error` | 流量中出现过，但该次请求返回错误（例如缺少参数/时间戳过期） |
| `enumerated` | 仅从 DEX 字符串池恢复路径，方法/参数仍需 VMP 分析或动态确认 |
共 **144** 条服务路径。机器可读版本见 [API_ENDPOINTS.json](API_ENDPOINTS.json)。
## 实抓 / 实测的 V3 调用
| 方法 | service type | result_code | data_encrypted | 已解密业务体 |
|---|---|---|---|---|
| GET | `bb/dashboard` | 30101 | 0 | 否 |
| GET | `bb/achievement-page/config` | 200 | 1 | 是 |
| GET | `2/app-configs` | 200 | 1 | 是 |
| GET | `3/bb/wordbooks/for-guest` | 200 | 0 | 是 |
| POST | `bb/user/wordbooks` | 200 | 1 | 否 |
| GET | `bb/studyplan` | 200 | 1 | 是 |
| POST | `14-years-old/report` | 200 | 0 | 否 |
| GET | `bb/share-study/article` | 200 | 1 | 是 |

> 说明：`bb/wordbook/learning` 不在原始抓包中，但用本客户端对 `https://api.beingfine.cn` 实测 `result_code=200`；详见 [PROTOCOL.md](PROTOCOL.md)。

## 主业务（bb/*）

词书、学习计划、词条内容、进度、复习、壁纸、PDF、奖励与同步。

| 服务路径（service type） | 方法 | 状态 | 说明 |
|---|---|---|---|
| `bb/achievement-page/config` | GET | `live-verified` | 学习完成页激励文案时间戳与文案列表。 |
| `bb/bbxt/articles` | GET/POST? | `enumerated` | DEX 字符串池中的服务路径；VMP 方法体未完全还原，方法/参数待确认。 |
| `bb/bbxt/showcases` | GET/POST? | `enumerated` | DEX 字符串池中的服务路径；VMP 方法体未完全还原，方法/参数待确认。 |
| `bb/bbxt/videos` | GET/POST? | `enumerated` | DEX 字符串池中的服务路径；VMP 方法体未完全还原，方法/参数待确认。 |
| `bb/classroom/cp/list` | GET/POST? | `enumerated` | DEX 字符串池中的服务路径；VMP 方法体未完全还原，方法/参数待确认。 |
| `bb/content/error` | GET/POST? | `enumerated` | DEX 字符串池中的服务路径；VMP 方法体未完全还原，方法/参数待确认。 |
| `bb/d-wallpapers/volume-log` | GET/POST? | `enumerated` | DEX 字符串池中的服务路径；VMP 方法体未完全还原，方法/参数待确认。 |
| `bb/dashboard` | GET | `live-verified` | 首页汇总数据（学习时长、签到、日历）；带签名访客请求已实测成功。 |
| `bb/dcj/device/check-feature` | GET/POST? | `enumerated` | DEX 字符串池中的服务路径；VMP 方法体未完全还原，方法/参数待确认。 |
| `bb/dcj/device/delete` | GET/POST? | `enumerated` | DEX 字符串池中的服务路径；VMP 方法体未完全还原，方法/参数待确认。 |
| `bb/dcj/device/parse-qrcode` | GET/POST? | `enumerated` | DEX 字符串池中的服务路径；VMP 方法体未完全还原，方法/参数待确认。 |
| `bb/dcj/device/update` | GET/POST? | `enumerated` | DEX 字符串池中的服务路径；VMP 方法体未完全还原，方法/参数待确认。 |
| `bb/dcj/devices` | GET/POST? | `enumerated` | DEX 字符串池中的服务路径；VMP 方法体未完全还原，方法/参数待确认。 |
| `bb/dcj/studyplan/add` | GET/POST? | `enumerated` | DEX 字符串池中的服务路径；VMP 方法体未完全还原，方法/参数待确认。 |
| `bb/dcj/studyplan/check-resource` | GET/POST? | `enumerated` | DEX 字符串池中的服务路径；VMP 方法体未完全还原，方法/参数待确认。 |
| `bb/dcj/studyplan/del` | GET/POST? | `enumerated` | DEX 字符串池中的服务路径；VMP 方法体未完全还原，方法/参数待确认。 |
| `bb/dcj/studyplan/plans` | GET/POST? | `enumerated` | DEX 字符串池中的服务路径；VMP 方法体未完全还原，方法/参数待确认。 |
| `bb/dcj/studyplan/update` | GET/POST? | `enumerated` | DEX 字符串池中的服务路径；VMP 方法体未完全还原，方法/参数待确认。 |
| `bb/dict-panel` | GET/POST? | `enumerated` | 词典面板配置。 |
| `bb/enable-3.5feature-exams` | GET/POST? | `enumerated` | DEX 字符串池中的服务路径；VMP 方法体未完全还原，方法/参数待确认。 |
| `bb/matched-wordbooks` | GET/POST? | `enumerated` | DEX 字符串池中的服务路径；VMP 方法体未完全还原，方法/参数待确认。 |
| `bb/notify/push-logs` | GET/POST? | `enumerated` | DEX 字符串池中的服务路径；VMP 方法体未完全还原，方法/参数待确认。 |
| `bb/notify/schedule` | GET/POST? | `enumerated` | DEX 字符串池中的服务路径；VMP 方法体未完全还原，方法/参数待确认。 |
| `bb/notify/text/update` | GET/POST? | `enumerated` | DEX 字符串池中的服务路径；VMP 方法体未完全还原，方法/参数待确认。 |
| `bb/notify/v5911log` | GET/POST? | `enumerated` | DEX 字符串池中的服务路径；VMP 方法体未完全还原，方法/参数待确认。 |
| `bb/pdf/generate` | GET/POST? | `enumerated` | DEX 字符串池中的服务路径；VMP 方法体未完全还原，方法/参数待确认。 |
| `bb/pdf/generate/index` | GET/POST? | `enumerated` | DEX 字符串池中的服务路径；VMP 方法体未完全还原，方法/参数待确认。 |
| `bb/pdf/history` | GET/POST? | `enumerated` | DEX 字符串池中的服务路径；VMP 方法体未完全还原，方法/参数待确认。 |
| `bb/pdf/history/by-ids` | GET/POST? | `enumerated` | DEX 字符串池中的服务路径；VMP 方法体未完全还原，方法/参数待确认。 |
| `bb/pdf/regenerate` | GET/POST? | `enumerated` | DEX 字符串池中的服务路径；VMP 方法体未完全还原，方法/参数待确认。 |
| `bb/process/reset-logs` | GET/POST? | `enumerated` | DEX 字符串池中的服务路径；VMP 方法体未完全还原，方法/参数待确认。 |
| `bb/rec/by-finish-review` | GET/POST? | `enumerated` | DEX 字符串池中的服务路径；VMP 方法体未完全还原，方法/参数待确认。 |
| `bb/recommend-wordbook` | GET/POST? | `enumerated` | DEX 字符串池中的服务路径；VMP 方法体未完全还原，方法/参数待确认。 |
| `bb/reward/by-review` | GET/POST? | `enumerated` | DEX 字符串池中的服务路径；VMP 方法体未完全还原，方法/参数待确认。 |
| `bb/reward/by-share` | GET/POST? | `enumerated` | DEX 字符串池中的服务路径；VMP 方法体未完全还原，方法/参数待确认。 |
| `bb/reward/by-sign-in` | GET/POST? | `enumerated` | DEX 字符串池中的服务路径；VMP 方法体未完全还原，方法/参数待确认。 |
| `bb/reward/by-spell` | GET/POST? | `enumerated` | DEX 字符串池中的服务路径；VMP 方法体未完全还原，方法/参数待确认。 |
| `bb/reward/by-study` | GET/POST? | `enumerated` | DEX 字符串池中的服务路径；VMP 方法体未完全还原，方法/参数待确认。 |
| `bb/share-study/article` | GET | `captured` | 分享学习文章内容（学习页进入时会预取）。 |
| `bb/studyplan` | GET | `live-verified` | 当前学习计划：主词书 id、每日新词数、学习模式等。 |
| `bb/studyplan/finish-daily` | POST | `enumerated` | 完成当日学习计划。 |
| `bb/studyplan/update` | POST | `enumerated` | 更新学习计划。 |
| `bb/sushua/group` | GET/POST? | `enumerated` | DEX 字符串池中的服务路径；VMP 方法体未完全还原，方法/参数待确认。 |
| `bb/sushua/progress` | GET/POST? | `enumerated` | DEX 字符串池中的服务路径；VMP 方法体未完全还原，方法/参数待确认。 |
| `bb/sushua/wordbook` | GET/POST? | `enumerated` | DEX 字符串池中的服务路径；VMP 方法体未完全还原，方法/参数待确认。 |
| `bb/user-stat/new-words` | POST | `live-verified` | stat（JSON 列表）+ last_sync_time；返回 diff/sync_time/updated_zpks，空列表实测成功。 |
| `bb/user-stat/note/report` | POST | `live-verified` | last_sync_time + stat（JSON 列表）；返回 diff/sync_time，空列表实测成功。 |
| `bb/user-stat/playback-duration` | POST | `live-verified` | datas 为播放记录 JSON 数组（episode_id、begin_time、end_time、timezone、type、duration）；返回 info 汇总。 |
| `bb/user-stat/process` | POST | `live-verified` | stat（BBWordProcess 列表的紧凑 JSON）+ last_sync_time；返回 diff/sync_time，空列表实测成功。 |
| `bb/user-stat/process-history2` | POST | `live-verified` | stat JSON；返回 {}，空数组实测成功。 |
| `bb/user-stat/process/lt/by-word-ids` | GET | `live-verified` | 按 word_ids 拉取学习进度；本客户端以 word_ids=1,2 实测返回 200。 |
| `bb/user-stat/review-task` | POST | `live-verified` | stat 为 ReviewTaskInfo 的 JSON 数组（date、today、delay、review_task、time 等）；空数组实测返回 {}。 |
| `bb/user-stat/sushua-process` | POST | `live-verified` | stat（JSON 列表）+ last_sync_time；返回 diff/sync_time，空列表实测成功。 |
| `bb/user-stat/wordlist` | POST | `live-verified` | stat + last_sync_time；返回 diff.books/diff.words 与 sync_time，空列表实测成功。 |
| `bb/user/remove-wordbook` | POST | `source-read` | 从用户书库移除词书；book_code + del_from。 |
| `bb/user/wordbooks` | POST | `live-verified` | 同步用户当前词书；参数 book_code, book_version, newword, 可选 chapter_ids/chapter_nos/opt_time。 |
| `bb/vibes` | GET/POST? | `enumerated` | DEX 字符串池中的服务路径；VMP 方法体未完全还原，方法/参数待确认。 |
| `bb/walkman/showcases` | GET/POST? | `enumerated` | DEX 字符串池中的服务路径；VMP 方法体未完全还原，方法/参数待确认。 |
| `bb/wallpaper/special-top/action` | POST | `source-read` | 特殊置顶壁纸行为上报。 |
| `bb/wallpapers/by-ids` | GET | `source-read` | 按 ids 获取壁纸详情。 |
| `bb/wallpapers/update` | GET | `source-read` | 壁纸增量更新同步。 |
| `bb/word/c-interpret` | GET/POST? | `enumerated` | 单词 Collins 释义。 |
| `bb/word/exam-question` | GET/POST? | `enumerated` | 单词考题内容。 |
| `bb/wordbook` | GET | `live-verified` | 按 book_code 获取词书详情；本客户端已线上实测 HZBCET4。 |
| `bb/wordbook/learning` | POST | `live-verified` | 上报词书学习百分比；form 参数 stat 为 LibBookProcess JSON 数组。 |
| `bb/wordbook/search-logs` | POST | `live-verified` | 上传词书搜索日志；logs 为 SearchLog 列表（keyword/result/scene）的 JSON，实测返回 {}。 |
| `bb/wordbook/upgrades` | GET | `live-verified` | books=code,version;code,version（分号分隔）；返回 upgrades 列表，已实测。 |
| `bb/wordbooks/by-update-time` | GET/POST? | `enumerated` | DEX 字符串池中的服务路径；VMP 方法体未完全还原，方法/参数待确认。 |
| `bb/wordlist/book/add` | GET/POST? | `enumerated` | DEX 字符串池中的服务路径；VMP 方法体未完全还原，方法/参数待确认。 |
| `bb/wordlist/book/del` | GET/POST? | `enumerated` | DEX 字符串池中的服务路径；VMP 方法体未完全还原，方法/参数待确认。 |
| `bb/wordlist/book/update` | GET/POST? | `enumerated` | DEX 字符串池中的服务路径；VMP 方法体未完全还原，方法/参数待确认。 |
| `bb/wset/episode-num` | GET/POST? | `enumerated` | DEX 字符串池中的服务路径；VMP 方法体未完全还原，方法/参数待确认。 |
| `bb/wset/episodes` | GET/POST? | `enumerated` | DEX 字符串池中的服务路径；VMP 方法体未完全还原，方法/参数待确认。 |
| `bb/wset/unfavorite-episodes` | GET/POST? | `enumerated` | DEX 字符串池中的服务路径；VMP 方法体未完全还原，方法/参数待确认。 |
| `bb/zpk/by-word-id` | GET | `live-verified` | 查询 `word_id` 返回 `{"zpk":"..."}`；用于 ZPK 名称查询。POST 返回 405。全量 6,135 词的 ZPK 已通过官方 `ZpkUtils.convert2WordBaseInfo` 导出。 |
| `bb/zpk/upgrades` | GET | `live-probed` | 参数 `zpks` 返回 `{"upgrades":[]}`。 |
| `bb/zpks/by-word-ids` | GET | `live-probed` | 访客查询 `word_ids` 返回 `{"zpks":[]}`；其他参数名 30001。 |
| `bb/zpks/by-words` | GET | `live-probed` | 访客查询 `words` 返回 `{"zpks":[]}`；POST 405。 |

## 账号（account/*）

资料、绑定、解绑、注销。

| 服务路径（service type） | 方法 | 状态 | 说明 |
|---|---|---|---|
| `account/binding/by-sms` | GET/POST? | `enumerated` | DEX 字符串池中的服务路径；VMP 方法体未完全还原，方法/参数待确认。 |
| `account/binding/by-sns` | GET/POST? | `enumerated` | DEX 字符串池中的服务路径；VMP 方法体未完全还原，方法/参数待确认。 |
| `account/binding/by-umeng` | GET/POST? | `enumerated` | DEX 字符串池中的服务路径；VMP 方法体未完全还原，方法/参数待确认。 |
| `account/binding/check/by-phone` | GET/POST? | `enumerated` | DEX 字符串池中的服务路径；VMP 方法体未完全还原，方法/参数待确认。 |
| `account/current-phone/by-sms` | GET/POST? | `enumerated` | DEX 字符串池中的服务路径；VMP 方法体未完全还原，方法/参数待确认。 |
| `account/logoff` | GET/POST? | `enumerated` | DEX 字符串池中的服务路径；VMP 方法体未完全还原，方法/参数待确认。 |
| `account/logoff/permission` | GET/POST? | `enumerated` | DEX 字符串池中的服务路径；VMP 方法体未完全还原，方法/参数待确认。 |
| `account/profile/avatar` | GET/POST? | `enumerated` | DEX 字符串池中的服务路径；VMP 方法体未完全还原，方法/参数待确认。 |
| `account/profile/base` | GET/POST? | `enumerated` | DEX 字符串池中的服务路径；VMP 方法体未完全还原，方法/参数待确认。 |
| `account/rebinding/by-sms` | GET/POST? | `enumerated` | DEX 字符串池中的服务路径；VMP 方法体未完全还原，方法/参数待确认。 |
| `account/unbinding/by-sns` | GET/POST? | `enumerated` | DEX 字符串池中的服务路径；VMP 方法体未完全还原，方法/参数待确认。 |

## 登录（login/*）

密码、短信、SNS、Umeng 登录及验证。

| 服务路径（service type） | 方法 | 状态 | 说明 |
|---|---|---|---|
| `login/verification` | GET/POST? | `enumerated` | DEX 字符串池中的服务路径；VMP 方法体未完全还原，方法/参数待确认。 |

## 短信验证码（sms/*）

发送验证码。

| 服务路径（service type） | 方法 | 状态 | 说明 |
|---|---|---|---|
| `sms/send/by-bind` | GET/POST? | `enumerated` | DEX 字符串池中的服务路径；VMP 方法体未完全还原，方法/参数待确认。 |
| `sms/send/by-current-phone` | GET/POST? | `enumerated` | DEX 字符串池中的服务路径；VMP 方法体未完全还原，方法/参数待确认。 |
| `sms/send/by-rebind` | GET/POST? | `enumerated` | DEX 字符串池中的服务路径；VMP 方法体未完全还原，方法/参数待确认。 |

## 支付（payment/*）

支付宝 / 微信支付下单。

| 服务路径（service type） | 方法 | 状态 | 说明 |
|---|---|---|---|
| `payment/alipay/order` | GET/POST? | `enumerated` | DEX 字符串池中的服务路径；VMP 方法体未完全还原，方法/参数待确认。 |
| `payment/wxpay/order` | GET/POST? | `enumerated` | DEX 字符串池中的服务路径；VMP 方法体未完全还原，方法/参数待确认。 |

## 埋点上报（report/*）

启动、按钮、弹窗、WebView、进程等行为上报。

| 服务路径（service type） | 方法 | 状态 | 说明 |
|---|---|---|---|
| `report/bb/wallpaper/action` | POST | `source-read` | 壁纸行为埋点。 |
| `report/episode/play-progress` | GET/POST? | `enumerated` | DEX 字符串池中的服务路径；VMP 方法体未完全还原，方法/参数待确认。 |
| `report/launch-button/action` | GET/POST? | `enumerated` | DEX 字符串池中的服务路径；VMP 方法体未完全还原，方法/参数待确认。 |
| `report/launch-card/event` | GET/POST? | `enumerated` | DEX 字符串池中的服务路径；VMP 方法体未完全还原，方法/参数待确认。 |
| `report/read-after-me/score` | GET/POST? | `enumerated` | DEX 字符串池中的服务路径；VMP 方法体未完全还原，方法/参数待确认。 |
| `report/top-notification/action` | GET/POST? | `enumerated` | DEX 字符串池中的服务路径；VMP 方法体未完全还原，方法/参数待确认。 |
| `report/webview/action` | POST | `source-read` | WebView 行为埋点。 |

## 启动屏（launch-screen/*）

启动图配置、缓存与日志。

| 服务路径（service type） | 方法 | 状态 | 说明 |
|---|---|---|---|
| `launch-screen/config` | GET/POST? | `enumerated` | DEX 字符串池中的服务路径；VMP 方法体未完全还原，方法/参数待确认。 |
| `launch-screen/images-to-cache` | GET/POST? | `enumerated` | DEX 字符串池中的服务路径；VMP 方法体未完全还原，方法/参数待确认。 |
| `launch-screen/log` | GET/POST? | `enumerated` | DEX 字符串池中的服务路径；VMP 方法体未完全还原，方法/参数待确认。 |

## 运营（operation/*）

分享与微信绑定。

| 服务路径（service type） | 方法 | 状态 | 说明 |
|---|---|---|---|
| `operation/share-content` | GET/POST? | `enumerated` | DEX 字符串池中的服务路径；VMP 方法体未完全还原，方法/参数待确认。 |
| `operation/wx-binding` | GET/POST? | `enumerated` | DEX 字符串池中的服务路径；VMP 方法体未完全还原，方法/参数待确认。 |

## 用户文件（user/*）

文件上传、套餐、换绑开关。

| 服务路径（service type） | 方法 | 状态 | 说明 |
|---|---|---|---|
| `user/bundle` | GET/POST? | `enumerated` | DEX 字符串池中的服务路径；VMP 方法体未完全还原，方法/参数待确认。 |
| `user/rebind-enable` | GET/POST? | `enumerated` | DEX 字符串池中的服务路径；VMP 方法体未完全还原，方法/参数待确认。 |
| `user/upload/file` | GET/POST? | `enumerated` | DEX 字符串池中的服务路径；VMP 方法体未完全还原，方法/参数待确认。 |

## 轻听课程（qt/*）

课程、剧集、纠错。

| 服务路径（service type） | 方法 | 状态 | 说明 |
|---|---|---|---|
| `qt/courses/by-ids` | GET/POST? | `enumerated` | DEX 字符串池中的服务路径；VMP 方法体未完全还原，方法/参数待确认。 |
| `qt/episode/command` | GET/POST? | `enumerated` | DEX 字符串池中的服务路径；VMP 方法体未完全还原，方法/参数待确认。 |
| `qt/episode/correction` | GET/POST? | `enumerated` | DEX 字符串池中的服务路径；VMP 方法体未完全还原，方法/参数待确认。 |
| `qt/episodes/by-ids` | GET/POST? | `enumerated` | DEX 字符串池中的服务路径；VMP 方法体未完全还原，方法/参数待确认。 |

## 课程（course/*）

课程/剧集详情。

| 服务路径（service type） | 方法 | 状态 | 说明 |
|---|---|---|---|
| `course/episodes` | GET/POST? | `enumerated` | DEX 字符串池中的服务路径；VMP 方法体未完全还原，方法/参数待确认。 |

## 课程播放（cp/*）

课程点播详情。

| 服务路径（service type） | 方法 | 状态 | 说明 |
|---|---|---|---|
| `cp/detail` | GET/POST? | `enumerated` | DEX 字符串池中的服务路径；VMP 方法体未完全还原，方法/参数待确认。 |

## 推荐（rec/*）

推荐内容。

| 服务路径（service type） | 方法 | 状态 | 说明 |
|---|---|---|---|
| `rec/by-episode` | GET/POST? | `enumerated` | DEX 字符串池中的服务路径；VMP 方法体未完全还原，方法/参数待确认。 |

## 展示（showcase/*）

展示课程/案例。

| 服务路径（service type） | 方法 | 状态 | 说明 |
|---|---|---|---|
| `showcase/courses` | GET/POST? | `enumerated` | DEX 字符串池中的服务路径；VMP 方法体未完全还原，方法/参数待确认。 |
| `showcase/showcases` | GET/POST? | `enumerated` | DEX 字符串池中的服务路径；VMP 方法体未完全还原，方法/参数待确认。 |

## 消息（news/*）

未读数量与已读。

| 服务路径（service type） | 方法 | 状态 | 说明 |
|---|---|---|---|
| `news/read` | GET/POST? | `enumerated` | DEX 字符串池中的服务路径；VMP 方法体未完全还原，方法/参数待确认。 |
| `news/unread/num` | GET/POST? | `enumerated` | DEX 字符串池中的服务路径；VMP 方法体未完全还原，方法/参数待确认。 |

## 跟读（read-after-me/*）

跟读评分与聊天。

| 服务路径（service type） | 方法 | 状态 | 说明 |
|---|---|---|---|
| `read-after-me/chat` | GET/POST? | `enumerated` | DEX 字符串池中的服务路径；VMP 方法体未完全还原，方法/参数待确认。 |

## 语音合成（speech/*）

语音合成接口。

| 服务路径（service type） | 方法 | 状态 | 说明 |
|---|---|---|---|
| `speech/synthesizer` | GET/POST? | `enumerated` | DEX 字符串池中的服务路径；VMP 方法体未完全还原，方法/参数待确认。 |

## 青少年合规（14-years-old/*）

未成年人模式上报。

| 服务路径（service type） | 方法 | 状态 | 说明 |
|---|---|---|---|
| `14-years-old/report` | POST | `captured` | 青少年模式上报；参数 under_14years_old。 |

## 诊断工具（memory/*）

内存分析/脚本（非主业务）。

| 服务路径（service type） | 方法 | 状态 | 说明 |
|---|---|---|---|
| `memory/hprof_analysis` | GET/POST? | `enumerated` | DEX 字符串池中的服务路径；VMP 方法体未完全还原，方法/参数待确认。 |
| `memory/hprof_script` | GET/POST? | `enumerated` | DEX 字符串池中的服务路径；VMP 方法体未完全还原，方法/参数待确认。 |

## V3 服务类型（2/*）

客户端 service type 带 2/ 前缀的 V3 端点。

| 服务路径（service type） | 方法 | 状态 | 说明 |
|---|---|---|---|
| `2/app-configs` | GET | `live-verified` | 远程配置：菜单、隐私弹窗、功能开关等；响应 AES 加密。 |
| `2/app-configs/privacy-policy` | GET/POST? | `enumerated` | DEX 字符串池中的服务路径；VMP 方法体未完全还原，方法/参数待确认。 |
| `2/bb/user-stat/favorite-sentences` | GET/POST? | `enumerated` | DEX 字符串池中的服务路径；VMP 方法体未完全还原，方法/参数待确认。 |
| `2/bb/user-stat/learn-duration` | GET/POST? | `enumerated` | DEX 字符串池中的服务路径；VMP 方法体未完全还原，方法/参数待确认。 |
| `2/bb/user-stat/study` | POST | `live-verified` | stat JSON；返回 {}，空数组实测成功。 |
| `2/bb/wset/learning` | GET/POST? | `enumerated` | DEX 字符串池中的服务路径；VMP 方法体未完全还原，方法/参数待确认。 |
| `2/login/by-account` | GET/POST? | `enumerated` | DEX 字符串池中的服务路径；VMP 方法体未完全还原，方法/参数待确认。 |
| `2/login/by-sms` | POST | `live-error-verified` | form: phone_number, sms_code, user_id=0（guest token 签名）；错误验证码实测返回 30164；成功响应将轮换会话 token/secret。 |
| `2/login/by-sns` | GET/POST? | `enumerated` | DEX 字符串池中的服务路径；VMP 方法体未完全还原，方法/参数待确认。 |
| `2/login/by-umeng` | GET/POST? | `enumerated` | DEX 字符串池中的服务路径；VMP 方法体未完全还原，方法/参数待确认。 |
| `2/report/bb/preference` | GET/POST? | `enumerated` | DEX 字符串池中的服务路径；VMP 方法体未完全还原，方法/参数待确认。 |
| `2/report/launch-card/action` | GET/POST? | `enumerated` | DEX 字符串池中的服务路径；VMP 方法体未完全还原，方法/参数待确认。 |
| `2/report/push/action` | GET/POST? | `enumerated` | DEX 字符串池中的服务路径；VMP 方法体未完全还原，方法/参数待确认。 |
| `2/report/token` | GET/POST? | `enumerated` | DEX 字符串池中的服务路径；VMP 方法体未完全还原，方法/参数待确认。 |
| `2/report/v2-process` | GET/POST? | `enumerated` | DEX 字符串池中的服务路径；VMP 方法体未完全还原，方法/参数待确认。 |
| `2/sms/send/by-login` | POST | `live-error-verified` | form: phone_number（省略 user_id，带 guest token 与会话 secret 签名）；官方返回 30002 操作频繁，证明本客户端请求形状与签名到达业务校验。 |

## V3 服务类型（3/*）

客户端 service type 带 3/ 前缀的 V3 端点。

| 服务路径（service type） | 方法 | 状态 | 说明 |
|---|---|---|---|
| `3/bb/wordbooks/for-guest` | GET | `live-verified` | 词书目录：tabs + books + last_update_time；data_encrypted=0，data_body 为 JSON 字符串。 |

## V3 服务类型（4/*）

客户端 service type 带 4/ 前缀的 V3 端点。

| 服务路径（service type） | 方法 | 状态 | 说明 |
|---|---|---|---|
| `4/report/launch` | GET/POST? | `enumerated` | DEX 字符串池中的服务路径；VMP 方法体未完全还原，方法/参数待确认。 |

## 协议与字段说明

V3 请求方法、公共参数、签名、AES 加密、错误码见 [PROTOCOL.md](PROTOCOL.md)。客户端实现见仓库根目录 `bbdc/`。
