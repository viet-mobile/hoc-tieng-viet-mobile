# -*- coding: utf-8 -*-
"""Syncs the weekday meeting assignments of the Jeonju Vietnamese group site (nhom.tieng.viet.mobile/jeonju,
repo ../nhom-tieng-viet-mobile, assets/js/schedule-data.js -> JEONJU_WEEKDAY_SCHEDULE) with this repo's
jeonju_mwb_data.py (the source of truth for the Life and Ministry Meeting assignments).

A meeting row is the Tuesday of a workbook week (startDate Monday + 1 day):
    chairman, opening_prayer, closing           <- week chairman / prayers
    talk (item 1), gems (item 2), reading (item 3)
    fs4..fs7 (items 4..7)                       <- [assignee, assistant]; one name only when there is no assistant
Rows before --from (default: today) are left untouched.

    python scripts/sync_nhom_schedule.py            # dry run: prints every difference
    python scripts/sync_nhom_schedule.py --apply    # writes schedule-data.js
"""
import argparse, datetime, json, os, re, sys

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
import jeonju_mwb_data  # noqa: E402

TARGET = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', 'nhom-tieng-viet-mobile', 'assets', 'js', 'schedule-data.js'))
START = 'var JEONJU_WEEKDAY_SCHEDULE = '
END = '];\n\n  var JEONJU_WEEKEND_SCHEDULE'


def expected_row(week):
    start = datetime.date.fromisoformat(week['meta']['startDate'])
    tue = start + datetime.timedelta(days=1)
    row = {'month': tue.month, 'day': tue.day, 'year': tue.year}
    items = {it['num']: it for it in week['items']}

    def people(it):
        return [x for x in (it.get('assignee'), it.get('assistant')) if x]

    new = {
        # an unassigned part is an empty string (the site would print "null" for null)
        'chairman': week.get('chairman') or '',
        'opening_prayer': week.get('opening_prayer') or '',
        'talk': items[1].get('speaker') or '',
        'gems': items[2].get('speaker') or '',
        'reading': items[3].get('assignee') or '',
        'closing': week.get('closing_prayer') or '',
    }
    for n in (4, 5, 6, 7):
        new['fs%d' % n] = people(items[n]) if n in items and items[n].get('section') == 2 else []
    return row, new


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--apply', action='store_true')
    ap.add_argument('--force', action='store_true', help='write even though the nhom schedule is maintained by hand (see the warning)')
    ap.add_argument('--from', dest='from_date', default=datetime.date.today().isoformat())
    args = ap.parse_args()
    if args.apply and not args.force:
        # 2026-12-13: nhom.tieng.viet.mobile/jeonju is edited by hand now (Saturday dates, December removed, chairman / prayers / talks
        # removed, rows removed or swapped on request). This script matches rows by the Tuesday of each workbook week and would
        # re-create or overwrite them.
        sys.exit('The nhom schedule is maintained by hand since 2026-12-13; edit assets/js/schedule-data.js directly (or pass --force).')

    raw = open(TARGET, 'rb').read().decode('utf-8')
    crlf = '\r\n' in raw
    text = raw.replace('\r\n', '\n')
    s = text.index(START) + len(START)
    e = text.index(END, s) + 1
    rows = json.loads(text[s:e])
    by_date = {(r['year'], r['month'], r['day']): r for r in rows}

    changed = 0
    for week in jeonju_mwb_data.JEONJU_MWB_PROGRAMS:
        key, new = expected_row(week)
        d = datetime.date(key['year'], key['month'], key['day'])
        if d.isoformat() < args.from_date:
            continue
        row = by_date.get((key['year'], key['month'], key['day']))
        if row is None:
            print('NO ROW for', d, '(class date %s)' % week['meta']['classDate'])
            continue
        if row.get('special'):
            print('skip special row', d, row['special'])
            continue
        for field, value in new.items():
            if (row.get(field) or ([] if field.startswith('fs') else '')) != value:
                print('%s  %-15s %s  ->  %s' % (d, field, row.get(field), value))
                row[field] = value
                changed += 1
    print('differences:', changed)

    if args.apply and changed:
        body = json.dumps(rows, ensure_ascii=False, indent=2)
        body = '\n'.join(('  ' + ln if ln else ln) for ln in body.split('\n')).lstrip()
        out = text[:s] + body + text[e:]
        if crlf:
            out = out.replace('\n', '\r\n')
        open(TARGET, 'wb').write(out.encode('utf-8'))
        print('written', TARGET)


main()
