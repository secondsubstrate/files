# Count MeVP9 and DNp20 neurons per side in the male CNS graph built by connectome_full.py.
from connectome_full import load_full
c = load_full()
for t in ["MeVP9", "DNp20"]:
    print(t, "L", len(c.ids_of(t, "L")), "R", len(c.ids_of(t, "R")))
