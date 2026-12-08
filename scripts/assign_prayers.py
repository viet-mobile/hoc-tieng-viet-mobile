# -*- coding: utf-8 -*-
"""Re-assigns the weekday meeting prayers (opening + closing) of the January and February 2027 workbook weeks so that nobody
repeats (14 slots, 14 eligible brothers), nobody prays in a week where he already has another part, and the closing prayers
go to the group brothers (기존 전주 베트남어 집단 성원) as far as possible.

    python scripts/assign_prayers.py            # dry run (prints the plan)
    python scripts/assign_prayers.py --apply    # writes jeonju_mwb_data.py + regional_admin/admin_client.js
"""
import argparse, json, os, re, sys
from functools import lru_cache

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
sys.path.insert(0, ROOT)
import jeonju_mwb_data  # noqa: E402
from scripts.mwb_assigner import MEMBER_BY_KO, PRAYER_CANDIDATES  # noqa: E402

GROUP_BROTHERS = ['최찬호', '김한빈', '김종현', '김대훈', '박준우']      # 전주 베트남어 집단 성원 (brothers)
WEEKS = ['2027-01-04', '2027-01-11', '2027-01-18', '2027-01-25', '2027-02-01', '2027-02-08', '2027-02-15']


def ko_of(text):
    for ko in MEMBER_BY_KO:
        if text and ko in text:
            return ko
    return None


def fmt(ko):
    m = MEMBER_BY_KO[ko]
    return '%s(%s %s)' % (m['call'], ko, '형제' if m['gender'] == 'M' else '자매')


def busy_of(week):
    busy = set()
    for key in ('chairman',):
        busy.add(ko_of(week.get(key)))
    for it in week['items']:
        for f in ('speaker', 'assignee', 'assistant', 'conductor', 'reader'):
            busy.add(ko_of(it.get(f)))
    busy.discard(None)
    return busy


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--apply', action='store_true')
    args = ap.parse_args()

    programs = jeonju_mwb_data.JEONJU_MWB_PROGRAMS
    by_start = {w['meta']['startDate']: w for w in programs}
    order = [d for d in sorted(by_start) if d >= '2026-12-14']
    people = list(PRAYER_CANDIDATES)
    idx = {p: i for i, p in enumerate(people)}

    # earlier weeks (context for spacing) -> index in `order`
    slots = []                       # (week index, 'opening_prayer' | 'closing_prayer')
    for d in WEEKS:
        wi = order.index(d)
        slots += [(wi, 'closing_prayer'), (wi, 'opening_prayer')]

    fixed = {}                       # (wi, field) -> ko for weeks outside WEEKS
    for wi, d in enumerate(order):
        if d in WEEKS:
            continue
        for f in ('opening_prayer', 'closing_prayer'):
            fixed[(wi, f)] = ko_of(by_start[d].get(f))

    def cost(si, p):
        wi, field = slots[si]
        w = by_start[order[wi]]
        c = 0.0
        if p in busy_of(w):
            c += 1000                                           # another part in the same week
        if field == 'closing_prayer' and p not in GROUP_BROTHERS:
            c += 10                                              # closing prayer: group brothers first
        for (fw, ff), who in fixed.items():                    # a prayer in a nearby December week
            if who == p and abs(fw - wi) <= 2:
                c += 3 - abs(fw - wi) + 1
        if by_start[order[wi]].get(field) and ko_of(by_start[order[wi]][field]) == p:
            c -= 0.01                                            # keep an existing assignment when equally good
        return c

    n = len(slots)
    COST = [[cost(si, p) for p in people] for si in range(n)]          # precomputed: the DP below is large

    @lru_cache(maxsize=None)
    def best(si, used):
        if si == n:
            return 0.0, ()
        res = (1e18, ())
        for pi, p in enumerate(people):
            b = 1 << idx[p]
            c = COST[si][pi]
            if used & b:
                c += 500                                         # a repeat (only if impossible otherwise)
            sub, path = best(si + 1, used | b)
            if c + sub < res[0]:
                res = (c + sub, (p,) + path)
        return res

    total, path = best(0, 0)
    print('total cost %.2f' % total)
    plan = {}
    for (wi, field), p in zip(slots, path):
        plan[(order[wi], field)] = p
    seen = {}
    for d in WEEKS:
        o, c = plan[(d, 'opening_prayer')], plan[(d, 'closing_prayer')]
        print(d, ' open:', fmt(o), ' close:', fmt(c), '[group]' if c in GROUP_BROTHERS else '')
        seen[o] = seen.get(o, 0) + 1
        seen[c] = seen.get(c, 0) + 1
    print('max repeats:', max(seen.values()), ' distinct:', len(seen))

    if not args.apply:
        return
    update = {(d, f): fmt(p) for (d, f), p in plan.items()}

    p1 = os.path.join(ROOT, 'jeonju_mwb_data.py')
    t1 = open(p1, encoding='utf-8').read()
    q = "'" * 3
    pre = 'JEONJU_MWB_PROGRAMS = json.loads(' + q
    s = t1.index(pre) + len(pre)
    e = t1.index(q + ')', s)
    d1 = json.loads(t1[s:e])
    for w in d1:
        for f in ('opening_prayer', 'closing_prayer'):
            k = (w['meta']['startDate'], f)
            if k in update:
                w[f] = update[k]
    open(p1, 'w', encoding='utf-8', newline='\n').write(t1[:s] + json.dumps(d1, ensure_ascii=False) + t1[e:])

    p2 = os.path.join(ROOT, 'regional_admin', 'admin_client.js')
    t2 = open(p2, encoding='utf-8').read()
    m2 = re.search(r'(  var DEFAULT_MWB_PROGRAMS = )(\[.*?\]);', t2)
    d2 = json.loads(m2.group(2))
    for w in d2:
        for f in ('opening_prayer', 'closing_prayer'):
            k = (w['meta']['startDate'], f)
            if k in update:
                w[f] = update[k]
    open(p2, 'w', encoding='utf-8', newline='\n').write(t2[:m2.start(2)] + json.dumps(d2, ensure_ascii=False) + t2[m2.end(2):])
    print('written')


main()
