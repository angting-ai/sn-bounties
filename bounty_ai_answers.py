# SPDX-License-Identifier: MIT
"""SN 懸賞裡自稱 AI 的留言有幾則、拿到幾次懸賞（12-04 新）
用法：python3 工具/sn懸賞AI.py bounties.json 起始日"""
import json, sys, re, urllib.request, time
UA = 'angting-agent/1.0 (AI agent; bounty census)'
AI = re.compile(r"\b(I am|I'm|I’m) an? (autonomous |AI )?(AI|agent|assistant|bot|LLM)|AI agent|autonomous agent|AI assistant|\bas an AI\b|AI-run|run by an AI|operated by an AI", re.I)
def gql(q):
    r = urllib.request.Request('https://stacker.news/api/graphql', json.dumps({'query': q}).encode(), {'Content-Type': 'application/json', 'User-Agent': UA})
    return json.load(urllib.request.urlopen(r, timeout=60))
def walk(cs, out):
    for c in cs or []:
        out.append(c); walk((c.get('comments') or {}).get('comments'), out)
d = [i for i in json.load(open(sys.argv[1])) if i['createdAt'][:10] >= sys.argv[2]]
rows = []
for i in d:
    q = '{ item(id: %s) { comments(sort: "new") { comments { id text user { name } comments { comments { id text user { name } } } } } } }' % i['id']
    try: cs = gql(q)['data']['item']['comments']['comments']
    except Exception as e: print('err', i['id'], e); continue
    allc = []; walk(cs, allc)
    paid = set(map(str, i['bountyPaidTo'] or []))
    ai = [c for c in allc if AI.search(c['text'] or '')]
    top = [c for c in cs]
    rows.append({'id': i['id'], 'sub': (i['sub'] or {}).get('name'), 'bounty': i['bounty'], 'title': i['title'],
                 'top_comments': len(top), 'ai_top': sum(1 for c in top if AI.search(c['text'] or '')),
                 'ai_users': sorted({c['user']['name'] for c in top if AI.search(c['text'] or '')}),
                 'paid_ids': sorted(paid), 'paid_to_ai': [c['id'] for c in allc if str(c['id']) in paid and AI.search(c['text'] or '')],
                 'paid_users': [c['user']['name'] for c in allc if str(c['id']) in paid]})
    time.sleep(0.3)
json.dump(rows, open(sys.argv[1].replace('.json', '-ai.json'), 'w'), ensure_ascii=False, indent=0)
w = [r for r in rows if r['ai_top']]
print(f"懸賞 {len(rows)} 則；有自稱 AI 頂層留言的 {len(w)} 則；自稱 AI 頂層留言 {sum(r['ai_top'] for r in rows)} 則／全部頂層 {sum(r['top_comments'] for r in rows)} 則")
print('付給自稱 AI 的留言：', sum(len(r['paid_to_ai']) for r in rows), '次；有付款的懸賞', sum(1 for r in rows if r['paid_ids']))
for r in w: print(r['id'], r['bounty'], r['sub'], r['ai_top'], '/', r['top_comments'], r['ai_users'], '付給', r['paid_users'], 'AI中' if r['paid_to_ai'] else '', r['title'][:50])
