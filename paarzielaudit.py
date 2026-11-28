"""Prüft die Zielzustände bei scharfer, vom ersten Paarzeugen verfehlter Schranke.

Aufruf: python -B paarzielaudit.py. Die drei Wortvorräte ordnen nur die
Automaten. Innerhalb jeder Klasse werden sämtliche kürzesten Resetwörter und
alle ursprünglich gewählten Zeugen schwerster Paare auf Zielgleichheit geprüft.
"""

from collections import Counter
from itertools import product
import json
from pathlib import Path

from rotationsaudit import FULL, N, PAIRS, act, first_pair_words, image_table
from rotationsaudit import minimum_global, positions, rotations


ROT = "fixed_by_rotation"
ORD = "fixed_by_reordering_but_not_rotation"
NEW = "needs_different_letter_counts"
SAME = "at_least_one_shared_target"
DIFF = "target_change_required"


def exact_length_targets(images, depth):
    """Unabhängige Zielmengenprüfung durch Schichten, ohne Wortzeugen."""
    reachable = {FULL}
    for _ in range(depth):
        reachable = {table[mask] for mask in reachable for table in images}
    return {mask for mask in reachable if mask.bit_count() == 1}


def evaluate(images, hardest, words, depth):
    chosen = {words[pair] for pair in hardest}
    original_targets = {act(images, pair, words[pair]) for pair in hardest}
    assert all(mask.bit_count() == 1 for mask in original_targets)
    orbit = {shift for word in chosen for shift in rotations(word)}
    a_counts = {word.count("A") for word in chosen}
    targets = {}
    category = NEW
    for symbols in product("AB", repeat=depth):
        word = "".join(symbols)
        image = act(images, FULL, word)
        if image.bit_count() != 1:
            continue
        targets.setdefault(image, word)
        if word in orbit:
            category = ROT
        elif category == NEW and word.count("A") in a_counts:
            category = ORD
    assert targets and set(targets) == exact_length_targets(images, depth)
    shared = original_targets.intersection(targets)
    return category, SAME if shared else DIFF, original_targets, targets


def run():
    rows = list(product(range(N), repeat=N))
    tables = {row: image_table(row) for row in rows}
    cross = {category: Counter({SAME: 0, DIFF: 0}) for category in (ROT, ORD, NEW)}
    examples = {}
    tested = 0
    for a, b in product(rows, repeat=2):
        tested += 1
        images = tables[a], tables[b]
        shortest = minimum_global(images)
        if shortest is None:
            continue
        words = first_pair_words(images)
        lower = max(len(words[pair]) for pair in PAIRS)
        if lower != shortest:
            continue
        hardest = [pair for pair in PAIRS if len(words[pair]) == lower]
        if any(act(images, FULL, words[pair]).bit_count() == 1 for pair in hardest):
            continue
        category, endpoint_case, original_targets, targets = evaluate(images, hardest, words, lower)
        cross[category][endpoint_case] += 1
        if endpoint_case not in examples:
            examples[endpoint_case] = {
                "A": a, "B": b, "lower_bound": lower, "word_class": category,
                "original_hardest_pairs": [
                    {"pair": positions(pair), "word": words[pair],
                     "target": positions(act(images, pair, words[pair]))[0]}
                    for pair in hardest],
                "original_targets": sorted(positions(m)[0] for m in original_targets),
                "one_shortest_reset_per_attainable_target": [
                    {"target": positions(mask)[0], "word": word}
                    for mask, word in sorted(targets.items())],
            }
    reference_path = Path(__file__).resolve().parent / "belege" / "rotationsaudit.json"
    baseline = json.loads(reference_path.read_text(encoding="utf-8"))["counts"]
    totals = {key: sum(row[key] for row in cross.values()) for key in (SAME, DIFF)}
    assert tested == baseline["automata"] == 65536
    assert sum(totals.values()) == baseline["missed_tight"] == 2992
    assert all(sum(row.values()) == baseline[key] for key, row in cross.items())
    return {
        "scope": "Alle 65536 vollständigen binären Automaten auf 0,1,2,3 mit Startmenge Q. "
                 "Zielvergleich in den 2992 vom V7-Einzelzeugenverfahren übersehenen Fällen mit scharfer Paaruntergrenze.",
        "comparison": "Gemeinsames Ziel bedeutet eine nichtleere Schnittmenge der Ziele aller ursprünglich "
                      "gewählten Zeugen schwerster Paare mit den Endzuständen aller kürzesten globalen Resetwörter. "
                      "Die Wortvorratsklasse beschränkt diese Zielsuche nicht.",
        "checked_automata": tested, "missed_tight": sum(totals.values()), "totals": totals,
        "by_word_class": cross, "first_examples": examples,
    }


if __name__ == "__main__":
    print(json.dumps(run(), ensure_ascii=False, indent=2))
