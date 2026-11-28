# ── Packages ───────────────────────────────────────────────────────────
library(jsonlite)
library(dplyr)
library(purrr)
library(tibble)
library(stringr)
library(readr)

# ── File path ──────────────────────────────────────────────────────────
json_path <- "C:/Users/Sawa/Documents/documents_all_en_only_en.json"

if (!file.exists(json_path)) {
  stop("JSON file not found. Check the file path.")
}

message("File found: ", json_path)

# ── Output files ───────────────────────────────────────────────────────
OUT_FULL <- "C:/Users/Sawa/Documents/ema_documents_keyword_results_FULL.csv"
OUT_COUNTS <- "C:/Users/Sawa/Documents/ema_keyword_match_counts.csv"

# ── Keywords ───────────────────────────────────────────────────────────
# IMPORTANT:
# Do not put a comma after the final keyword.

KEYWORDS <- c(
  "mental health artificial intelligence",
  "mental health generative AI",
  "mental health large language model",
  "mental health chatbot",
  "digital mental health",
  "digital",
  "chatbot"
)

# Choose one:
# "exact_phrase" = phrase must appear exactly
# "all_words"    = all words must appear somewhere in the document record
MATCH_MODE <- "all_words"

if (length(KEYWORDS) == 0) {
  stop("KEYWORDS is empty. Add at least one keyword.")
}

# ── Robust JSON reader ─────────────────────────────────────────────────
read_ema_json <- function(path) {
  
  message("Trying normal JSON parsing...")
  
  normal <- tryCatch(
    fromJSON(path, flatten = TRUE),
    error = function(e) e
  )
  
  if (!inherits(normal, "error")) {
    message("Successfully read as normal JSON.")
    return(normal)
  }
  
  message("Normal JSON parsing failed:")
  message(conditionMessage(normal))
  
  message("Trying to repair missing commas between JSON objects...")
  
  txt <- read_file(path)
  txt <- str_replace_all(txt, "\ufeff", "")
  txt <- str_trim(txt)
  
  # Fix adjacent JSON objects: } {  ->  },{
  txt_fixed <- str_replace_all(txt, "\\}\\s*\\{", "},{")
  
  # If not wrapped as array/object, wrap it
  if (!str_starts(txt_fixed, fixed("[")) && !str_starts(txt_fixed, fixed("{"))) {
    txt_fixed <- paste0("[", txt_fixed, "]")
  }
  
  repaired <- tryCatch(
    fromJSON(txt_fixed, flatten = TRUE),
    error = function(e) e
  )
  
  if (!inherits(repaired, "error")) {
    message("Successfully read after repairing JSON.")
    return(repaired)
  }
  
  stop(
    "Could not read the JSON file even after repair. Error:\n",
    conditionMessage(repaired)
  )
}

# ── Extract actual EMA document records ────────────────────────────────
extract_documents <- function(raw_json) {
  
  # Case 1: normal EMA structure: list with raw_json$data
  if (is.list(raw_json) && !is.data.frame(raw_json) && "data" %in% names(raw_json)) {
    
    d <- raw_json$data
    
    if (is.data.frame(d)) {
      return(as_tibble(d))
    }
    
    if (is.list(d)) {
      return(bind_rows(d))
    }
  }
  
  # Case 2: data frame with a list-column called data
  if (is.data.frame(raw_json) && "data" %in% names(raw_json)) {
    
    d <- raw_json$data
    
    if (is.list(d) && length(d) == 1) {
      d <- d[[1]]
    }
    
    if (is.data.frame(d)) {
      return(as_tibble(d))
    }
    
    if (is.list(d)) {
      return(bind_rows(d))
    }
  }
  
  # Case 3: already document-level data frame
  if (is.data.frame(raw_json)) {
    
    if (any(c("id", "name", "title", "document_url", "url") %in% names(raw_json))) {
      return(as_tibble(raw_json))
    }
  }
  
  stop("Could not extract document records from the JSON structure.")
}

# ── Read and extract records ───────────────────────────────────────────
raw_json <- read_ema_json(json_path)

documents <- extract_documents(raw_json)

message("Number of document records extracted: ", nrow(documents))
message("Columns found: ", paste(names(documents), collapse = ", "))

# ── Helper functions ───────────────────────────────────────────────────
cell_to_text <- function(x) {
  if (is.null(x) || length(x) == 0) return("")
  
  if (is.data.frame(x)) {
    x <- unlist(x, use.names = FALSE)
  }
  
  if (is.list(x)) {
    x <- unlist(x, use.names = FALSE)
  }
  
  x <- x[!is.na(x)]
  
  if (length(x) == 0) return("")
  
  str_squish(paste(as.character(x), collapse = " "))
}

