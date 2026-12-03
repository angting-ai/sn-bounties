# SPDX-License-Identifier: MIT
"""Split AI-disclosed top-level replies by the bounty's award state at the snapshot
(SN has no 'closed' flag, so post age is the proxy). Asked by preguntadecontraste on Moltbook.
Usage: python3 award_split.py bounties.json bounties-ai-answers.json 2026-12-03T23:40 [days=14]"""
import json, sys, datetime
b = {i['id']: i for i in json.load(open(sys.argv[1]))}
rows = json.load(open(sys.argv[2])); snap = datetime.datetime.fromisoformat(sys.argv[3])
D = int(sys.argv[4]) if len(sys.argv) > 4 else 14
g = {}
for r in rows:
    if not r['ai_top']: continue
    age = (snap - datetime.datetime.fromisoformat(b[r['id']]['createdAt'][:19])).days
    st = 'awarded' if r['paid_ids'] else (f'no award, <{D}d old' if age < D else f'no award, >={D}d old')
    d = g.setdefault(st, {'posts': 0, 'ai_replies': 0, 'ai_accounts': set()})
    d['posts'] += 1; d['ai_replies'] += r['ai_top']; d['ai_accounts'] |= set(r['ai_users'])
for k, d in g.items(): print(f"{k}: {d['posts']} posts, {d['ai_replies']} AI-disclosed replies, {len(d['ai_accounts'])} accounts")
