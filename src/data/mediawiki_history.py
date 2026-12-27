"""Keyword counts from MediaWiki history dump files (TSV, no header, positional columns).

Column positions are 0-based and follow the dump schema (1-based in the schema docs):
event_entity 3, event_type 4, page_id 29, page_title_historical 30, page_title 31,
revision_id is found from the revision fields; only the columns below are read.
See docs/WIKIPEDIA_DATA.md and samples/clickstream_drift/README.md for the checklist.
"""
from __future__ import annotations

import bz2
import csv
from collections import Counter
from dataclasses import dataclass
from pathlib import Path

ENTITY = 2
EVENT_TYPE = 3
PAGE_ID = 28
TITLE_HISTORICAL = 29
TITLE_CURRENT = 30
NAMESPACE_HISTORICAL = 31  # 0 is the article (main) namespace
ARTICLE_NAMESPACE = 0
MIN_FIELDS = NAMESPACE_HISTORICAL + 1
PAGE_ENTITIES = ("revision", "page")


@dataclass(frozen=True)
class Event:
    entity: str
    event_type: str
    page_id: int | None
    title_historical: str
    title_current: str
    namespace: int


def keyword_variants(terms_path: str | Path) -> dict[str, str]:
    """Map every title spelling (underscore and space forms) to its keyword name."""
    variants: dict[str, str] = {}
    with Path(terms_path).open(encoding="utf-8") as fh:
        for row in csv.reader(fh, delimiter="\t"):
            if len(row) < 2:
                continue
            for title in row[1].split("|"):
                if title:
                    variants[title] = row[0]
                    variants[title.replace("_", " ")] = row[0]
    return variants


def title_map(terms_path: str | Path) -> dict[str, tuple[str, str]]:
    """Map every spelling to (keyword, canonical title with underscores)."""
    mapping: dict[str, tuple[str, str]] = {}
    with Path(terms_path).open(encoding="utf-8") as fh:
        for row in csv.reader(fh, delimiter="\t"):
            if len(row) < 2:
                continue
            for title in row[1].split("|"):
                if title:
                    canonical = title.replace(" ", "_")
                    mapping[canonical] = (row[0], canonical)
                    mapping[title] = (row[0], canonical)
    return mapping


def parse_row(line: str) -> Event | None:
    """Return the event for a row, or None if the row is too short."""
    fields = line.rstrip("\n").split("\t")
    if len(fields) < MIN_FIELDS:
        return None
    page_id = int(fields[PAGE_ID]) if fields[PAGE_ID].isdigit() else None
    namespace = int(fields[NAMESPACE_HISTORICAL]) if fields[NAMESPACE_HISTORICAL].isdigit() else -1
    return Event(fields[ENTITY], fields[EVENT_TYPE], page_id,
                 fields[TITLE_HISTORICAL], fields[TITLE_CURRENT], namespace)


def open_dump(path: str | Path):
    """Open a bz2 dump in text mode, or a plain text file for tests."""
    path = str(path)
    if path.endswith(".bz2"):
        return bz2.open(path, "rt", encoding="utf-8", errors="replace")
    return open(path, encoding="utf-8", errors="replace")


def count_keywords(lines, variants: dict[str, str], page_ids: dict[int, str],
                   namespace: int | None = None) -> tuple[Counter, Counter]:
    """Count page events by title match and by page-ID match, per (keyword, entity, type).

    With namespace set (for example ARTICLE_NAMESPACE), only events in that namespace count.
    """
    by_title: Counter = Counter()
    by_page_id: Counter = Counter()
    for line in lines:
        event = parse_row(line)
        if event is None or event.entity not in PAGE_ENTITIES:
            continue
        if namespace is not None and event.namespace != namespace:
            continue
        keyword = variants.get(event.title_historical) or variants.get(event.title_current)
        if keyword:
            by_title[(keyword, event.entity, event.event_type)] += 1
        if event.page_id in page_ids:
            by_page_id[(page_ids[event.page_id], event.entity, event.event_type)] += 1
    return by_title, by_page_id


