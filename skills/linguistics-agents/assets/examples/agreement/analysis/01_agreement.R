# Count matching decisions about pitch accent presence for each speaking style and pair of coders.
words <- read.csv("data/raw/tobi_agreement.csv")
stopifnot(all(words$style %in% c("read", "spontaneous")))
labels <- data.frame(accent_1 = words$accent_1 != "none", accent_2 = words$accent_2 != "none",
                     rule = words$position == 1)
pairs <- combn(names(labels), 2)
groups <- split(labels, words$style)
results <- do.call(rbind, lapply(names(groups), \(style) {
  group <- groups[[style]]
  matches <- apply(pairs, 2, \(pair) sum(group[[pair[1]]] == group[[pair[2]]]))
  data.frame(style, first = pairs[1, ], second = pairs[2, ], words = nrow(group), matches)
}))
csv <- file("output/agreement.csv", "wb")
tryCatch(write.csv(results, csv, row.names = FALSE, quote = FALSE), finally = close(csv))

rate <- results$matches / results$words
percent <- sprintf("%.1f%%", 100 * rate)
pair <- paste(results$first, "versus", results$second)
paper <- c("# Pitch accent agreement", "",
           "How often does a rule marking only the first word of each utterance as accented agree with",
           "two simulated coders? We counted each word once per comparison and treated every label",
           "except ‘none’ as an accent. Agreement measures consistency. Neither coder is a gold standard.", "",
           "| Style | Pair | Words | Agreement |", "|---|---|---:|---:|",
           sprintf("| %s | %s | %d | %s |", results$style, pair, results$words, percent))
writeBin(charToRaw(enc2utf8(paste(c(paper, ""), collapse = "\n"))), "paper/paper.md")

bars <- rbind(
  sprintf('  <g transform="translate(0 %d)">', 34 + 36 * seq_along(rate)),
  sprintf('    <text x="20">%s</text>', results$style),
  sprintf('    <text x="144">%s</text>', pair),
  '    <rect x="366" y="-14" width="300" height="18" fill="#e5edf0" />',
  sprintf('    <rect x="366" y="-14" width="%.1f" height="18" fill="#137970" />', 300 * rate),
  sprintf('    <text x="680">%s</text>', percent),
  '  </g>'
)
svg <- c(sprintf('<svg xmlns="http://www.w3.org/2000/svg" width="760" height="%d" style="font: 15px sans-serif; fill: #192d43">',
                 76 + 36 * length(rate)),
         '  <rect width="100%" height="100%" fill="white" />',
         '  <text x="20" y="32" style="font-size: 18px">Agreement on accent presence by speaking style</text>',
         bars, '</svg>')
writeBin(charToRaw(paste(svg, collapse = "\n")), "figures/agreement.svg")
