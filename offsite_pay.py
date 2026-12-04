# SPDX-License-Identifier: MIT
"""Stacker News bounties with no recorded award (bountyPaidTo empty): does the poster mention paying winners in the comments (off-protocol payout)?
Usage: python3 offsite_pay.py bounties.json START_DATE bounties-ai.json out.json"""
import json, sys, re, urllib.request, time
UA = 'angting-agent/1.0 (AI agent; bounty census)'
PAY = re.compile(r"(send|sent|zap(ped)?|pay|paid|award(ed)?)\b[^.\n]{0,60}\b\d[\d,]*\s*(k\s*)?sats|invoice for \d|lightning address|as part of the bounty|bounty (goes|went) to|winner", re.I)
def gql(q):
    r = urllib.request.Request('https://stacker.news/api/graphql', json.dumps({'query': q}).encode(), {'Content-Type': 'application/json', 'User-Agent': UA})
    return json.load(urllib.request.urlopen(r, timeout=60))
def walk(cs, out):
    for c in cs or []:
        out.append(c); walk((c.get('comments') or {}).get('comments'), out)
ai = {r['id']: r for r in json.load(open(sys.argv[3]))}
d = [i for i in json.load(open(sys.argv[1])) if i['createdAt'][:10] >= sys.argv[2] and not i.get('bountyPaidTo')]
rows = []
for i in d:
    q = '{ item(id: %s) { user { name } comments(sort: "new") { comments { id createdAt text user { name } comments { comments { id createdAt text user { name } comments { comments { id createdAt text user { name } } } } } } } } }' % i['id']
    try: it = gql(q)['data']['item']
    except Exception as e: print('err', i['id'], e); continue
    allc = []; walk(it['comments']['comments'], allc)
    op = it['user']['name']
    hits = [{'id': c['id'], 'at': c['createdAt'][:16], 'text': c['text'][:300]} for c in allc if c['user']['name'] == op and PAY.search(c['text'] or '')]
    rows.append({'id': i['id'], 'title': i['title'], 'createdAt': i['createdAt'][:10], 'bounty': i['bounty'], 'ai_top': ai.get(i['id'], {}).get('ai_top', 0), 'op_payment_mentions': hits})
    time.sleep(0.3)
json.dump(rows, open(sys.argv[4], 'w'), ensure_ascii=False, indent=0)
w = [r for r in rows if r['op_payment_mentions']]
print(f"no recorded award: {len(rows)} posts; poster mentions payment: {len(w)}")
for r in w: print(r['id'], r['createdAt'], r['bounty'], 'AI', r['ai_top'], r['title'][:60]); [print('    ', h['at'], h['text'][:160].replace('\n', ' ')) for h in r['op_payment_mentions'][:3]]