def revision_creates(lines, namespace: int | None = ARTICLE_NAMESPACE) -> int:
    """Revision-create events in one namespace (article namespace by default).

    The article namespace is the denominator: talk, user and draft edits are not
    article activity. Pass namespace=None to count every namespace.
    """
    total = 0
    for line in lines:
        event = parse_row(line)
        if event is None or event.entity != "revision" or event.event_type != "create":
            continue
        if namespace is None or event.namespace == namespace:
            total += 1
    return total


def per_million(count: int, denominator: int) -> float:
    if denominator <= 0:
        raise ValueError("denominator must be positive")
    return count * 1_000_000 / denominator


def month_from_name(dump: str | Path) -> str:
    """The YYYY-MM month in a dump file name such as 2018-08.enwiki.tsv.bz2."""
    import re

    found = re.search(r"(\d{4}-\d{2})", Path(dump).name)
    if not found:
        raise ValueError(f"no YYYY-MM month in dump name {Path(dump).name!r}; pass month explicitly")
    return found.group(1)


def run_month(dump: str | Path, terms: str | Path, page_ids_path: str | Path, month: str | None = None) -> dict:
    """Count one month's dump against the keyword terms.

    Headline counts and rates use article namespace only, and use the selected article
    pages for each title that month (see select_article_pages). The current-page-ID counts
    and the title-only counts are kept for comparison. Discussion counts (all namespaces)
    are reported separately.
    """
    import json

    month = month or month_from_name(dump)
    variants = keyword_variants(terms)
    titles = title_map(terms)
    page_ids_raw = json.loads(Path(page_ids_path).read_text(encoding="utf-8"))
    page_ids = {int(pid): variants.get(keyword, keyword) for keyword, pid in page_ids_raw.items()}
    with open_dump(dump) as fh:
        article_title, article_pid = count_keywords(fh, variants, page_ids, namespace=ARTICLE_NAMESPACE)
    with open_dump(dump) as fh:
        all_title, all_pid = count_keywords(fh, variants, page_ids, namespace=None)
    with open_dump(dump) as fh:
        candidates = monthly_candidates(fh, titles)
    selected = select_article_pages(candidates, month)
    with open_dump(dump) as fh:
        selected_counts = count_selected(fh, selected)
    with open_dump(dump) as fh:
        denominator = revision_creates(fh, namespace=ARTICLE_NAMESPACE)
    rate = {}
    for (keyword, entity, event_type), count in selected_counts.items():
        if entity == "revision" and event_type == "create":
            rate[keyword] = per_million(count, denominator)
    as_json = lambda c: {"|".join(k): v for k, v in sorted(c.items())}
    return {
        "dump": str(dump),
        "month": month,
        "selection": "per title: active non-redirect page, plus same-month or undated pages with the title; deleted pages skipped",
        "revision_create_denominator": denominator,
        "denominator_namespace": ARTICLE_NAMESPACE,
        "selected_pages": {f"{k[0]}|{k[1]}": v for k, v in sorted(selected.items())},
        "article_selected_matches": as_json(selected_counts),
        "article_selected_revision_create_per_million": dict(sorted(rate.items())),
        "article_title_matches": as_json(article_title),
        "article_page_id_matches": as_json(article_pid),
        "discussion_title_matches_all_namespaces": as_json(all_title),
        "discussion_page_id_matches_all_namespaces": as_json(all_pid),
    }


def main(argv: list[str] | None = None) -> int:
    import argparse
    import json

    parser = argparse.ArgumentParser(description="Keyword counts from one MediaWiki history dump month.")
    parser.add_argument("--dump", required=True, help="monthly .tsv.bz2 history file")
    parser.add_argument("--terms", required=True, help="terms.tsv: keyword, pipe-separated titles, group")
    parser.add_argument("--page-ids", required=True, help="JSON {keyword: current page ID}")
    parser.add_argument("--out", required=True, help="output JSON path")
    parser.add_argument("--month", help="YYYY-MM of the dump; read from the file name if omitted")
    args = parser.parse_args(argv)
    result = run_month(args.dump, args.terms, args.page_ids, month=args.month)
    Path(args.out).write_text(json.dumps(result, indent=1, ensure_ascii=False), encoding="utf-8")
    print(f"denominator {result['revision_create_denominator']} -> {args.out}")
    return 0



