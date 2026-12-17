source("R/tokens.R")
source("R/bars.R")
tokens <- read_tokens()
measures <- read.csv("output/intervals.csv")
stopifnot(identical(measures$token, tokens$token),
          all(abs(measures$duration_ms - tokens$duration) < 1e-5))
tokens$ms <- measures$duration_ms
means <- aggregate(ms ~ speaker + voicing, tokens, mean)
pairs <- reshape(means, idvar = "speaker", timevar = "voicing", direction = "wide")
differences <- pairs$ms.voiced - pairs$ms.voiceless
contrast <- mean(differences)
write.csv(means, "output/speakers.csv", row.names = FALSE)
write_bars("figures/duration.svg", "Mean vowel duration by speaker, voiced minus voiceless",
           pairs$speaker, differences, " ms")
