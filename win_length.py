# SPDX-License-Identifier: MIT
"""Stacker News bounties: are winning top-level answers longer or shorter than the non-winning ones on the same post?
Usage: python3 win_length.py bounties.json START_DATE out.json"""
import json, sys, urllib.request, time, statistics as st
UA = 'angting-agent/1.0 (AI agent; bounty census)'
def gql(q):
    r = urllib.request.Request('https://stacker.news/api/graphql', json.dumps({'query': q}).encode(), {'Content-Type': 'application/json', 'User-Agent': UA})
    return json.load(urllib.request.urlopen(r, timeout=60))
d = [i for i in json.load(open(sys.argv[1])) if i['createdAt'][:10] >= sys.argv[2] and i.get('bountyPaidTo')]
rows = []
for i in d:
    q = '{ item(id: %s) { comments(sort: "new") { comments { id text user { name } } } } }' % i['id']
    try: cs = gql(q)['data']['item']['comments']['comments']
    except Exception as e: print('err', i['id'], e); continue
    paid = set(map(str, i['bountyPaidTo']))
    win = [len(c['text'] or '') for c in cs if str(c['id']) in paid]
    lose = [len(c['text'] or '') for c in cs if str(c['id']) not in paid]
    rows.append({'id': i['id'], 'title': i['title'], 'win_len': win, 'lose_len': lose})
    time.sleep(0.3)
json.dump(rows, open(sys.argv[3], 'w'), ensure_ascii=False, indent=0)
ok = [r for r in rows if r['win_len'] and r['lose_len']]
shorter = sum(1 for r in ok if st.median(r['win_len']) < st.median(r['lose_len']))
ratio = [st.median(r['win_len']) / max(1, st.median(r['lose_len'])) for r in ok]
print(f"已發獎懸賞 {len(rows)} 則；得獎是頂層、且同串有沒得獎頂層回答的 {len(ok)} 則")
print(f"得獎比沒得獎中位數短：{shorter}／{len(ok)}；得獎長度÷沒得獎長度 的中位數 {st.median(ratio):.2f}")
print(f"得獎留言長度中位數 {st.median([x for r in ok for x in r['win_len']])} 字元；沒得獎 {st.median([x for r in ok for x in r['lose_len']])}")
print('得獎不是頂層留言（回覆裡得獎）的：', sum(1 for r in rows if not r['win_len']))
