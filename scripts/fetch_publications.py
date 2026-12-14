"""
Fetch publications for the website's Publications page from OpenAlex.

Works are selected by OpenAlex *author ID* (not by a fuzzy name search), so
nothing is lost to relevance ranking or result caps. Output is
crossref_results.csv (name kept for compatibility with the deploy workflow),
which generate_publications_md.py turns into docs/publications.md.

Usage:
    python scripts/fetch_publications.py --author "Shantenu Jha"
    python scripts/fetch_publications.py --author "Shantenu Jha" --start-year 2020
"""

import argparse
import csv
import os
import re
import sys

import requests
from tabulate import tabulate

OPENALEX = "https://api.openalex.org"

# OpenAlex author records for Shantenu Jha (Rutgers). OpenAlex sometimes
# splits one person into several records; list all of them here.
DEFAULT_AUTHOR_IDS = ["A5038763846", "A5147773444"]

# Papers and preprints only. Excluded: report, conference-abstract (e.g.
# figshare posters/grant summaries), dataset, editorial, erratum,
# book-review, paratext, other, ...
INCLUDED_TYPES = {
    "article",
    "conference-paper",
    "book-chapter",
    "book",
    "review",
    "data-paper",
    "software-paper",
    "preprint",
}

HEADERS = ["#", "Title", "Authors", "Year", "DOI", "Venue", "Date", "Type"]


def fetch_openalex(author_ids, start_year=None, end_year=None):
    """Return every work of the given OpenAlex authors (cursor paging, no cap)."""
    filters = ["author.id:" + "|".join(author_ids)]
    if start_year:
        filters.append(f"from_publication_date:{start_year}-01-01")
    if end_year:
        filters.append(f"to_publication_date:{end_year}-12-31")

    per_page = 200
    params = {
        "filter": ",".join(filters),
        "sort": "publication_date:desc",
        "per-page": per_page,
        "select": "id,doi,title,publication_date,publication_year,type,"
                  "authorships,primary_location",
    }
    # Optional: a free OpenAlex API key (https://openalex.org/settings/api)
    # gives this script its own daily budget instead of the shared per-IP one.
    api_key = os.environ.get("OPENALEX_API_KEY")
    if api_key:
        params["api_key"] = api_key

    session = requests.Session()
    session.headers["User-Agent"] = "radical-cybertools-website/1.0"

    # Basic page= paging (cursor paging needs an API key). Fine for <10k works.
    works, page = [], 1
    while True:
        params["page"] = page
        r = session.get(f"{OPENALEX}/works", params=params, timeout=60)
        r.raise_for_status()
        data = r.json()
        works.extend(data["results"])
        if len(data["results"]) < per_page or len(works) >= data["meta"]["count"]:
            break
        page += 1
    return works


def norm_title(title):
    return re.sub(r"[^a-z0-9]+", " ", (title or "").lower()).strip()


def select_works(works, author_name):
    """Keep papers/preprints that list the author; drop duplicates and
    preprints that have a published version."""
    target = author_name.lower()
    kept = []
    for w in works:
        if w.get("type") not in INCLUDED_TYPES or not w.get("title"):
            continue
        names = [(a.get("author") or {}).get("display_name", "") for a in w.get("authorships", [])]
        if not any(target in n.lower() for n in names):
            continue  # sanity check against mis-attributed records
        kept.append(w)

    # Published versions win over preprints with the same title.
    published = {norm_title(w["title"]) for w in kept if w["type"] != "preprint"}
    seen_titles, seen_dois, result = set(), set(), []
    for w in kept:
        t = norm_title(w["title"])
        doi = (w.get("doi") or "").lower()
        if w["type"] == "preprint" and t in published:
            continue
        if t in seen_titles or (doi and doi in seen_dois):
            continue
        seen_titles.add(t)
        if doi:
            seen_dois.add(doi)
        result.append(w)
    return result


def venue_of(w):
    source = (w.get("primary_location") or {}).get("source") or {}
    return source.get("display_name") or ""


def format_results(works):
    table = []
    for i, w in enumerate(works, start=1):
        authors = ", ".join(
            (a.get("author") or {}).get("display_name", "") for a in w.get("authorships", [])
        ) or "N/A"
        doi = w.get("doi") or ""
        # Link the DOI when there is one, else the OpenAlex landing page.
        link = doi if doi else (w.get("primary_location") or {}).get("landing_page_url") or w["id"]
        table.append([
            i,
            w["title"],
            authors,
            w.get("publication_year") or "N/A",
            link,
            venue_of(w),
            w.get("publication_date") or "",
            w.get("type") or "",
        ])
    return table


def print_results(table):
    print(tabulate([row[:6] for row in table], headers=HEADERS[:6], tablefmt="simple",
                   maxcolwidths=[4, 50, 30, 6, 40, 30]))


def export_csv(table, filename="crossref_results.csv"):
    with open(filename, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(HEADERS)
        writer.writerows(table)
    print(f"Results saved to {filename}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Fetch publications from OpenAlex.")
    parser.add_argument("--author", required=True,
                        help="Author display name; works must list this author")
    parser.add_argument("--author-ids", nargs="+", default=DEFAULT_AUTHOR_IDS,
                        help="OpenAlex author IDs (default: Shantenu Jha's records)")
    parser.add_argument("--start-year", type=int, default=None)
    parser.add_argument("--end-year", type=int, default=None)
    args = parser.parse_args()

    works = fetch_openalex(args.author_ids, args.start_year, args.end_year)
    works = select_works(works, args.author)

    if not works:
        # Fail the build instead of publishing an empty page.
        sys.exit("No publications found; refusing to write an empty list.")

    table = format_results(works)
    print_results(table)
    export_csv(table)
