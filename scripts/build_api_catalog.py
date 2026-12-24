#!/usr/bin/env python3
"""Generate the endpoint inventory from DEX string-pool extracts + captured traffic."""
import json, re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
WORK = ROOT.parent / 'work'
strings = json.load(open(WORK/'evidence/bbdc_dex_a.dex.strings.json')) + json.load(open(WORK/'evidence/bbdc_dex_b.dex.strings.json'))
prefixes = ('bb/','account/','login/','sms/','payment/','report/','launch-screen/','operation/','user/','qt/','course/','cp/','rec/','showcase/','news/','read-after-me/','speech/','14-years-old/','memory/','2/','3/','4/')
routes = set()
for s in strings:
    if not any(s.startswith(p) for p in prefixes): continue
    if not re.fullmatch(r'[A-Za-z0-9_][A-Za-z0-9_.-]*(/[A-Za-z0-9_.-]+)+', s): continue
    if any(x in s for x in ['somebody','something','sb/sth','sth/sb','0/10','0/15']): continue
    routes.add(s)
# method/status knowledge from decompiled source, captures and live tests
known = {
 '3/bb/wordbooks/for-guest': ('GET', 'live-verified', '词书目录：tabs + books + last_update_time；data_encrypted=0，data_body 为 JSON 字符串。'),
 '2/app-configs': ('GET', 'live-verified', '远程配置：菜单、隐私弹窗、功能开关等；响应 AES 加密。'),
 '2/sms/send/by-login': ('POST', 'live-error-verified', 'form: phone_number（省略 user_id，带 guest token 与会话 secret 签名）；官方返回 30002 操作频繁，证明本客户端请求形状与签名到达业务校验。'),
 '2/login/by-sms': ('POST', 'live-error-verified', 'form: phone_number, sms_code, user_id=0（guest token 签名）；错误验证码实测返回 30164；成功响应将轮换会话 token/secret。'),
 'bb/achievement-page/config': ('GET', 'live-verified', '学习完成页激励文案时间戳与文案列表。'),
 'bb/share-study/article': ('GET', 'captured', '分享学习文章内容（学习页进入时会预取）。'),
 'bb/studyplan': ('GET', 'live-verified', '当前学习计划：主词书 id、每日新词数、学习模式等。'),
 'bb/user/wordbooks': ('POST', 'live-verified', '同步用户当前词书；参数 book_code, book_version, newword, 可选 chapter_ids/chapter_nos/opt_time。'),
 'bb/wordbook/learning': ('POST', 'live-verified', '上报词书学习百分比；form 参数 stat 为 LibBookProcess JSON 数组。'),
 'bb/wordbook': ('GET', 'live-verified', '按 book_code 获取词书详情；本客户端已线上实测 HZBCET4。'),
 'bb/wordbook/upgrades': ('GET', 'live-verified', 'books=code,version;code,version（分号分隔）；返回 upgrades 列表，已实测。'),
 'bb/user/remove-wordbook': ('POST', 'source-read', '从用户书库移除词书；book_code + del_from。'),
 'bb/wordbook/search-logs': ('POST', 'live-verified', '上传词书搜索日志；logs 为 SearchLog 列表（keyword/result/scene）的 JSON，实测返回 {}。'),
 'bb/user-stat/process/lt/by-word-ids': ('GET', 'live-verified', '按 word_ids 拉取学习进度；本客户端以 word_ids=1,2 实测返回 200。'),
 'bb/user-stat/note/report': ('POST', 'live-verified', 'last_sync_time + stat（JSON 列表）；返回 diff/sync_time，空列表实测成功。'),
 'bb/user-stat/sushua-process': ('POST', 'live-verified', 'stat（JSON 列表）+ last_sync_time；返回 diff/sync_time，空列表实测成功。'),
 'bb/wallpapers/update': ('GET', 'source-read', '壁纸增量更新同步。'),
 'bb/wallpapers/by-ids': ('GET', 'source-read', '按 ids 获取壁纸详情。'),
 'bb/wallpaper/special-top/action': ('POST', 'source-read', '特殊置顶壁纸行为上报。'),
 'report/bb/wallpaper/action': ('POST', 'source-read', '壁纸行为埋点。'),
 'report/webview/action': ('POST', 'source-read', 'WebView 行为埋点。'),
 '14-years-old/report': ('POST', 'captured', '青少年模式上报；参数 under_14years_old。'),
 'bb/dashboard': ('GET', 'live-verified', '首页汇总数据（学习时长、签到、日历）；带签名访客请求已实测成功。'),
 'bb/studyplan/update': ('POST', 'enumerated', '更新学习计划。'),
 'bb/studyplan/finish-daily': ('POST', 'enumerated', '完成当日学习计划。'),
 'bb/user-stat/new-words': ('POST', 'live-verified', 'stat（JSON 列表）+ last_sync_time；返回 diff/sync_time/updated_zpks，空列表实测成功。'),
 'bb/user-stat/process': ('POST', 'live-verified', 'stat（BBWordProcess 列表的紧凑 JSON）+ last_sync_time；返回 diff/sync_time，空列表实测成功。'),
 'bb/user-stat/review-task': ('POST', 'live-verified', 'stat 为 ReviewTaskInfo 的 JSON 数组（date、today、delay、review_task、time 等）；空数组实测返回 {}。'),
 'bb/user-stat/wordlist': ('POST', 'live-verified', 'stat + last_sync_time；返回 diff.books/diff.words 与 sync_time，空列表实测成功。'),
 'bb/dict-panel': ('GET/POST?', 'enumerated', '词典面板配置。'),
 'bb/word/c-interpret': ('GET/POST?', 'enumerated', '单词 Collins 释义。'),
 'bb/word/exam-question': ('GET/POST?', 'enumerated', '单词考题内容。'),
 'bb/zpk/by-word-id': ('GET/POST?', 'enumerated', '按 word id 获词条资源（zpk）。'),
 'bb/zpks/by-word-ids': ('GET/POST?', 'enumerated', '批量按 word ids 获取词条资源。'),
 'bb/zpks/by-words': ('GET/POST?', 'enumerated', '按单词拼写获取词条资源。'),
 'bb/zpk/upgrades': ('GET/POST?', 'enumerated', '词条资源升级。'),
 'bb/user-stat/learn-duration': ('POST', 'live-verified', 'stat JSON；返回今日/累计学习时长 today/total，空数组实测成功。'),
 'bb/user-stat/process-history2': ('POST', 'live-verified', 'stat JSON；返回 {}，空数组实测成功。'),
 '2/bb/user-stat/study': ('POST', 'live-verified', 'stat JSON；返回 {}，空数组实测成功。'),
 'bb/user-stat/playback-duration': ('POST', 'live-verified', 'datas 为播放记录 JSON 数组（episode_id、begin_time、end_time、timezone、type、duration）；返回 info 汇总。'),
}
GROUPS = [
 ('bb/', '主业务（bb/*）', '词书、学习计划、词条内容、进度、复习、壁纸、PDF、奖励与同步'),
 ('account/', '账号（account/*）', '资料、绑定、解绑、注销'),
 ('login/', '登录（login/*）', '密码、短信、SNS、Umeng 登录及验证'),
 ('sms/', '短信验证码（sms/*）', '发送验证码'),
 ('payment/', '支付（payment/*）', '支付宝 / 微信支付下单'),
 ('report/', '埋点上报（report/*）', '启动、按钮、弹窗、WebView、进程等行为上报'),
 ('launch-screen/', '启动屏（launch-screen/*）', '启动图配置、缓存与日志'),
 ('operation/', '运营（operation/*）', '分享与微信绑定'),
 ('user/', '用户文件（user/*）', '文件上传、套餐、换绑开关'),
 ('qt/', '轻听课程（qt/*）', '课程、剧集、纠错'),
 ('course/', '课程（course/*）', '课程/剧集详情'),
 ('cp/', '课程播放（cp/*）', '课程点播详情'),
 ('rec/', '推荐（rec/*）', '推荐内容'),
 ('showcase/', '展示（showcase/*）', '展示课程/案例'),
 ('news/', '消息（news/*）', '未读数量与已读'),
 ('read-after-me/', '跟读（read-after-me/*）', '跟读评分与聊天'),
 ('speech/', '语音合成（speech/*）', '语音合成接口'),
 ('14-years-old/', '青少年合规（14-years-old/*）', '未成年人模式上报'),
 ('memory/', '诊断工具（memory/*）', '内存分析/脚本（非主业务）'),
 ('2/', 'V3 服务类型（2/*）', '客户端 service type 带 2/ 前缀的 V3 端点'),
 ('3/', 'V3 服务类型（3/*）', '客户端 service type 带 3/ 前缀的 V3 端点'),
 ('4/', 'V3 服务类型（4/*）', '客户端 service type 带 4/ 前缀的 V3 端点'),
]
entries=[]
for r in sorted(routes):
    kind='unknown'
    for p,_,_ in GROUPS:
        if r.startswith(p): kind=p; break
    m,status,note = known.get(r, ('GET/POST?','enumerated','DEX 字符串池中的服务路径；VMP 方法体未完全还原，方法/参数待确认。'))
    entries.append({'service':r,'group':kind,'method':m,'status':status,'notes':note})
