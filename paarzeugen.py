"""Tight pair bounds for reset words of complete binary automata.

All words act left to right. The full-subset reference is a separate BFS
using explicit Python sets. Running this file writes a deterministic JSON
report for all labelled four-state automata to standard output.
"""
from collections import Counter, deque
from itertools import combinations, combinations_with_replacement, product
import json


def check(condition, reason):
    if not condition:
        raise AssertionError(reason)


def validate(rows, start):
    if len(rows) != 2 or not rows[0] or len(rows[1]) != len(rows[0]):
        raise ValueError("Zwei vollständige gleich lange nichtleere Zeilen erforderlich.")
    n = len(rows[0])
    if any(type(q) is not int or not 0 <= q < n for row in rows for q in row):
        raise ValueError("Übergang außerhalb der Zustandstabelle.")
    if not start or any(type(q) is not int or not 0 <= q < n for q in start):
        raise ValueError("Eine gültige nichtleere Startmenge ist erforderlich.")


def active_image(active, row):
    image = 0
    while active:
        bit = active & -active
        image |= 1 << row[bit.bit_length()-1]
        active ^= bit
    return image


def mask_of(states):
    mask = 0
    for q in states:
        mask |= 1 << q
    return mask


def set_trace(rows, start, word):
    current = set(start)
    trace = [sorted(current)]
    for letter in word:
        current = {rows["AB".index(letter)][q] for q in current}
        trace.append(sorted(current))
    return trace


def shortest_reference(rows, start):
    initial = frozenset(start)
    seen = {initial}
    queue = deque([(initial, 0)])
    while queue:
        current, length = queue.popleft()
        if len(current) == 1:
            return length
        for row in rows:
            image = frozenset(row[q] for q in current)
            if image not in seen:
                seen.add(image)
                queue.append((image, length+1))
    return None


class PairIndex:
    def __init__(self, rows):
        states = range(len(rows[0]))
        pairs = list(combinations_with_replacement(states, 2))
        incoming = {p: [] for p in pairs}
        self.after = {}
        for p in pairs:
            images = [tuple(sorted((row[p[0]], row[p[1]]))) for row in rows]
            self.after[p] = images
            for symbol, target in enumerate(images):
                incoming[target].append((p, symbol))
        # Preserve the reference archive's tie policy: increasing diagonal,
        # lexicographic source pair, A before B, then first reverse discovery.
        self.distance = {(q,q): 0 for q in states}
        self.toward = {}
        frontier = deque(self.distance)
        while frontier:
            target = frontier.popleft()
            for p, symbol in incoming[target]:
                if p not in self.distance:
                    self.distance[p] = self.distance[target] + 1
                    self.toward[p] = (symbol, target)
                    frontier.append(p)

    def first_word(self, p):
        word = []
        while p in self.toward:
            symbol, p = self.toward[p]
            word.append("AB"[symbol])
        return "".join(word)


def find_tight_word(rows, start, pair, index):
    """Search every distinct viable context of shortest paths for one maximal pair.

    Remaining pair distance decreases on each edge. For the same pair and
    global image all remaining admissible continuations have the same effect.
    Prefixes reaching that context can share one predecessor for this search.
    """
    root = (pair, mask_of(start))
    previous = {root: None}
    queue = deque([root])
    popped = 0
    while queue:
        node = queue.popleft()
        popped += 1
        p, full = node
        d = index.distance[p]
        if d == 0 and full.bit_count() == 1:
            letters = []
            while previous[node] is not None:
                node, letter = previous[node]
                letters.append(letter)
            return "".join(reversed(letters)), popped, len(previous)
        if d == 0:
            continue
        for symbol, target in enumerate(index.after[p]):
            if index.distance.get(target) != d-1:
                continue
            context = (target, active_image(full, rows[symbol]))
            if context not in previous:
                previous[context] = (node, "AB"[symbol])
                queue.append(context)
    return None, popped, len(previous)


def certify(rows, start=None):
    """Report the certificate, or certify that the pair bound cannot be attained.

    With proper start subsets, absence at the bound leaves eventual reset
    existence undecided unless an unmergeable pair is exhibited.
    """
    if start is None:
        start = list(range(len(rows[0]))) if rows else []
    validate(rows, start)
    start = sorted(set(start))
    if len(start) == 1:
        return {"baseline":"shortest", "status":"shortest", "bound":0, "word":""}
    ix = PairIndex(rows)
    pairs = list(combinations(start, 2))
    for p in pairs:
        if p not in ix.distance:
            return {"baseline":"no_reset", "status":"no_reset", "unmergeable_pair":list(p)}
    bound = max(ix.distance[p] for p in pairs)
    hardest = [p for p in pairs if ix.distance[p] == bound]
    for p in hardest:
        word = ix.first_word(p)
        if len(set_trace(rows, start, word)[-1]) == 1:
            return {"baseline":"shortest", "status":"shortest", "word":word, "bound":bound, "pair":list(p)}
    # Any full reset at the bound is a shortest word for *every* hardest
    # pair. Thus the alternative path search needs only one such pair.
    p = hardest[0]
    word, popped, discovered = find_tight_word(rows, start, p, ix)
    return {"baseline":"open", "status":"strict_at_bound" if word is None else "shortest",
            "word":word, "bound":bound, "pair":list(p), "first_pair_word":ix.first_word(p),
            "contexts_popped":popped, "contexts_discovered":discovered}


