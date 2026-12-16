"""Measure agreement on the presence of a pitch accent by speaking style."""
import csv
from xml.etree import ElementTree as xml

from src.agreement import agreement

with open("data/raw/tobi_agreement.csv", encoding="utf-8", newline="") as source:
    results = list(agreement(csv.DictReader(source)))

paper = ["# Pitch accent agreement", "",
         "How often does a rule marking only the first word of each utterance as accented agree with",
         "two simulated coders? We counted each word once per comparison and treated every label",
         "except ‘none’ as an accent. Agreement measures consistency. Neither coder is a gold standard.", "",
         "| Style | Pair | Words | Agreement |", "|---|---|---:|---:|"]
with open("output/agreement.csv", "w", encoding="utf-8", newline="") as output:
    writer = csv.writer(output, lineterminator="\n")
    writer.writerow(["style", "first", "second", "words", "matches"])
    writer.writerows(results)

figure = xml.Element("svg", xmlns="http://www.w3.org/2000/svg", width="760", height=str(76 + 36 * len(results)),
                     style="font: 15px sans-serif; fill: #192d43")
xml.SubElement(figure, "rect", width="100%", height="100%", fill="white")
title = xml.SubElement(figure, "text", x="20", y="32", style="font-size: 18px")
title.text = "Agreement on accent presence by speaking style"
for index, (style, a, b, n, matched) in enumerate(results):
    pair = f"{a} versus {b}"
    rate = matched / n
    paper.append(f"| {style} | {pair} | {n} | {rate:.1%} |")
    row = xml.SubElement(figure, "g", transform=f"translate(0 {70 + 36 * index})")
    xml.SubElement(row, "text", x="20").text = style
    xml.SubElement(row, "text", x="144").text = pair
    for width, colour in (("300", "#e5edf0"), (f"{300 * rate:.1f}", "#137970")):
        xml.SubElement(row, "rect", x="366", y="-14", width=width, height="18", fill=colour)
    xml.SubElement(row, "text", x="680").text = f"{rate:.1%}"
xml.indent(figure)
xml.ElementTree(figure).write("figures/agreement.svg", encoding="utf-8")
with open("paper/paper.md", "w", encoding="utf-8", newline="") as manuscript:
    manuscript.write("\n".join(paper) + "\n")
