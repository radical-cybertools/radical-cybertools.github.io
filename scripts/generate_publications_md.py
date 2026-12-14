"""
Turn crossref_results.csv (written by fetch_publications.py) into
docs/publications.md: grouped by year, newest first, with venue and DOI.
"""

import csv
from collections import defaultdict

csv_file = "crossref_results.csv"
md_file = "docs/publications.md"

grouped_by_year = defaultdict(list)

with open(csv_file, newline="", encoding="utf-8") as f:
    for row in csv.DictReader(f):
        grouped_by_year[row["Year"]].append(row)


def year_key(year):
    return int(year) if year.isdigit() else -1


def link_md(url):
    if not url or url == "N/A":
        return "N/A"
    if url.startswith("https://doi.org/"):
        return f"[{url[len('https://doi.org/'):]}]({url})"
    return f"[Link]({url})"


with open(md_file, "w", encoding="utf-8") as f:
    f.write("# Publications\n\n")

    for year in sorted(grouped_by_year, key=year_key, reverse=True):
        f.write(f"## {year}\n\n")
        # Newest first within the year
        pubs = sorted(grouped_by_year[year], key=lambda r: r.get("Date", ""), reverse=True)
        for pub in pubs:
            venue = pub.get("Venue", "").strip()
            if pub.get("Type") == "preprint" and venue:
                venue += " (preprint)"
            f.write(f"- **{pub['Title']}**  \n")
            f.write(f"  Authors: {pub['Authors']}  \n")
            if venue:
                f.write(f"  Venue: *{venue}*  \n")
            f.write(f"  DOI: {link_md(pub['DOI'])}\n\n")

print(f"Markdown file saved as {md_file}")
