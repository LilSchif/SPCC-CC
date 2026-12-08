"""The council member list, read from narrative/members.csv (one row per member).

Every pipeline step and the site build use this file, so a new council member is added by adding one row.
Columns: member (last name exactly as the minutes print it), full_name, title, ward, color (#hex),
term_start and term_end (YYYY-MM-DD; blank = no limit), chamber_champion (yes for the Chamber's endorsed partner).
"""
import csv, os, re

_HERE = os.path.dirname(os.path.abspath(__file__))
_CANDIDATES = [os.path.join('narrative', 'members.csv'),                      # pipeline steps run from build/
               os.path.join(_HERE, '..', 'narrative', 'members.csv'),          # run from the project (pipeline/ or build/scripts/)
               os.path.join(_HERE, 'members.csv')]
FALLBACK = [('Noecker', 'Rebecca Noecker', 'Council President', '2', '#f15a25'), ('Yang', 'Nelsie Yang', 'Council Vice President', '6', '#6aaed6'),
            ('Kim', 'HwaJeong Kim', 'Councilmember', '5', '#e0a030'), ('Bowie', 'Anika Bowie', 'Councilmember', '1', '#2f6eb5'),
            ('Jost', 'Saura Jost', 'Councilmember', '3', '#1f8a78'), ('Johnson', 'Cheniqua Johnson', 'Councilmember', '7', '#8c8577'),
            ('Coleman', 'Molly Coleman', 'Councilmember', '4', '#b5658f')]
SPARE_COLORS = ['#5b2a86', '#c9400c', '#2b7a4b', '#a0527a', '#3d6f99', '#7a6a2b']


def _load():
    for p in _CANDIDATES:
        if os.path.isfile(p):
            rows = []
            for r in csv.DictReader(open(p, encoding='utf-8-sig')):
                r = {k.strip().lower(): (v or '').strip() for k, v in r.items() if k}
                if not re.fullmatch(r"[A-Z][A-Za-z'’-]+", r.get('member', '')):
                    continue  # skip blank or malformed rows
                rows.append(r)
            if rows:
                return rows
    return [dict(member=m, full_name=f, title=t, ward=w, color=c, term_start='', term_end='', chamber_champion='yes' if m == 'Coleman' else '') for m, f, t, w, c in FALLBACK]


ROWS = _load()
for i, r in enumerate(ROWS):
    if not re.fullmatch(r'#[0-9a-fA-F]{6}', r.get('color', '')):
        r['color'] = SPARE_COLORS[i % len(SPARE_COLORS)]
    r['title'] = r.get('title') or 'Councilmember'
    r['full_name'] = r.get('full_name') or r['member']

M = [r['member'] for r in ROWS]                                   # everyone who served in the period covered
FULL = {r['member']: (r['full_name'], r['title']) for r in ROWS}
WARD = {r['member']: r.get('ward', '') for r in ROWS}
COLOR = {r['member']: r['color'] for r in ROWS}
CHAMPIONS = [r['member'] for r in ROWS if r.get('chamber_champion', '').lower() in ('yes', 'y', 'true', '1', 'x')]
TERM = {r['member']: (r.get('term_start', ''), r.get('term_end', '')) for r in ROWS}


def current(on_date=''):
    """Members whose term covers on_date (YYYY-MM-DD); with no date, everyone without an end date."""
    out = []
    for m in M:
        s, e = TERM[m]
        if on_date:
            if s and on_date < s: continue
            if e and on_date > e: continue
        elif e:
            continue
        out.append(m)
    return out
