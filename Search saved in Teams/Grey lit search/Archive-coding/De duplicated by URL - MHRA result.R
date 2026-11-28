library(dplyr)
library(readr)

govuk_results_dedup <- govuk_results |>
  distinct(url, .keep_all = TRUE)

write_csv(
  govuk_results_dedup,
  "Results-MHRA-govuk_mhra_keyword_results.csv"
)

message("Records before deduplication: ", nrow(govuk_results))
message("Records after deduplication: ", nrow(govuk_results_dedup))