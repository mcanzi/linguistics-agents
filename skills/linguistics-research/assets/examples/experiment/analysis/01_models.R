source("R/bars.R")
trials <- read.csv("data/raw/lexical_decision.csv")
sample_size <- function(x) {
  c(observations = nrow(x), participants = length(unique(x$participant)), items = length(unique(x$word)))
}
kept <- subset(trials, participant != "P01")
samples <- list(primary = kept, sensitivity = trials)
sizes <- lapply(samples, sample_size)
remaining <- sizes$primary
excluded <- sizes$sensitivity - remaining
write.csv(data.frame(rule = "training", t(excluded)), "output/exclusions.csv", row.names = FALSE)
fits <- lapply(samples, \(x) {
  model <- lme4::lmer(log(rt) ~ freq_c + (1 + freq_c | participant) + (1 | word), data = x)
  stopifnot(!lme4::isSingular(model), is.null(model@optinfo$conv$lme4$messages))
  model
})
fit <- fits$primary
estimates <- lapply(fits, \(model) coef(summary(model)))
write.csv(estimates$primary, "output/frequency.csv")
comparison <- do.call(rbind, lapply(names(samples), \(name) {
  slope <- estimates[[name]]["freq_c", ]
  estimate <- slope[["Estimate"]]
  data.frame(analysis = name, t(sizes[[name]]), estimate = estimate,
             se = slope[["Std. Error"]], change_pct = 100 * expm1(estimate))
}))
write.csv(comparison, "output/sensitivity.csv", row.names = FALSE)
changes <- setNames(sprintf("%.2f", comparison$change_pct), comparison$analysis)
write_bars("figures/sensitivity.svg", "Predicted decrease in response time per tenfold frequency increase",
           c("Without P01", "With P01"), -comparison$change_pct, "%")
