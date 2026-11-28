
library(chromote)
library(jsonlite)
library(dplyr)
library(tibble)
library(readr)

keyword <- "digital"
listview_id <- "listView-7cf22fbc-aa24-4ca3-a802-a5d6ae305830"

b <- ChromoteSession$new()
b$Page$navigate("https://www.who.int/publications/i")
Sys.sleep(10)

# Trigger WHO/Kendo search properly
search_js <- paste0("
(() => {
  const input = $('#global-filter');
  input.val('", keyword, "');
  input.trigger('input');
  input.trigger('change');
  input.trigger($.Event('keyup', { keyCode: 13, which: 13 }));
  input.trigger($.Event('keydown', { keyCode: 13, which: 13 }));
})();
")

b$Runtime$evaluate(search_js)
Sys.sleep(10)

# Check total
status_js <- paste0("
JSON.stringify((() => {
  const lv = $('#", listview_id, "').data('kendoListView');
  const ds = lv.dataSource;
  return {
    total: ds.total(),
    pageSize: ds.pageSize(),
    page: ds.page()
  };
})())
")

status <- fromJSON(b$Runtime$evaluate(status_js)$result$value)
print(status)

total <- as.numeric(status$total)
page_size <- as.numeric(status$pageSize)
total_pages <- ceiling(total / page_size)

message('Total records: ', total)
message('Total pages: ', total_pages)

extract_page <- function(p) {
  
  page_js <- paste0("
  (() => {
    const lv = $('#", listview_id, "').data('kendoListView');
    lv.dataSource.page(", p, ");
  })();
  ")
  
  b$Runtime$evaluate(page_js)
  Sys.sleep(5)
  
  extract_js <- paste0("
  JSON.stringify((() => {
    const lv = $('#", listview_id, "').data('kendoListView');
    const data = lv.dataSource.view();

    return data.map(x => ({
      title: x.Title || null,
      url: x.ItemDefaultUrl ? 'https://www.who.int/publications/i/item' + x.ItemDefaultUrl : null,
      date: x.FormatedDate || null,
      tag: x.Tag || null,
      download_url: x.DownloadUrl || null
    }));
  })())
  ")
  
  dat <- fromJSON(b$Runtime$evaluate(extract_js)$result$value)
  
  as_tibble(dat) %>%
    mutate(
      keyword = keyword,
      search_page = p,
      .before = 1
    )
}

if (total <= 1) {
  stop("Search was not triggered correctly. total() is still <= 1.")
}

all_results <- lapply(seq_len(total_pages), extract_page)

b$close()

who_digital_results <- bind_rows(all_results) %>%
  distinct(url, .keep_all = TRUE)

write_csv(who_digital_results, "WHO_publications_digital_all_71_results.csv")

who_digital_results %>% count(keyword)
who_digital_results %>% print(n = 100)