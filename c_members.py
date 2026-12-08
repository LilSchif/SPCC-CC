"""Member course-of-action plans: written recommendations (narrative/c_members_text.csv) plus figures refreshed from the latest minutes."""
import csv
COLS = ['member','full_name','role','rank','stance','record','approach','engage_on','lead_with','cautions','chamber_relationship','participation','majority_share',
        'biz_lead','biz_lead_max','biz_pushback','biz_pushback_max','closest','closest_share','farthest','farthest_share','coalition']
text = list(csv.DictReader(open('narrative/c_members_text.csv')))
b = {r['member']: r for r in csv.DictReader(open('out/b_members.csv'))}
p = {r['member']: r for r in csv.DictReader(open('out/m_profile.csv'))}
import json
from members import FULL, current
# only members serving as of the latest minutes get a plan; a new member without a written plan gets a placeholder row
last = max((v['date'] for v in json.load(open('out/votes.json'))), default='')
serving = current(last) or current()
by = {t['member']: t for t in text}
NA = 'NOT AVAILABLE: add a plan for her in c_members_text.csv.'
plan = sorted([by[m] for m in serving if m in by], key=lambda t: int(t['rank']) if str(t.get('rank', '')).isdigit() else 99)
for m in serving:
    if m not in by:
        plan.append(dict(member=m, full_name=FULL[m][0], role=FULL[m][1], rank=str(len(plan) + 1), stance='New member: plan not written yet',
                         record=NA, approach=NA, engage_on=NA, lead_with=NA, cautions=NA, chamber_relationship=NA))
for i, t in enumerate(plan, 1): t['rank'] = str(i)
out = []
for t in plan:
    m = t['member']; r = dict(t)
    for k in ['participation','majority_share','biz_lead','biz_lead_max','biz_pushback','biz_pushback_max','coalition']: r[k] = b.get(m, {}).get(k, '')
    for k in ['closest','closest_share','farthest','farthest_share']: r[k] = p.get(m, {}).get(k, '')
    out.append({k: r[k] for k in COLS})
with open('out/c_members.csv', 'w', newline='') as f:
    w = csv.DictWriter(f, fieldnames=COLS); w.writeheader(); w.writerows(out)
import shutil; shutil.copy('narrative/c_priorities.csv', 'out/c_priorities.csv')
