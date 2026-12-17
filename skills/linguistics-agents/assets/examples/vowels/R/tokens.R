read_tokens <- function() {
  tokens <- read.csv("data/raw/vowel_duration.csv")
  stopifnot(all(tokens$duration > 0))
  tokens$token <- paste(tokens$speaker, tokens$word, sep = "_")
  tokens
}