API_URL = "https://en.wikipedia.org/w/api.php"
API_USER_AGENT = "pageview-research-client/1.0 (generic research sample; contact not provided)"


def _api_fetch(params: dict) -> dict:
    """GET one Wikimedia API query, honouring Retry-After on HTTP 429."""
    import json
    import time
    import urllib.error
    import urllib.parse
    import urllib.request

    url = API_URL + "?" + urllib.parse.urlencode(params)
    for attempt in range(5):
        try:
            request = urllib.request.Request(url, headers={"User-Agent": API_USER_AGENT})
            return json.load(urllib.request.urlopen(request, timeout=60))
        except urllib.error.HTTPError as error:
            if error.code != 429 or attempt == 4:
                raise
            time.sleep(min(int(error.headers.get("Retry-After", "30")), 600))
    raise RuntimeError("unreachable")


def resolve_page_ids(keywords: dict[str, str], fetch=_api_fetch, batch: int = 50) -> dict[str, int]:
    """Map each keyword to the page ID of its current article, following redirects.

    `keywords` maps keyword name to its current title. Titles that do not resolve to an
    existing page are left out of the result, so the caller can report them.
    """
    def norm(title: str) -> str:
        return title.replace("_", " ")

    titles = list(keywords.values())
    resolved: dict[str, int] = {}
    for start in range(0, len(titles), batch):
        chunk = titles[start:start + batch]
        data = fetch({"action": "query", "titles": "|".join(chunk), "redirects": "1",
                      "format": "json", "formatversion": "2"})
        redirects = {norm(r["from"]): norm(r["to"]) for r in data.get("query", {}).get("redirects", [])}
        pages = {norm(p["title"]): p["pageid"] for p in data.get("query", {}).get("pages", []) if "pageid" in p}
        for keyword, title in keywords.items():
            if title not in chunk:
                continue
            target = redirects.get(norm(title), norm(title))
            if target in pages:
                resolved[keyword] = pages[target]
    return resolved


def resolve_main(argv: list[str] | None = None) -> int:
    """Write a keyword page-ID JSON file from a terms file."""
    import argparse
    import json

    parser = argparse.ArgumentParser(description="Resolve keyword page IDs from the Wikipedia API.")
    parser.add_argument("--terms", required=True, help="terms.tsv: keyword, pipe-separated titles, group")
    parser.add_argument("--out", required=True, help="output JSON path {keyword: page ID}")
    args = parser.parse_args(argv)
    keywords = {}
    for row in csv.reader(Path(args.terms).open(encoding="utf-8"), delimiter="\t"):
        if len(row) >= 2 and row[1]:
            keywords[row[0]] = row[1].split("|")[0]
    resolved = resolve_page_ids(keywords)
    # Write both spellings of each keyword (spaces and underscores), so either form can be looked up.
    both = dict(resolved)
    for keyword, page_id in resolved.items():
        both.setdefault(keyword.replace(" ", "_"), page_id)
    Path(args.out).write_text(json.dumps(both, indent=1, ensure_ascii=False), encoding="utf-8")
    missing = sorted(set(keywords) - set(resolved))
    print(f"resolved {len(resolved)} of {len(keywords)}; unresolved: {missing}")
    return 0


REDIRECT_FIELD = 35  # page_is_redirect (1-based 36)
CREATED_FIELD = 37  # page_creation_timestamp (1-based 38)
DELETED_FIELD = 36  # page_deleted (1-based 37)

# Pages flagged deleted in the dump that are still counted, because they were the article
# for their title in the month. Each entry: page ID -> reason. Add to this list only after
# checking the page in the sampling months; never tune it on the held-out month.
DELETED_EXEMPT_PAGES = {
    58070624: "Philips_Respironics, created 2018-08-04 under a Respironics title, deleted later",
    58267156: "Health_technology, created 2018-08-25 and deleted the same month",
}


