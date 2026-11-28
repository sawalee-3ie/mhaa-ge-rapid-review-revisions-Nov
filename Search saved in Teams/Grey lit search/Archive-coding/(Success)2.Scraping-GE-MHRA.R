library(rvest)
library(dplyr)
library(purrr)
library(tibble)
library(stringr)
library(readr)

keywords <- c(
  "mental health artificial intelligence",
  "mental health generative AI",
  "mental health large language model",
  "mental health chatbot",
  "digital mental health"
)

clean_text <- function(x) {
  x |>
    str_replace_all("\\s+", " ") |>
    str_squish()
}

build_govuk_url <- function(keyword, page = 1) {
  paste0(
    "https://www.gov.uk/search/all?",
    "keywords=", URLencode(keyword, reserved = TRUE),
    "&organisations%5B%5D=medicines-and-healthcare-products-regulatory-agency",
    "&order=updated-newest",
    "&parent=medicines-and-healthcare-products-regulatory-agency",
    "&page=", page
  )
}

scrape_govuk_page <- function(keyword, page = 1) {
  url <- build_govuk_url(keyword, page)
  message("Searching GOV.UK/MHRA: ", keyword, " | page ", page)
  Sys.sleep(1)
  
  html <- tryCatch(read_html(url), error = function(e) NULL)
  
  if (is.null(html)) {
    return(tibble(
      keyword = keyword,
      page = page,
      title = NA_character_,
      url = NA_character_,
      summary = NA_character_,
      date = NA_character_,
      content_type = NA_character_,
      search_url = url,
      note = "Could not read page"
    ))
  }
  
  items <- html |> html_elements(".gem-c-document-list__item")
  
  if (length(items) == 0) {
    return(tibble(
      keyword = keyword,
      page = page,
      title = NA_character_,
      url = NA_character_,
      summary = NA_character_,
      date = NA_character_,
      content_type = NA_character_,
      search_url = url,
      note = "No results"
    ))
  }
  
  map_dfr(items, function(item) {
    title <- item |>
      html_element(".gem-c-document-list__item-title a") |>
      html_text2() |>
      clean_text()
    
    link <- item |>
      html_element(".gem-c-document-list__item-title a") |>
      html_attr("href")
    
    summary <- item |>
      html_element(".gem-c-document-list__item-description") |>
      html_text2()
    
    date <- item |>
      html_element("time") |>
      html_attr("datetime")
    
    metadata <- item |>
      html_elements(".gem-c-document-list__attribute") |>
      html_text2() |>
      paste(collapse = " | ") |>
      clean_text()
    
    tibble(
      keyword = keyword,
      page = page,
      title = title,
      url = url_absolute(link, "https://www.gov.uk"),
      summary = clean_text(summary),
      date = date,
      content_type = metadata,
      search_url = url,
      note = "GOV.UK search result"
    )
  })
}

scrape_govuk_keyword <- function(keyword, max_pages = 90) {
  results <- map_dfr(1:max_pages, function(p) {
    scrape_govuk_page(keyword, p)
  })
  
  results |>
    filter(!is.na(url), url != "") |>
    distinct(keyword, title, url, .keep_all = TRUE)
}

govuk_mhra_results <- map_dfr(keywords, function(k) {
  scrape_govuk_keyword(k, max_pages = 10)
}) |>
  distinct(keyword, title, url, .keep_all = TRUE) |>
  arrange(keyword, desc(date), title)

message("Total extracted results: ", nrow(govuk_mhra_results))

print(govuk_mhra_results, n = 100)

write_csv(govuk_mhra_results, "govuk_mhra_keyword_results.csv")

message("Saved → govuk_mhra_keyword_results.csv")