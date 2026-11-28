library(httr2)
library(dplyr)
library(purrr)
library(tibble)
library(stringr)
library(readr)

# ── Config ─────────────────────────────────────────────────────────────
API_BASE  <- "https://www.who.int/api/hubs/publications"
SITE_BASE <- "https://www.who.int/publications/i/item"

TOP       <- 50          # Safer than 100. Use 50 to reduce timeout risk.
MAX_PAGES <- NULL        # Set NULL for all pages; e.g. 5 for testing.
ORDER_BY  <- "PublicationDateAndTime desc"

OUT_ALL      <- "who_publications_all.csv"
OUT_KEYWORDS <- "who_publications_keyword_results.csv"

# Keywords to search locally after scraping all WHO publications
KEYWORDS <- c(
  "mental health artificial intelligence",
  "mental health generative AI",
  "mental health large language model",
  "mental health chatbot",
  "mental health",
  "digital",
  "digital mental health",
  "artificial intelligence",
  "generative AI",
  "large language model",
  "chatbot"
)

# ── Safe field extractors ──────────────────────────────────────────────
get1_chr <- function(x, default = NA_character_) {
  if (is.null(x) || length(x) == 0) return(default)
  if (is.list(x) && !is.data.frame(x)) x <- x[[1]]
  if (is.null(x) || length(x) == 0) return(default)
  x <- x[1]
  if (is.na(x)) default else as.character(x)
}

get1_int <- function(x, default = NA_integer_) {
  if (is.null(x) || length(x) == 0) return(default)
  if (is.list(x) && !is.data.frame(x)) x <- x[[1]]
  if (is.null(x) || length(x) == 0) return(default)
  x <- suppressWarnings(as.integer(x[1]))
  if (is.na(x)) default else x
}

clean_text <- function(x) {
  x <- get1_chr(x)
  if (is.na(x)) return(NA_character_)
  
  x |>
    str_replace_all("<[^>]+>", " ") |>
    str_replace_all("&nbsp;", " ") |>
    str_replace_all("&amp;", "&") |>
    str_squish()
}

make_who_url <- function(item_url) {
  item_url <- get1_chr(item_url)
  
  if (is.na(item_url) || item_url == "") {
    return(NA_character_)
  }
  
  item_url <- str_trim(item_url)
  
  if (str_detect(item_url, "^https?://")) {
    return(item_url)
  }
  
  item_url <- paste0("/", str_remove(item_url, "^/+"))
  paste0(SITE_BASE, item_url)
}

# ── Fetch one WHO API page safely ──────────────────────────────────────
fetch_api_page <- function(skip = 0, top = TOP, include_count = FALSE,
                           max_attempts = 6, timeout_seconds = 120) {
  
  message("Fetching skip = ", skip)
  
  for (attempt in seq_len(max_attempts)) {
    
    resp <- tryCatch(
      {
        request(API_BASE) |>
          req_url_query(
            `$skip` = skip,
            `$top` = top,
            `$orderby` = ORDER_BY,
            `$count` = if (include_count) "true" else NULL
          ) |>
          req_headers(
            `User-Agent` = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
            Accept = "application/json"
          ) |>
          req_timeout(timeout_seconds) |>
          req_perform()
      },
      error = function(e) {
        message("  Attempt ", attempt, " failed at skip = ", skip)
        message("  Error: ", conditionMessage(e))
        return(NULL)
      }
    )
    
    if (!is.null(resp)) {
      status <- resp_status(resp)
      message("  Status: ", status)
      
      if (status >= 200 && status < 300) {
        return(resp_body_json(resp, simplifyVector = FALSE))
      }
      
      message("  Non-success status: ", status)
    }
    
    wait_time <- min(10 * attempt, 60)
    message("  Waiting ", wait_time, " seconds before retrying...")
    Sys.sleep(wait_time)
  }
  
  message("  Failed completely at skip = ", skip)
  return(NULL)
}

