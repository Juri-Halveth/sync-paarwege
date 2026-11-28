"""Check the archived class table against all state-renaming orbits."""
import csv
import io
import json
from itertools import permutations, product
from pathlib import Path

import paarzeugen as pair

OUT = Path(__file__).resolve().parent / "belege"
STATES = range(4)


def orbit(rows):
    variants = set()
    for names in permutations(STATES):
        new = [[0] * 4 for _ in rows]
        for i, row in enumerate(rows):
            for old, target in enumerate(row):
                new[i][names[old]] = names[target]
        variants.add(tuple(map(tuple, new)))
    return variants


def run():
    maps = list(product(STATES, repeat=4))
    seen = set()
    records = []
    misses = 0
    classes = [0, 0, 0]
    example = ((0, 0, 0, 3), (1, 3, 0, 2))
    example_counts = None
    for rows in product(maps, repeat=2):
        if rows in seen:
            continue
        family = orbit(rows)
        assert min(family) == rows and seen.isdisjoint(family)
        seen.update(family)
        # Independent of pair-path selection: shortest full-set BFS on this orbit.
        optimum = pair.shortest_reference(rows, STATES)
        tight = lost = 0
        for variant in family:
            result = pair.certify(variant, STATES)
            if result["status"] == "shortest":
                assert len(result["word"]) == optimum == result["bound"]
                tight += 1
                lost += result["baseline"] == "open"
        assert tight in (0, len(family))
        if tight:
            classes[0 if not lost else 2 if lost == tight else 1] += 1
        records.append(["".join(map(str, row)) for row in rows] +
                       [len(family), optimum, tight, lost])
        misses += lost
        if example in family:
            example_counts = [lost, len(family)]
    assert len(seen) == 65536 and misses == 2992
    assert classes == [1609, 153, 53] and example_counts == [12, 24]
    assert sum(r[-2] for r in records) == 42640
    assert ["0013","2033",24,3,24,24] in records
    robust = ((0,0,1,3),(2,0,3,3))
    checked = pair.certify(robust, STATES)
    assert (checked["first_pair_word"],checked["word"],checked["pair"]) == ("ABB","BBB",[1,3])
    assert pair.set_trace(robust,STATES,"BBB")[-1] == [3]
    assert pair.set_trace(robust,STATES,"ABB")[-1] == [2,3]
    buf = io.StringIO(newline="")
    writer = csv.writer(buf, lineterminator="\n")
    writer.writerow(["A_canonical", "B_canonical", "labelled_tables", "reset_length",
                     "tight_labelled_tables", "missed_tight_labelled_tables"])
    writer.writerows(records)
    assert (OUT / "klassen.csv").read_bytes() == buf.getvalue().encode()
    expected = json.loads((OUT / "klassen.json").read_bytes())
    observed = dict(population=len(seen), all_classes=len(records), tight_classes=sum(classes),
                    never_sometimes_always_missed=classes, example_missed_total=example_counts,
                    lost_labelled=misses)
    assert all(expected[key] == value for key, value in observed.items())
    print(observed)
