#!/usr/bin/env python3
"""Build the bundled CET4 demo pack from the ECDICT CSV export.

Usage: python3 scripts/build_words.py /path/to/ecdict.csv
ECDICT: https://github.com/skywind3000/ECDICT
"""
import csv, json, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
EXAMPLES = {
    'abandon': ('They had to abandon the plan because of the storm.', '因为暴风雨，他们不得不放弃计划。'),
    'ability': ('She has the ability to solve difficult problems.', '她有解决难题的能力。'),
    'absorb': ('Plants absorb water through their roots.', '植物通过根部吸收水分。'),
    'academic': ('Her academic performance has improved this year.', '她的学业成绩今年有所提高。'),
    'achieve': ('You can achieve your goals through hard work.', '通过努力，你可以实现自己的目标。'),
    'adapt': ('It takes time to adapt to a new environment.', '适应新环境需要时间。'),
    'available': ('The new course is available to all students.', '这门新课程面向所有学生开放。'),
    'benefit': ('Regular exercise brings great benefits to your health.', '经常锻炼对健康大有裨益。'),
    'challenge': ('Learning a new language is a rewarding challenge.', '学习一门新语言是一项有意义的挑战。'),
    'community': ('The community worked together to clean the park.', '社区居民齐心协力清理公园。'),
    'consider': ('Please consider my suggestion carefully.', '请认真考虑我的建议。'),
    'contribute': ('Everyone can contribute ideas to the discussion.', '每个人都可以为讨论贡献想法。'),
    'encounter': ('I encountered an old friend on the train.', '我在火车上偶遇了一位老朋友。'),
    'environment': ('We should take action to protect the environment.', '我们应该采取行动保护环境。'),
    'essential': ('Good sleep is essential for your health.', '良好的睡眠对健康至关重要。'),
    'expand': ('The company plans to expand its business.', '公司计划扩展业务。'),
    'experience': ('Travel gives you valuable experience.', '旅行会给你宝贵的经验。'),
    'influence': ('Parents have a strong influence on their children.', '父母对孩子有很深的影响。'),
    'maintain': ('It is important to maintain a healthy lifestyle.', '保持健康的生活方式很重要。'),
    'opportunity': ('This job is a great opportunity to learn.', '这份工作是一个很好的学习机会。'),
    'replace': ('We need to replace the old computer.', '我们需要替换这台旧电脑。'),
    'require': ('Most jobs require good communication skills.', '大多数工作都需要良好的沟通能力。'),
    'significant': ('There has been a significant change in the weather.', '天气发生了显著变化。'),
    'variety': ('The shop offers a wide variety of fresh fruit.','这家店供应各种各样的新鲜水果。'),
}
CURATED = list(EXAMPLES.keys())

def norm(row):
    w = (row.get('word') or '').strip()
    if 'cet4' not in (row.get('tag') or '').split(): return None
    if not re.fullmatch(r'[a-z][a-z-]{1,15}', w): return None
    tr = (row.get('translation') or '').replace('\\n', '\n')
    lines = [re.sub(r'\s+', ' ', x).strip() for x in tr.splitlines() if x.strip() and not x.strip().startswith('[')]
    if not lines: return None
    trans = [x.replace(',', '，').replace(';', '；') for x in lines[:3]]
    short = trans[0]
    if len(short) > 90:
        acc = ''
        for p in re.split(r'(?<=[，；])', short):
            if len(acc) + len(p) > 90: break
            acc += p
        short = acc or short[:88]
    defs = []
    for line in (row.get('definition') or '').replace('\\n', '\n').splitlines():
        line = line.strip()
        if line and not line.startswith('['): defs.append(line)
        if len(defs) >= 2: break
    try: frq = int(row.get('frq') or 0)
    except Exception: frq = 0
    phonetic = (row.get('phonetic') or '').strip()
    item = {'word': w, 'phonetic': f'/ {phonetic} /' if phonetic else '', 'short_meaning': short,
            'translation_lines': trans, 'definition_lines': defs, 'frq': frq,
            'tags': [t for t in (row.get('tag') or '').split() if t]}
    if w in EXAMPLES:
        item['example'], item['example_zh'] = EXAMPLES[w]
    return item

def main(csv_path, limit=200):
    by_word = {}
    with open(csv_path, encoding='utf-8', newline='') as f:
        for row in csv.DictReader(f):
            item = norm(row)
            if item and item['word'] not in by_word: by_word[item['word']] = item
    ordered = []
    for w in CURATED:
        if w in by_word: ordered.append(by_word.pop(w))
    rest = sorted(by_word.values(), key=lambda x: (x['frq'] if x['frq'] > 0 else 999999, x['word']))
    ordered.extend(rest[:max(0, limit - len(ordered))])
    for i, w in enumerate(ordered, 1):
        w['id'] = f'cet4-{i:04d}'
    out = {'pack_name': 'CET4 高频词（ECDICT 演示词包）', 'source': 'ECDICT by skywind3000 (https://github.com/skywind3000/ECDICT)', 'words': ordered}
    (ROOT / 'data' / 'words.json').write_text(json.dumps(out, ensure_ascii=False, indent=1) + '\n', encoding='utf-8')
    print(f'wrote {len(ordered)} words; first: {[w["word"] for w in ordered[:12]]}')

if __name__ == '__main__':
    main(sys.argv[1] if len(sys.argv) > 1 else str(ROOT / '..' / 'work' / 'assets' / 'ecdict.csv'))
