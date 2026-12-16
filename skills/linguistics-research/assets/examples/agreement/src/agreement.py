"""Count matching accent decisions for each pair of labels and speaking style."""
from collections import defaultdict
from itertools import combinations


def agreement(rows):
    counts = defaultdict(list)
    for row in rows:
        labels = {coder: row[coder] != "none" for coder in ("accent_1", "accent_2")}
        labels["rule"] = int(row["position"]) == 1
        for a, b in combinations(labels, 2):
            counts[row["style"], a, b].append(labels[a] == labels[b])
    for (style, a, b), values in sorted(counts.items()):
        yield style, a, b, len(values), sum(values)
