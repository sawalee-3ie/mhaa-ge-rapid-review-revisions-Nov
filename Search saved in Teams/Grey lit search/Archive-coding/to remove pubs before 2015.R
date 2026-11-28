install.packages("revtools")   # only once
library(revtools)

ris <- read_bibliography("who_publications_keyword_results.ris")

# Check the available columns
names(ris)

# Filter
ris <- ris[as.numeric(ris$year) >= 2015, ]

# Save
write_bibliography(ris, file = "who_publications_keyword_results_2015plus.ris")