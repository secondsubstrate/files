"""Run in this folder with Python 3.10+ to reproduce counts.csv."""
from collections import Counter
import csv
import sys


def either(values):
    values = set(values)
    assert values and values <= {'pass', 'fail', 'unknown'}
    return 'pass' if 'pass' in values else 'unknown' if 'unknown' in values else 'fail'


def counts(items):
    for scenario in ('pooled', 'split', 'printed_form'):
        for selection in ('main', 'any'):
            units = {}
            for item in items:
                if selection == 'main' and item['main'] != 'yes':
                    continue
                results = {k: item[k] for k in ('menu', 'strict', 'field', 'released')}
                if item['id'] == 'A8b':
                    if scenario == 'printed_form':
                        # Apply the complete Appendix G menus and routing.
                        results.update(menu='fail', strict='fail', field='fail')
                    if scenario == 'split':
                        # A pooled chart supplies no separate result by stage.
                        results['released'] = 'unknown'
                results['either'] = either([results['menu'], results['field']])
                units.setdefault(item['id'], []).append(results)
            assert set(units) == {'A8a', 'A8b'}
            if scenario == 'split':
                units['second_stage'] = units['A8b']
            for test in ('menu', 'strict', 'field', 'either', 'released'):
                c = Counter(either(r[test] for r in rows) for rows in units.values())
                n, p, u = len(units), c['pass'], c['unknown']
                yield (scenario, selection, test, n, p, c['fail'], u, p, p+u,
                       f'{p}/{n-u}' if n > u else 'undefined')


if __name__ == '__main__':
    writer = csv.writer(sys.stdout, lineterminator='\n')
    writer.writerow('scenario selection test n pass fail unknown low high pass_over_resolved'.split())
    with open('items.csv', encoding='utf8') as f:
        writer.writerows(counts(list(csv.DictReader(f))))
