"""Aggregate completeness only. No shuffled row, code or key required."""
import hashlib
from pathlib import Path
import sys
import pyreadstat

path = Path(sys.argv[1])
if hashlib.sha256(path.read_bytes()).hexdigest() != '332ab992c30a45a3200ac9d342b154119f30fb3ff6f4c87d54e2569c984bb227':
    sys.exit('Unexpected source')
data, meta = pyreadstat.read_sav(str(path), usecols=['Q6a', 'Q6b'], apply_value_formats=True)
assert len(data) == 82 and data.Q6a.notna().all()
print('choice,total,nonblank,blank')
for name, rows in data.groupby('Q6a', observed=True):
    filled = rows.Q6b.fillna('').str.strip().ne('').sum()
    print(name, len(rows), filled, len(rows)-filled, sep=',')