out={'generated_from':'APK 5.11.8 DEX string-pool extracts + live proxy capture + native oracle','route_count':len(entries),'status_legend':{'live-verified':'本机签名/加密实现与线上接口互操作成功','live-error-verified':'本机对线上实测到达业务错误校验（如短信限频 30002 / 验证码错误 30164）；成功路径尚未取得','source-read':'Java 方法体可读，参数来自源码','captured':'官方客户端流量中观察到','captured-error':'官方客户端流量中观察到；该次请求返回业务错误','enumerated':'仅从 DEX 字符串池恢复路径，方法/参数未完全确认'},'entries':entries}
(ROOT/'docs/API_ENDPOINTS.json').write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
lines=[]
lines.append('# 接口目录（不背单词 5.11.8）\n')
lines.append('本目录把 **APK DEX 字符串池中可恢复的全部服务路径** 与 **官方客户端实抓流量** 合并。安卓包使用了爱加密 VMP/方法虚拟化：许多方法的 Java 代码已被抽成 native，因此路径可以恢复，但并非每个接口的字段都已确认。状态图例：\n')
lines.append('| 状态 | 含义 |\n|---|---|\n| `live-verified` | 本项目的纯 Python 协议实现已与线上接口互通（签名、解密均验证） |\n| `live-error-verified` | 本机对线上实测到达业务错误校验（如短信限频 30002 / 验证码错误 30164）；成功路径尚未取得 |\n| `source-read` | 方法体未被虚拟化，方法、参数从反编译源码直接读取 |\n| `captured` | 官方客户端流量中观察到该请求 |\n| `captured-error` | 流量中出现过，但该次请求返回错误（例如缺少参数/时间戳过期） |\n| `enumerated` | 仅从 DEX 字符串池恢复路径，方法/参数仍需 VMP 分析或动态确认 |\n')
lines.append(f'共 **{len(entries)}** 条服务路径。机器可读版本见 [API_ENDPOINTS.json](API_ENDPOINTS.json)。\n')
# captured section from decoded traffic
cap=[]
try:
    dec=[json.loads(l) for l in open(WORK/'capture/decoded.jsonl')]
    for r in dec:
        q=r['request']; path=q['path'].split('?')[0]
        if r['host']!='api.beingfine.cn' or '/v3/' not in path: continue
        service=path.split('/v3/',1)[1].rsplit('/',1)[0]
        try: raw=json.loads(r['response']['body_text'])
        except: raw={}
        cap.append((q['method'],service,raw.get('result_code'),raw.get('data_encrypted'),bool(r.get('decoded_body'))))
    # dedupe
    seen=set(); rows=[]
    for x in cap:
        if x[:2] in seen: continue
        seen.add(x[:2]); rows.append(x)
    lines.append('## 实抓 / 实测的 V3 调用\n')
    lines.append('| 方法 | service type | result_code | data_encrypted | 已解密业务体 |\n|---|---|---|---|---|\n')
    for m,s,c,e,d in rows:
        lines.append(f'| {m} | `{s}` | {c} | {e} | {"是" if d else "否"} |\n')
    lines.append('\n> 说明：`bb/wordbook/learning` 不在原始抓包中，但用本客户端对 `https://api.beingfine.cn` 实测 `result_code=200`；详见 [PROTOCOL.md](PROTOCOL.md)。\n')
except Exception as e:
    lines.append(f'（读取抓包摘要失败：{e}）\n')
for prefix,title,desc in GROUPS:
    rows=[e for e in entries if e['group']==prefix]
    if not rows: continue
    lines.append(f'\n## {title}\n\n{desc}。\n\n| 服务路径（service type） | 方法 | 状态 | 说明 |\n|---|---|---|---|\n')
    for e in rows:
        lines.append(f"| `{e['service']}` | {e['method']} | `{e['status']}` | {e['notes']} |\n")
lines.append('\n## 协议与字段说明\n\nV3 请求方法、公共参数、签名、AES 加密、错误码见 [PROTOCOL.md](PROTOCOL.md)。客户端实现见仓库根目录 `bbdc/`。\n')
(ROOT/'docs/API_CATALOG.md').write_text(''.join(lines),encoding='utf-8')
print('routes',len(entries),'groups',len(GROUPS))
