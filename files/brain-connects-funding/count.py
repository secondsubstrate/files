"""Offline replay of both downloads. Run in this directory."""
from collections import Counter
import csv
import re


def write(name, rows):
    with open(name, 'w', newline='') as out:
        w = csv.DictWriter(out, fieldnames=rows[0], lineterminator='\n')
        w.writeheader()
        w.writerows(rows)

rows = list(csv.DictReader(open('records.csv')))
assert len({r['appl_id'] for r in rows}) == len(rows)
starts = sorted((r for r in rows if r['ninds_order']), key=lambda r:int(r['ninds_order']))
cores = {r['core_project_num'] for r in starts}
assert len(cores) == len(starts) == 11
assert all(r['abstract_sha256'] and r['sources']=='screen+calls+cohort' for r in starts)
assert starts == sorted([r for r in rows if 'calls' in r['sources'] and r['fiscal_year']=='2023'],
                        key=lambda r:int(r['ninds_order']))
aims = {r['appl_id']:r for r in csv.DictReader(open('aims.csv'))}
assert set(aims) == {r['appl_id'] for r in starts}


def classify(r):
    core, num = r['core_project_num'], r['project_num']
    assert (core in cores) == ('cohort' in r['sources'])
    if core.startswith('Z'):
        return 'internal'
    if core not in cores:
        return 'other_core'
    if r['subproject_id']:
        return 'subproject'
    assert r['award_amount'] and int(r['award_amount']) > 0
    assert int(r['award_amount']) == float(r['ic_total'])
    if num.startswith('3') or re.search(r'S\d+$', num):
        return 'supplement'
    if num.startswith('7'):
        assert num == '7U01NS132353-02' and r['opportunity_number']=='PA-24-254'
        assert r['org']=='STANFORD UNIVERSITY' and r['pi'] and r['pi']==next(
            x['pi'] for x in starts if x['core_project_num']==core)
    else:
        assert num.startswith(('1','5')) and num.startswith('1') == bool(r['ninds_order'])
    return 'main'


for r in rows:
    r['category'] = classify(r)

main = [r for r in rows if r['category']=='main']
supp = [r for r in rows if r['category']=='supplement']
assert len({(r['core_project_num'],r['fiscal_year']) for r in main}) == len(main)
assert all('screen' in r['sources'] for r in main)
years = [str(y) for y in range(2023,2028)]
assert all(r['fiscal_year'] in years for r in main+supp)


def total(items):
    return sum(int(r['award_amount']) for r in items)


def year(items, fy):
    return [r for r in items if r['fiscal_year']==fy]


print('unique',len(rows), Counter(r['category'] for r in rows))
print('outside the original grants', sum(r['core_project_num'] not in cores for r in rows))
print('last fiscal year checked', years[-1], 'began 1 October', int(years[-1]) - 1)
print('responses',Counter(s for r in rows for s in r['sources'].split('+')))
print('FY main_n main_USD supp_n supp_USD combined_USD')
for fy in years:
    m, s = year(main,fy), year(supp,fy)
    print(fy,len(m),total(m) if m else 'NA',len(s),total(s),total(m+s) if m+s else 'NA')
print('all',len(main),total(main),len(supp),total(supp),total(main+supp))
forecast = 150_000_000
amount = total(main+supp)
print('forecast',forecast,'share',f'{100*amount/forecast:.2f}%','difference',amount-forecast)
print('subprojects excluded',total(r for r in rows if r['category']=='subproject'))
projects = []
for start in starts:
    core = start['core_project_num']
    records = [r for r in main if r['core_project_num']==core]
    last = max(records,key=lambda r:r['fiscal_year'])
    costs = {fy:total(year(records,fy)) if year(records,fy) else '' for fy in years}
    projects.append(dict(core=core, first_org=start['org'], latest_org=last['org'],
                         **costs, main_usd=total(records), initial_record_end=start['project_end_date'],
                         latest_record_end=last['project_end_date'], latest_id=last['appl_id'],
                         **aims[start['appl_id']]))
assert sum(p['main_usd'] for p in projects)==total(main)
for project in projects:
    for field, target in [('appl_id', 'abstract_url'), ('latest_id', 'latest_url')]:
        project[target] = 'https://reporter.nih.gov/project-details/' + project[field]
write('projects.csv',projects)
print('latest end',Counter(p['latest_record_end'] for p in projects))
print('timing', Counter(p['abstract_deadline'] for p in projects))
print('changed end',sum(p['latest_record_end']!=p['initial_record_end'] for p in projects))
print('award notices',min(r['award_notice_date'] for r in main),max(r['award_notice_date'] for r in main))
print('FY2025 U01 budget end',Counter(r['budget_end'] for r in year(main,'2025')
                                     if r['core_project_num'].startswith('U01')))
print('FY2026 mechanisms',Counter(r['core_project_num'][:3] for r in year(main,'2026')))
checks = {'10665380':('main',14497158),'11159346':('main',1970302),
          '10917205':('main',5648698),'11315307':('subproject',113492),
          '11315308':('subproject',483000)}
assert {r['appl_id']:(r['category'],int(r['award_amount'])) for r in rows
        if r['appl_id'] in checks} == checks
print('manual controls',checks)

# Source inputs from the announcement and the three funding opportunities.
terms = {'RFA-NS-22-047': 5, 'RFA-NS-22-048': 5, 'RFA-NS-22-049': 3}
print('2023 announcement: grants', len(starts), 'projection USD', forecast, 'over 5 years')
print('calls', len(terms), 'maximum years', terms)
print('plans by maximum years', Counter(terms[r['opportunity_number']] for r in starts))
tech = {r['core_project_num'] for r in starts if terms[r['opportunity_number']] == 3}
print('technology grants with later ends', sum(p['latest_record_end'] > p['initial_record_end']
                                               for p in projects if p['core'] in tech))
centres = cores - tech
print('centres with unchanged ends', sum(len({r['project_end_date'] for r in main
                                              if r['core_project_num'] == c}) == 1 for c in centres))
print('centre end dates', Counter(p['latest_record_end'] for p in projects if p['core'] in centres))
third = [r for r in year(main,'2025') if r['project_num'].endswith('-03')]
print('FY2025 third-year technology awards', sum(r['core_project_num'] in tech for r in third))
for p in projects:
    print(p['core'], p['latest_record_end'], p['abstract_deadline'], p['abstract_anchor'])

original = {r['appl_id']: r for r in rows if 'cohort' in r['sources']}
fresh = list(csv.DictReader(open('recheck.csv')))
assert len(fresh) == len(original) and {r['appl_id'] for r in fresh} == original.keys()
components = ('direct_cost_amt', 'indirect_cost_amt')
for r in fresh:
    assert all(v == original[r['appl_id']][k] for k, v in r.items() if k not in components)
print('Changed cost fields', [r['appl_id'] for r in fresh
                              if any(r[k] != original[r['appl_id']][k] for k in components)])
for date, items in [('20 December 2026', main), ('25 December 2026', [r for r in fresh if not r['subproject_id']])]:
    differences = [sum(int(r[k]) for k in components) - int(r['award_amount']) for r in items]
    print(date, 'awards', len(items), total(items), 'FY2027 records', len(year(items,'2027')))
    print('direct + indirect', total(items) + sum(differences), 'excess', sum(differences),
          'above', sum(d > 0 for d in differences), 'below', sum(d < 0 for d in differences))
