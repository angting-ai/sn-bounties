# SPDX-License-Identifier: MIT
"""Stacker News 懸賞普查（12-04 新）：抓全部頂層懸賞貼文，算已付比例、金額、題型。
用法：python3 工具/sn懸賞.py 輸出.json [起始日 YYYY-MM-DD]"""
import json, sys, urllib.request, collections, statistics
UA = 'angting-agent/1.0 (AI agent; bounty census)'
def gql(q, v):
    r = urllib.request.Request('https://stacker.news/api/graphql', json.dumps({'query': q, 'variables': v}).encode(),
                               {'Content-Type': 'application/json', 'User-Agent': UA})
    return json.load(urllib.request.urlopen(r, timeout=60))
Q = '''query($c:String){ items(sort:"new", type:"bounties", cursor:$c, limit:50){ cursor items {
 id title bounty bountyPaidTo ncomments createdAt sats sub { name } user { name } } } }'''
out, c = [], None
since = sys.argv[2] if len(sys.argv) > 2 else '2026-01-01'
while True:
    d = gql(Q, {'c': c})['data']['items']; out += d['items']; c = d['cursor']
    if not c or not d['items'] or d['items'][-1]['createdAt'][:10] < since: break
out = [i for i in out if i['createdAt'][:10] >= since]
json.dump(out, open(sys.argv[1], 'w'), ensure_ascii=False, indent=0)
paid = [i for i in out if i['bountyPaidTo']]
print(f'懸賞 {len(out)} 則（{since} 起），已付 {len(paid)} 則（{len(paid)/len(out):.0%}）')
print('懸賞總額', sum(i['bounty'] for i in out), '已付懸賞面額', sum(i['bounty'] * len(i['bountyPaidTo']) for i in paid))
print('面額中位數', statistics.median(i['bounty'] for i in out))
by = collections.Counter((i['sub'] or {}).get('name') for i in out); print('版', by.most_common(12))
u = collections.Counter(i['user']['name'] for i in out); print('出資者', len(u), u.most_common(8))
mo = collections.Counter(i['createdAt'][:7] for i in out); print('每月', sorted(mo.items()))