def attached_example():
    rows = ((0,0,0,3),(1,3,0,2))
    full = range(4)
    result = certify(rows, full)
    pair = result["pair"]
    check(pair == [1,3] and result["bound"] == 3, "Falsche Paargrenze im Beispiel")
    words = {}
    for word in ("AAB","ABA","BAA","BBA"):
        words[word] = {"pair_trace":set_trace(rows,pair,word), "full_trace":set_trace(rows,full,word)}
    check(words["BBA"]["pair_trace"][-1] == words["ABA"]["pair_trace"][-1] == [0],
          "Die beiden lokalen Endzustände müssen übereinstimmen.")
    check(words["BBA"]["full_trace"][-1] == [0,3] and words["ABA"]["full_trace"][-1] == [0],
          "Falsche globale Wirkung.")
    return {"A":rows[0], "B":rows[1], "certificate":result, "words":words}


def rotation_probe(rows, states, bound):
    """Rotate the already-tried witness of each maximal pair through every phase.

    Deduplicate candidate words within this automaton, not across tables.
    A successful rotated word has length bound, so its optimality follows.
    """
    ix = PairIndex(rows)
    originals = {ix.first_word(p) for p in combinations(states,2) if ix.distance[p] == bound}
    candidates = {w[k:] + w[:k] for w in originals for k in range(1, len(w))} - originals
    return len(candidates), any(len(set_trace(rows,states,w)[-1]) == 1 for w in sorted(candidates))


def stronger_rotated_pair():
    rows = ((0,0,1,3),(0,2,0,1))
    result = certify(rows, range(4))
    pair = result["pair"]
    first, second = result["first_pair_word"], result["word"]
    check(result["bound"] == 3 and (pair, first, second) == ([1,3],"ABA","BAA"),
          "Unerwartetes Beispiel für die Rotation eines gespeicherten Paarzeugen")
    words = {w: {"pair_trace":set_trace(rows,pair,w), "full_trace":set_trace(rows,range(4),w)}
             for w in [first, second]}
    check(second == first[1:]+first[:1] and all(v["pair_trace"][-1] == [0] for v in words.values()),
          "Eine echte Rotation muss auch denselben lokalen Endzustand treffen")
    check(words[first]["full_trace"][-1] == [0,1] and words[second]["full_trace"][-1] == [0],
          "Die globale Endwirkung muss sich unterscheiden")
    return {"A":rows[0], "B":rows[1], "certificate":result, "words":words}


def run():
    maps = tuple(product(range(4), repeat=4))
    start = range(4)
    counts = Counter()
    gaps = Counter()
    histogram = Counter()
    for rows in product(maps, repeat=2):
        result = certify(rows, start)
        optimum = shortest_reference(rows, start)
        counts["automata"] += 1
        counts["baseline_" + result["baseline"]] += 1
        counts["new_" + result["status"]] += 1
        if result["baseline"] == "open":
            rotation_candidates, rotation_hit = rotation_probe(rows,start,result["bound"])
            counts["distinct_rotated_candidates_available_summed_over_open_machines"] += rotation_candidates
            counts["open_cases_certifiable_by_rotating_stored_maximal_pair_witnesses"] += int(rotation_hit)
            check(not rotation_hit or result["status"] == "shortest",
                  "Die vollständige alternative Wegsuche hat einen Rotationszeugen übersehen")
            counts["alternative_contexts_popped"] += result["contexts_popped"]
            counts["alternative_contexts_discovered"] += result["contexts_discovered"]
            counts["largest_context_search_discovered"] = max(counts["largest_context_search_discovered"],
                                                               result["contexts_discovered"])
        if result["status"] == "no_reset":
            p = result["unmergeable_pair"]
            check(optimum is None and shortest_reference(rows,p) is None, "Unerreichbarkeit falsch")
        elif result["status"] == "shortest":
            check(optimum == result["bound"] == len(result["word"]), "Minimalität falsch")
            check(len(set_trace(rows, start, result["word"])[-1]) == 1, "Zeuge falsch")
            if result["baseline"] == "open":
                counts["additional_shortest_certificates"] += 1
                histogram[optimum] += 1
        else:
            check(optimum is not None and optimum > result["bound"], "Strikte Untergrenze falsch")
            gaps[optimum-result["bound"]] += 1
    expected = {"automata":65536, "baseline_shortest":39648, "baseline_no_reset":14016,
                "baseline_open":11872, "new_shortest":42640, "new_no_reset":14016,
                "new_strict_at_bound":8880, "additional_shortest_certificates":2992}
    check(all(counts[k] == v for k,v in expected.items()), "Gesamtzahlen weichen ab")
    return {"scope":"All labelled complete binary four-state DFAs, full starting set, A before B",
            "baseline_source_archive_sha256":"8718148cba4ea0e391b6211975bb6ebe3c26df842d2e3be29cdd8b5fa8084768",
            "baseline_order":"Reverse BFS seeded on (0,0)..(3,3), incoming edges by lexicographic source pair then A,B; try each maximal pair.",
            "definitions":{"strict_at_bound":"No word resets at the lower bound; for this full-set trial the reference also gives the strictly larger optimum.",
                           "contexts":"An ordered-by-value state pair and the image of the entire start set. Counts refer only to formerly open cases."},
            "counts":dict(counts), "rescued_by_length":dict(sorted(histogram.items())),
            "strict_gap_reference_optimum_minus_bound":dict(sorted(gaps.items())),
            "attached_example":attached_example(), "same_pair_target_and_rotation":stronger_rotated_pair()}


if __name__ == "__main__":
    print(json.dumps(run(), ensure_ascii=True, indent=2))
