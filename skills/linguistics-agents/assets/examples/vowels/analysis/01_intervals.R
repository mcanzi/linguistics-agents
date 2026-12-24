source("R/tokens.R")
tokens <- read_tokens()
edges <- c(0, cumsum(tokens$duration) / 1000)
end <- tail(edges, 1)
intervals <- rbind(head(edges, -1), tail(edges, -1), sprintf('"%s"', tokens$token))
writeLines(c('File type = "ooTextFile short"', '"TextGrid"', "", "0", end, "<exists>", "1",
             '"IntervalTier"', '"vowels"', "0", end, nrow(tokens), as.vector(intervals)), "data/vowels.TextGrid")
