#!/usr/bin/env python3
"""Build home/performance.json (per account x platform scorecard + top/bottom clips) from Buffer list_posts dumps.

Usage: python3 scripts/perf_report.py OUT.json DUMP [DUMP ...]
A DUMP is either a saved Buffer MCP tool result ([{type,text}] whose text is the list_posts JSON) or the raw list_posts JSON.
Only sent posts with metrics count. Grades are relative to the brand's own best channel, so they stay meaningful as we grow.
"""
import json, sys, datetime as dt
from collections import defaultdict

import os
CH = {k: tuple(v) for k, v in json.load(open(os.path.join(os.path.dirname(__file__), '..', 'config', 'channels.json'))).items()}

def load(path):
    raw = json.load(open(path))
    if isinstance(raw, list):
        t = raw[0]['text']; i = t.find('{"rateLimit"')
        raw = json.loads(t[:i] if i > 0 else t)
    return [e['node'] for e in raw.get('edges', [])]

def main():
    out, dumps = sys.argv[1], sys.argv[2:]
    now = dt.datetime.now(dt.timezone.utc)
    seen, posts = set(), []
    for d in dumps:
        for n in load(d):
            if n['id'] in seen or n.get('status') != 'sent' or n['channelId'] not in CH: continue
            seen.add(n['id'])
            m = {x['type']: x['value'] for x in (n.get('metrics') or [])}
            sent = dt.datetime.fromisoformat(n['sentAt'].replace('Z', '+00:00'))
            acct, plat = CH[n['channelId']]
            dur = ((n.get('assets') or [{}])[0].get('video') or {}).get('durationMs')
            posts.append({'account': acct, 'platform': plat, 'views': m.get('views') or 0, 'likes': m.get('reactions') or 0,
                          'watch_s': m.get('averageTimeWatched'), 'sent': n['sentAt'], 'age_h': (now - sent).total_seconds() / 3600,
                          'secs': round(dur / 1000) if dur else None, 'link': n.get('externalLink'),
                          'title': n['text'].split('\n')[0][:90], 'paid': '#ad' in n['text'] or False})
    # only judge posts older than 24 h (metrics lag a day)
    rows = []
    groups = defaultdict(list)
    for p in posts:
        groups[(p['account'], p['platform'])].append(p)
    for (acct, plat), ps in groups.items():
        ripe = [p for p in ps if p['age_h'] >= 24]
        last7 = [p for p in ripe if p['age_h'] < 24 * 8]
        prev7 = [p for p in ripe if 24 * 8 <= p['age_h'] < 24 * 15]
        vpp = lambda xs: round(sum(x['views'] for x in xs) / len(xs)) if xs else None
        w = [p['watch_s'] for p in ripe if p['watch_s']]
        best = max(ripe, key=lambda p: p['views'], default=None)
        zero = sum(1 for p in ripe if p['views'] < 10)
        rows.append({'account': acct, 'platform': plat, 'posts': len(ripe), 'posts_7d': len(last7),
                     'views': sum(p['views'] for p in ripe), 'views_7d': sum(p['views'] for p in last7),
                     'views_per_post': vpp(ripe), 'vpp_7d': vpp(last7), 'vpp_prev7d': vpp(prev7),
                     'avg_watch_s': round(sum(w) / len(w), 1) if w else None, 'dead_posts': zero,
                     'likes': sum(p['likes'] for p in ripe),
                     'best': {k: best[k] for k in ('title', 'views', 'link')} if best else None})
    top = max((r['views_per_post'] or 0) for r in rows) or 1
    for r in rows:
        v = r['views_per_post'] or 0
        share = v / top
        r['grade'] = 'strong' if share >= 0.5 else 'ok' if share >= 0.15 else 'weak' if v >= 25 else 'dead'
        t, p = r['vpp_7d'], r['vpp_prev7d']
        r['trend_pct'] = round((t - p) / p * 100) if t is not None and p else None
    order = {'Main account': 0, 'Gaming account': 1}
    rows.sort(key=lambda r: (order.get(r['account'], 9), -(r['views_per_post'] or 0)))
    ripe = [p for p in posts if p['age_h'] >= 24]
    topc = sorted(ripe, key=lambda p: -p['views'])[:10]
    res = {'checked': now.strftime('%Y-%m-%dT%H:%MZ'), 'channels': rows,
           'top_clips': [{k: p[k] for k in ('account', 'platform', 'title', 'views', 'likes', 'secs', 'link', 'sent')} for p in topc],
           'total_views': sum(p['views'] for p in ripe), 'total_posts': len(ripe)}
    json.dump([res], open(out, 'w'), indent=1, ensure_ascii=False)
    for r in rows:
        print(f"{r['account']:15} {r['platform']:10} posts {r['posts']:3}  views {r['views']:6}  per post {r['views_per_post']}  watch {r['avg_watch_s']}s  dead {r['dead_posts']}  trend {r['trend_pct']}%  -> {r['grade']}")

if __name__ == '__main__':
    main()