col_to_text <- function(col) {
  map_chr(seq_along(col), ~ cell_to_text(col[[.x]]))
}

normalise_text <- function(x) {
  x |>
    str_to_lower() |>
    str_replace_all("[^a-z0-9]+", " ") |>
    str_squish()
}

# ── Flatten document records ───────────────────────────────────────────
message("Flattening document records...")

documents_flat <- documents |>
  mutate(across(everything(), col_to_text))

message("Creating searchable text...")

documents_search <- documents_flat |>
  mutate(
    search_text = do.call(paste, c(documents_flat, sep = " ")),
    search_text = normalise_text(search_text)
  )

# ── Keyword matching ───────────────────────────────────────────────────
message("Starting keyword matching...")

KEYWORDS_NORM <- normalise_text(KEYWORDS)

match_one_keyword_exact <- function(keyword_norm, texts) {
  
  message("Checking exact phrase keyword: ", keyword_norm)
  
  str_detect(texts, fixed(keyword_norm))
}

match_one_keyword_all_words <- function(keyword_norm, texts) {
  
  message("Checking all-words keyword: ", keyword_norm)
  
  words <- str_split(keyword_norm, "\\s+")[[1]]
  words <- words[words != ""]
  
  word_hits <- lapply(words, function(w) {
    str_detect(texts, regex(paste0("\\b", w, "\\b")))
  })
  
  Reduce(`&`, word_hits)
}

# Create one TRUE/FALSE vector per keyword
if (MATCH_MODE == "exact_phrase") {
  
  match_matrix <- map(
    KEYWORDS_NORM,
    ~ match_one_keyword_exact(.x, documents_search$search_text)
  )
  
} else if (MATCH_MODE == "all_words") {
  
  match_matrix <- map(
    KEYWORDS_NORM,
    ~ match_one_keyword_all_words(.x, documents_search$search_text)
  )
  
} else {
  stop("MATCH_MODE must be either 'exact_phrase' or 'all_words'.")
}

names(match_matrix) <- KEYWORDS

# ── Keyword match counts ───────────────────────────────────────────────
keyword_counts <- tibble(
  keyword = KEYWORDS,
  matched_records = map_int(match_matrix, sum)
)

print(keyword_counts)

write_csv(keyword_counts, OUT_COUNTS)

message("Saved keyword match counts to: ", OUT_COUNTS)

# ── Combine matched keywords per record ────────────────────────────────
message("Combining matched keywords...")

matched_keywords <- map_chr(seq_len(nrow(documents_search)), function(i) {
  hits <- map_lgl(match_matrix, ~ .x[i])
  paste(KEYWORDS[hits], collapse = "; ")
})

results_keyword <- documents_search |>
  mutate(matched_keywords = matched_keywords) |>
  filter(matched_keywords != "")

message("Finished keyword matching.")
message("Keyword-matched records: ", nrow(results_keyword))

# ── Build full output ──────────────────────────────────────────────────
results_full <- results_keyword |>
  select(matched_keywords, everything(), -search_text)

# Add publication year if first_published_date exists
if ("first_published_date" %in% names(results_full)) {
  results_full <- results_full |>
    mutate(publication_year = str_extract(first_published_date, "^\\d{4}"))
} else {
  results_full <- results_full |>
    mutate(publication_year = NA_character_)
}

# Add URL based on document_url if available
if ("document_url" %in% names(results_full)) {
  results_full <- results_full |>
    mutate(url = document_url)
} else if ("url" %in% names(results_full)) {
  results_full <- results_full |>
    mutate(url = url)
} else {
  results_full <- results_full |>
    mutate(url = NA_character_)
}

# Extract author/presenter from final parentheses in the name field, if available
if ("name" %in% names(results_full)) {
  results_full <- results_full |>
    mutate(author_or_presenter = str_match(name, "\\(([^()]*)\\)\\s*$")[, 2])
} else {
  results_full <- results_full |>
    mutate(author_or_presenter = NA_character_)
}

# Reorder useful fields to the front
front_cols <- c(
  "matched_keywords",
  "id",
  "name",
  "type",
  "medicine_name",
  "author_or_presenter",
  "publication_year",
  "first_published_date",
  "last_updated_date",
  "reference_number",
  "url",
  "document_url"
)

results_full <- results_full |>
  select(any_of(front_cols), everything())

# ── Save full output ───────────────────────────────────────────────────
write_csv(results_full, OUT_FULL)

message("Saved full results to: ", OUT_FULL)
message("Rows saved: ", nrow(results_full))

# ── Preview in R ───────────────────────────────────────────────────────
print(head(results_full, 20))
glimpse(results_full)