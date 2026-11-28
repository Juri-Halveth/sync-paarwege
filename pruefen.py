"""Recompute the finite census and compare both tie-breaking orders."""
import json
from collections import deque
from itertools import product
from pathlib import Path

import klassen
import paarzeugen
import paarzielaudit
import rotationen
import rotationsaudit as audit


def letters_first(images):
    incoming = {pair: [] for pair in audit.PAIR_ORDER}
    for letter, table in zip("AB", images):
        for pair in audit.PAIR_ORDER:
            incoming[table[pair]].append((letter, pair))
    words = dict.fromkeys(audit.DIAGONAL, "")
    queue = deque(audit.DIAGONAL)
    while queue:
        target = queue.popleft()
        for letter, pair in incoming[target]:
            if pair not in words:
                words[pair] = letter + words[target]
                queue.append(pair)
    return words


def compare_orders():
    tables = [audit.image_table(row) for row in product(range(4), repeat=4)]
    missed = [0, 0]
    for images in product(tables, repeat=2):
        opt = audit.minimum_global(images)
        if opt is None:
            continue
        for i, rule in enumerate((audit.first_pair_words, letters_first)):
            words = rule(images)
            lower = max(len(words[p]) for p in audit.PAIRS)
            if opt == lower:
                candidates = {words[p] for p in audit.PAIRS if len(words[p]) == lower}
                if all(audit.act(images, audit.FULL, w).bit_count() > 1 for w in candidates):
                    missed[i] += 1
    print("Zusatzfälle: Vorgänger außen / Buchstabe außen =", *missed, flush=True)
    assert missed == [2992, 3036]


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Run without -O")
    root = Path(__file__).resolve().parent
    for module in (rotationen, paarzeugen, audit, paarzielaudit):
        expected = json.loads((root / "belege" / (module.__name__ + ".json")).read_bytes())
        assert json.loads(json.dumps(module.run())) == expected, module.__name__
        print(module.__name__, "OK", flush=True)
    klassen.run()
    compare_orders()
