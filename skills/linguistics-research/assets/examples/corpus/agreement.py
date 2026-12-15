"""Measure agreement on the presence of a pitch accent by speaking style."""
import csv
from collections import defaultdict
from itertools import combinations
from pathlib import Path

counts = defaultdict(list)
with open("data/tobi_agreement.csv", encoding="utf-8", newline="") as source:
    for row in csv.DictReader(source):
        labels = {coder: row[coder] != "none" for coder in ("accent_1", "accent_2")}
        labels["rule"] = int(row["position"]) == 1
        for a, b in combinations(labels, 2):
            counts[row["style"], a, b].append(labels[a] == labels[b])

paper = ["# Pitch accent agreement", "",
         "How often does a rule marking only the first word of each utterance as accented agree with",
         "two simulated coders? We counted each word once per comparison and treated every label",
         "except ‘none’ as an accent. Agreement measures consistency. Neither coder is a gold standard.", "",
         "| Style | Pair | Words | Agreement |", "|---|---|---:|---:|"]
with open("output/agreement.csv", "w", encoding="utf-8", newline="") as output:
    writer = csv.writer(output, lineterminator="\n")
    writer.writerow(["style", "first", "second", "words", "matches"])
    for (style, a, b), values in sorted(counts.items()):
        n = len(values)
        matched = sum(values)
        writer.writerow([style, a, b, n, matched])
        paper.append(f"| {style} | {a} versus {b} | {n} | {matched / n:.1%} |")
Path("paper.md").write_text("\n".join(paper) + "\n", encoding="utf-8")
