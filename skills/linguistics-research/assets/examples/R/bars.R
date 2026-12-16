write_bars <- function(path, title, labels, values, unit) {
  stopifnot(length(labels) == length(values), all(values >= 0), max(values) > 0)
  y <- 34 * seq_along(values) + 32
  width <- round(400 * values / max(values))
  writeLines(c(
    sprintf('<svg xmlns="http://www.w3.org/2000/svg" width="640" height="%d">', max(y) + 32),
    '<rect width="100%" height="100%" fill="white"/>',
    '<g font-family="sans-serif" font-size="15" fill="#192d43">',
    sprintf('<text x="20" y="31" font-size="18">%s</text>', title),
    sprintf('<text x="20" y="%d">%s</text>', y, labels),
    sprintf('<rect x="136" y="%d" width="%d" height="18" fill="#137970"/>', y - 14, width),
    sprintf('<text x="%d" y="%d">%.2f%s</text>', 146 + width, y, values, unit),
    '</g></svg>'
  ), path)
}