# ── Parse one WHO API page ─────────────────────────────────────────────
parse_publications <- function(x) {
  
  if (is.null(x)) {
    return(tibble())
  }
  
  items <- x$value
  
  if (is.null(items) || length(items) == 0) {
    return(tibble())
  }
  
  map_dfr(items, function(item) {
    tibble(
      id = get1_chr(item$Id),
      title = get1_chr(item$Title),
      subtitle = get1_chr(item$Subtitle),
      publication_date = get1_chr(item$PublicationDateAndTime),
      formatted_date = get1_chr(item$FormatedDate),
      author = get1_chr(item$Editors),
      publication_type = get1_chr(item$Tag),
      isbn = get1_chr(item$ISBN),
      who_reference_number = get1_chr(item$WHOReferenceNumber),
      iris_id = get1_chr(item$IRISID),
      pages = get1_int(item$NumberOfPages),
      summary = clean_text(item$Summary),
      overview = clean_text(item$Overview),
      url = make_who_url(item$ItemDefaultUrl),
      download_url = get1_chr(item$DownloadUrl)
    )
  })
}

# ── Run scraper ────────────────────────────────────────────────────────
all_results <- list()
failed_skips <- c()

# First page with total count
first_page <- fetch_api_page(skip = 0, top = TOP, include_count = TRUE)

if (is.null(first_page)) {
  stop("First page failed. Try again later or check internet connection.")
}

total_expected <- if (!is.null(first_page$`@odata.count`)) {
  as.integer(first_page$`@odata.count`)
} else {
  NA_integer_
}

message("API reported total records: ", total_expected)

first_parsed <- parse_publications(first_page)
message("  Records parsed: ", nrow(first_parsed))

all_results[[1]] <- first_parsed

page_num <- 2
skip <- TOP

repeat {
  
  if (!is.null(MAX_PAGES) && page_num > MAX_PAGES) {
    message("Stopped because MAX_PAGES reached.")
    break
  }
  
  if (!is.na(total_expected) && skip >= total_expected) {
    message("Stopped because expected total reached.")
    break
  }
  
  raw_page <- fetch_api_page(skip = skip, top = TOP)
  
  if (is.null(raw_page)) {
    message("Skipping failed page: skip = ", skip)
    failed_skips <- c(failed_skips, skip)
    
    skip <- skip + TOP
    page_num <- page_num + 1
    
    Sys.sleep(10)
    next
  }
  
  parsed <- parse_publications(raw_page)
  message("  Records parsed: ", nrow(parsed))
  
  if (nrow(parsed) == 0) {
    message("No records returned. Stopping.")
    break
  }
  
  all_results[[page_num]] <- parsed
  
  # Save progress after every page
  progress_results <- bind_rows(all_results) |>
    distinct(id, .keep_all = TRUE)
  
  write_csv(progress_results, OUT_ALL)
  message("  Progress saved: ", nrow(progress_results), " unique records")
  
  if (nrow(parsed) < TOP) {
    message("Last partial page reached.")
    break
  }
  
  skip <- skip + TOP
  page_num <- page_num + 1
  
  # Be polite to the WHO server
  Sys.sleep(3)
}

# ── Combine and deduplicate ────────────────────────────────────────────
results_raw <- bind_rows(all_results)

results <- results_raw |>
  distinct(id, .keep_all = TRUE)

message("Done.")
message("Raw records scraped: ", nrow(results_raw))
message("Unique records after ID deduplication: ", nrow(results))
message("API expected records: ", total_expected)

if (length(failed_skips) > 0) {
  message("Failed skips: ", paste(failed_skips, collapse = ", "))
}

if (!is.na(total_expected) && nrow(results_raw) < total_expected) {
  warning("Scraped fewer records than expected. Some pages may have failed.")
}

glimpse(results)

write_csv(results, OUT_ALL)
message("Saved all records → ", OUT_ALL)

# ── Keyword filtering locally ──────────────────────────────────────────
keyword_pattern <- str_c(str_to_lower(KEYWORDS), collapse = "|")

results_keyword <- results |>
  mutate(
    search_text = str_to_lower(str_c(
      title,
      subtitle,
      summary,
      overview,
      publication_type,
      who_reference_number,
      sep = " "
    ))
  ) |>
  filter(str_detect(search_text, keyword_pattern)) |>
  select(-search_text)

message("Keyword-matched records: ", nrow(results_keyword))

write_csv(results_keyword, OUT_KEYWORDS)
message("Saved keyword results → ", OUT_KEYWORDS)

# View keyword results
glimpse(results_keyword)