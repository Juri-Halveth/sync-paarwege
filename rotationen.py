"""Rotationsversuche an drei vollständigen deterministischen Vierzustandsautomaten."""
from collections import deque
from itertools import permutations, product
import json


Q = (0, 1, 2, 3)
CERNY = {"A": (1, 2, 3, 0), "B": (0, 1, 2, 0)}
ANDERER = {"A": (0, 0, 0, 3), "B": (1, 3, 0, 2)}
PAARAUTOMAT = {"A": (0, 0, 1, 3), "B": (0, 2, 0, 1)}


def require(condition, message):
    if not condition:
        raise AssertionError(message)


def pointwise(table, word):
    """Der i-te Eintrag ist der Endzustand des einzelnen Startzustands i."""
    points = list(Q)
    for symbol in word:
        points = [table[symbol][q] for q in points]
    return points


def trace(table, word, start=Q):
    active = set(start)
    path = [sorted(active)]
    for symbol in word:
        active = {table[symbol][q] for q in active}
        path.append(sorted(active))
    return path


def shortest(table, start=Q):
    full = frozenset(start)
    queue = deque([(full, "")])
    seen = {full}
    while queue:
        active, word = queue.popleft()
        if len(active) == 1:
            return word
        for symbol in ("A", "B"):
            following = frozenset(table[symbol][q] for q in active)
            if following not in seen:
                seen.add(following)
                queue.append((following, word + symbol))
    return None


def renamed(table, labels):
    """Zustand q bekommt das neue Etikett labels[q]."""
    result = {}
    for symbol, row in table.items():
        targets = [None] * len(row)
        for old, target in enumerate(row):
            targets[labels[old]] = labels[target]
        result[symbol] = targets
    return result


def verify_relabellings(table, word, ends):
    count = 0
    for labels in permutations(Q):
        image = pointwise(renamed(table, labels), word)
        require([image[labels[q]] for q in Q] == [labels[q] for q in ends], "Umbenennung inkonsistent")
        count += 1
    return count


def orbit(table, original):
    minimum = shortest(table)
    require(minimum is not None, "Für diesen Testautomaten wird ein Resetwort erwartet")
    minima = []
    words_checked = 0
    for length in range(len(minimum)+1):
        for chars in product("AB", repeat=length):
            word = "".join(chars)
            words_checked += 1
            if len(set(pointwise(table, word))) == 1:
                require(length == len(minimum), "Kürzerer Reset bei direkter Wortprüfung gefunden")
                minima.append(word)
    require(minimum in minima, "Zeuge fehlt in Wortprüfung")
    rotations = []
    for cut in range(len(original)):
        word = original[cut:] + original[:cut]
        path = trace(table, word)
        points = pointwise(table, word)
        final = sorted(set(points))
        require(final == path[-1], "Mengenlauf und punktweise Fortsetzung weichen ab")
        twice = sorted(set(pointwise(table, word * 2)))
        require(len(twice) == 1, "Die zweimal gelesene Drehung sollte synchronisieren")
        rotations.append({"left_shift":cut, "word":word, "image_path":path, "pointwise":points,
                          "rank":len(final), "reset":len(final) == 1, "image_after_two_copies":twice,
                          "checked_state_relabellings":verify_relabellings(table, word, points)})
    return {"start":list(Q), "table":table, "word":original, "rotations":rotations,
            "shortest_length":len(minimum), "all_shortest_reset_words":minima,
            "words_checked_from_empty_through_shortest_length":words_checked}


def run():
    small = orbit(ANDERER, "AAB")
    classic = orbit(CERNY, "BAAABAAAB")
    pair = (1, 3)
    paired = orbit(PAARAUTOMAT, "ABA")
    paired["pair_start"] = list(pair)
    paired["shortest_pair_length"] = len(shortest(PAARAUTOMAT, pair))
    for rotation in paired["rotations"]:
        path = trace(PAARAUTOMAT, rotation["word"], pair)
        require(path[-1] == sorted({rotation["pointwise"][q] for q in pair}), "Lokales Bild weicht ab")
        rotation["pair_image_path"] = path
    require(paired["shortest_pair_length"] == paired["shortest_length"] == 3, "Paargrenze abweichend")
    require([(r["pair_image_path"][-1], r["image_path"][-1]) for r in paired["rotations"]]
            == [([0], [0, 1]), ([0], [0]), ([0, 1], [0, 1])], "Paar- oder Gesamtbild abweichend")
    require([r["pointwise"] for r in small["rotations"]] == [[1,1,1,2],[0,0,0,0],[0,3,0,0]],
            "Dreierbeispiel weicht ab")
    require(small["all_shortest_reset_words"] == ["ABA"], "Unerwartete minimale Wörter")
    require(classic["all_shortest_reset_words"] == ["BAAABAAAB"], "Unerwartete minimale Wörter")
    require([r["rank"] for r in classic["rotations"]] == [1] + [2]*8, "Abweichende Ränge")
    return {"convention":"Vollständige DFA, volle Startmenge, zunächst der linke Buchstabe.",
            "three_letters":small, "classic_cerny":classic, "pair_vs_full":paired,
            "factor_argument":"Falls uv die Gesamtmenge synchronisiert, synchronisiert (vu)(vu)=v(uv)u ebenfalls die Gesamtmenge."}


if __name__ == "__main__":
    print(json.dumps(run(), ensure_ascii=True, indent=2))
