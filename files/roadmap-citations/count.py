"""Replay the article from the supplied OpenAlex metadata, offline."""
import csv
import hashlib
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent
AH, CS, NS = 'Arts and Humanities', 'Computer Science', 'Neuroscience'
if not __debug__:
    raise RuntimeError('Run without -O so the consistency checks are active.')


def read(name):
    with (ROOT / name).open(encoding='utf-8', newline='') as f:
        return list(csv.DictReader(f))


report, = read('report.csv')
print(report)
probe = read('probe.csv')
print('First page before the rule:', sum(r['field'] == AH for r in probe), 'of', len(probe), AH)

records = read('records.csv')
all_ids = {r['id'] for r in records}
assert len(all_ids) == len(records)
dated = {r['id']: r for r in records if r['year']}
years = range(2009, 2027)
assert all(int(r['year']) in years for r in dated.values())
print('Standard list:', len(records), 'undated:', len(records) - len(dated), 'dated:', len(dated))

# A component can point to an already counted book or share one with another component.
extra = {'component': set(), 'expansion': set()}
for link in read('links.csv'):
    target = link['counted_id'].split('/')[-1]
    assert str(target in all_ids) == link['already_in_default']
    if target not in all_ids:
        extra[link['kind']].add(target)
expanded, books = extra['expansion'], extra['component']
assert expanded.isdisjoint(books)
total = len(all_ids | expanded | books)
assert total == int(report['counter'])
print('Counter:', len(all_ids), '+', len(expanded), 'expanded +', len(books), 'books =', total)

fields = {r['field']: r['field_id'] for r in records}
assert all(fields[r['field']] == r['field_id'] for r in records)
table = []
print('Year / all /', AH, '/', CS, '/', NS, '(counts and rounded shares) / AH minus CS and NS')
for year in [*map(str, years), 'Total']:
    counts = Counter(r['field'] for r in dated.values() if year == 'Total' or r['year'] == year)
    n = sum(counts.values())
    for name, fid in sorted(fields.items()):
        k = counts[name]
        pct = f'{100*k/n:.4f}' if n else ''
        table.append(dict(year=year, field_id=fid, field=name, count=str(k),
                          denominator=str(n), percent=pct))
    gap = counts[AH] - counts[CS] - counts[NS]
    if year in ('2022', '2024'):
        print(year, 'AH vs CS + NS:', counts[AH], 'to', counts[CS] + counts[NS])
    print(year, n, *(f'{counts[f]} ({counts[f]/n:.0%})' if n else '–'
                     for f in (AH, CS, NS)), gap)
assert table == read('fields.csv'), 'Field table differs from records'
print('Total, ranked:', counts.most_common())
print('Arts and Humanities:', f'{counts[AH]/n:.1%}')
# Each transfer reduces the difference by two.
assert gap > 0 and gap % 2 == 0
print('Transfers for a tie:', gap // 2, 'for a reversal:', gap // 2 + 1)


def sample(ids):
    return sorted(ids, key=lambda i: hashlib.sha256(('Q-188|' + i).encode()).digest())[:25]


audit = read('audit.csv')
assert sample(all_ids) == sample(dated) == [a['id'] for a in audit]
print('Checks that differ:', sum(a['topic_check'] != a['field_check'] for a in audit), 'of', len(audit))
print('Second check, questionable labels by field:',
      Counter(dated[a['id']]['field'] for a in audit if a['field_check'] == 'questionable'))
for a in audit:
    if a['example_title']:
        print(a['id'], a['example_title'], dated[a['id']]['field'], a['topic_check'], a['field_check'])