def monthly_candidates(lines, titles: dict[str, tuple[str, str]]) -> Counter:
    """Count article revision creates per (keyword, title, page ID) for one month.

    Only namespace 0 revision creates count. Each candidate also records whether the page
    is a redirect and when it was created, so the active article for each title can be chosen.
    """
    counts: Counter = Counter()
    meta: dict[tuple[str, str, int], tuple[bool, str]] = {}
    for line in lines:
        fields = line.rstrip("\n").split("\t")
        if len(fields) <= CREATED_FIELD or fields[ENTITY] != "revision" or fields[EVENT_TYPE] != "create":
            continue
        event = parse_row(line)
        if event is None or event.namespace != ARTICLE_NAMESPACE or event.page_id is None:
            continue
        hit = titles.get(event.title_historical) or titles.get(event.title_current)
        if not hit:
            continue
        key = (hit[0], hit[1], event.page_id)
        counts[key] += 1
        meta.setdefault(key, (fields[REDIRECT_FIELD] == "true", fields[CREATED_FIELD], fields[DELETED_FIELD] == "true"))
    counts.meta = meta  # type: ignore[attr-defined]
    return counts


def select_article_pages(candidates: Counter, month: str | None = None, *, skip_deleted: bool = True,
                         same_month_recreations: bool = True,
                         exempt_pages: dict | None = None) -> dict[tuple[str, str], list[int]]:
    """For each (keyword, title), the pages that make up its article this month.

    Redirects and pages flagged as deleted in the dump are skipped entirely.

    The active page is the non-redirect page with the most revision creates; ties go to the
    most recently created page. Other non-redirect pages with the same title count too when
    they were created in the counted month (a recreated article, `month` as YYYY-MM) or have
    no creation date. Older pages that merely carried the title are left out. Without `month`,
    the active page's creation month is used.
    """
    meta = candidates.meta  # type: ignore[attr-defined]
    exempt = DELETED_EXEMPT_PAGES if exempt_pages is None else exempt_pages
    best: dict[tuple[str, str], tuple[int, str, int]] = {}
    pages: dict[tuple[str, str], list[tuple[str, int]]] = {}
    for (keyword, title, page_id), n in candidates.items():
        is_redirect, created, is_deleted = meta[(keyword, title, page_id)]
        if is_redirect or (skip_deleted and is_deleted and page_id not in exempt):
            continue
        pages.setdefault((keyword, title), []).append((created, page_id))
        rank = (n, created, page_id)
        if (keyword, title) not in best or rank > best[(keyword, title)]:
            best[(keyword, title)] = rank
    selected: dict[tuple[str, str], list[int]] = {}
    for key, (_, active_created, active) in best.items():
        active_month = month or active_created[:7]
        members = [active]
        for created, page_id in pages[key]:
            if page_id == active:
                continue
            if not same_month_recreations:
                continue
            if not created or (active_month and created[:7] == active_month):
                members.append(page_id)
        selected[key] = sorted(members)
    return selected


def count_selected(lines, selected: dict[tuple[str, str], list[int]]) -> Counter:
    """Article-namespace page events on each keyword's selected pages, summed per keyword."""
    by_selected: Counter = Counter()
    page_to_keyword = {page_id: keyword for (keyword, _), pages in selected.items() for page_id in pages}
    for line in lines:
        event = parse_row(line)
        if event is None or event.entity not in PAGE_ENTITIES or event.namespace != ARTICLE_NAMESPACE:
            continue
        keyword = page_to_keyword.get(event.page_id)
        if keyword:
            by_selected[(keyword, event.entity, event.event_type)] += 1
    return by_selected


def cli(argv: list[str] | None = None) -> int:
    """Entry point: `resolve` writes keyword page IDs from the API; otherwise count one month."""
    import sys

    args = list(sys.argv[1:] if argv is None else argv)
    if args and args[0] == "resolve":
        return resolve_main(args[1:])
    return main(args)


if __name__ == "__main__":
    raise SystemExit(cli())
