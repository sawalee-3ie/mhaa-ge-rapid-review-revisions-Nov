library(robotstxt)
library(dplyr)
library(purrr)
library(tibble)

sites <- tibble(
  organisation = c("WHO", "FDA", "MHRA", "EMA", "SAHPRA"),
  url = c(
    "https://www.who.int/publications",
    "https://www.fda.gov/medical-devices/digital-health-center-excellence",
    "https://www.gov.uk/search/all?organisations%5B%5D=medicines-and-healthcare-products-regulatory-agency",
    "https://www.ema.europa.eu/en/search",
    "https://www.sahpra.org.za/publications-and-updates/"
  )
)

check_robots <- function(url) {
  tryCatch(
    robotstxt::paths_allowed(url),
    error = function(e) NA
  )
}

scraping_check <- sites %>%
  mutate(
    allowed_by_robots = map_lgl(url, check_robots)
  )

scraping_check