"""Prüft drei Wortvorräte für das feste ursprüngliche V7-Paarzertifikat.

Vollständige deterministische A/B-Automaten mit vier beschrifteten Zuständen,
Startmenge 0..3. Nur die 2.992 übersehenen Fälle mit scharfer Paargrenze
werden auf neue Wortvorräte untersucht. Python-Standardbibliothek, ohne
Import des ursprünglichen Verfahrens oder des V8-DAG-Verfahrens.
"""
from collections import Counter, deque
from itertools import combinations_with_replacement, product
import json


N = 4
FULL = (1 << N) - 1
DIAGONAL = [1 << q for q in range(N)]
PAIR_ORDER = [(1 << p) | (1 << q) for p, q in combinations_with_replacement(range(N), 2)]
PAIRS = [mask for mask in PAIR_ORDER if mask.bit_count() == 2]


def image_table(row):
    return tuple(sum(1 << target for target in {row[q] for q in range(N) if mask & 1 << q})
                 for mask in range(FULL+1))


def act(images, start, word):
    for symbol in word:
        start = images[ord(symbol) - ord("A")][start]
    return start


def minimum_global(images):
    queue = deque([(FULL, 0)])
    seen = {FULL}
    while queue:
        origin, depth = queue.popleft()
        if origin.bit_count() == 1:
            return depth
        for table in images:
            child = table[origin]
            if child not in seen:
                seen.add(child)
                queue.append((child, depth+1))
    return None


def first_pair_words(images):
    # Reproduce the specified order of the V7 reverse BFS exactly.
    incoming = {origin: [] for origin in PAIR_ORDER}
    for origin in PAIR_ORDER:
        for symbol, table in zip("AB", images):
            incoming[table[origin]].append((symbol, origin))
    words = {q:"" for q in DIAGONAL}
    queue = deque(DIAGONAL)
    while queue:
        target = queue.popleft()
        for symbol, origin in incoming[target]:
            if origin not in words:
                words[origin] = symbol + words[target]
                queue.append(origin)
    return words


def rotations(word):
    return {word[i:] + word[:i] for i in range(len(word))}


def positions(mask):
    return [q for q in range(N) if mask & (1 << q)]


def run():
    rows = list(product(range(N), repeat=N))
    tables = {row: image_table(row) for row in rows}
    counts = Counter()
    sample = {}
    for a,b in product(rows, repeat=2):
        counts["automata"] += 1
        images = tables[a],tables[b]
        full_length = minimum_global(images)
        words = first_pair_words(images)
        if any(p not in words for p in PAIRS):
            assert full_length is None
            counts["unmergeable_pair"] += 1
            continue
        lower = max(len(words[p]) for p in PAIRS)
        assert full_length is not None and full_length >= lower
        hardest = [p for p in PAIRS if len(words[p]) == lower]
        candidates = {words[p] for p in hardest}
        if any(act(images, FULL, w).bit_count() == 1 for w in candidates):
            assert full_length == lower
            counts["original_success"] += 1
            continue
        if full_length > lower:
            counts["strict_lower_bound_gap"] += 1
            continue
        counts["missed_tight"] += 1
        orbit = {shift for w in candidates for shift in rotations(w)}
        profiles = {w.count("A") for w in candidates}
        winners = []
        for combo in product("AB", repeat=lower):
            w = "".join(combo)
            if act(images, FULL, w).bit_count() == 1:
                winners.append(w)
        assert winners
        rotated = next((w for w in winners if w in orbit), None)
        permuted = next((w for w in winners if w.count("A") in profiles), None)
        if rotated is not None:
            category, chosen = "fixed_by_rotation",rotated
        elif permuted is not None:
            category, chosen = "fixed_by_reordering_but_not_rotation",permuted
        else:
            category, chosen = "needs_different_letter_counts",winners[0]
        counts[category] += 1
        if category not in sample:
            sample[category] = {
                "A":list(a), "B":list(b), "lower_bound": lower, "shortest_winner":chosen,
                "chosen_initially":[{"pair":positions(p), "word":words[p], "global_image":positions(act(images,FULL,words[p])),
                                     "pair_image":positions(act(images,p,words[p])),
                                     "pair_image_of_new_word":positions(act(images,p,chosen))} for p in hardest],
                "rotations_of_original_candidates":sorted(orbit),
                "original_A_counts":sorted(profiles),
                "global_image_of_winner":positions(act(images,FULL,chosen))}
    assert counts["missed_tight"] == (counts["fixed_by_rotation"]
            + counts["fixed_by_reordering_but_not_rotation"] + counts["needs_different_letter_counts"])
    assert counts["automata"] == sum(counts[key] for key in
            ("original_success","unmergeable_pair","strict_lower_bound_gap","missed_tight"))
    return {"scope":"Alle beschrifteten binären Vierzustandsautomaten mit voller Startmenge. "
            "Rotationen und Umordnungen sämtlicher ursprünglicher Wörter für Paare maximaler Distanz.",
            "counts":dict(counts), "first_examples":sample}


if __name__ == "__main__":
    print(json.dumps(run(),ensure_ascii=False,indent=2))
