"""Blind test for March 2027: docs/BLIND_TEST_PLAN_2027_03.md. Every count is by article ID.

    python -m samples.validation.blind_test_2027_03 setup          # once, before the freeze
    python -m samples.validation.blind_test_2027_03 moves  --month M
    python -m samples.validation.blind_test_2027_03 views  --month M --of N
    python -m samples.validation.blind_test_2027_03 edits  --month M --dump FILE
    python -m samples.validation.blind_test_2027_03 evaluate --month M

M is the month being tested: 2027-03, or an open month for a rehearsal. N is M, 2026-08 or one of the
12 months before M. For 2027-03 every step needs the freeze and the steps before it, and no output is
ever overwritten. If the edit file cannot be used by 2027-07-31: evaluate --month M --edits-not-usable

The script imports nothing from the dashboard, so that updating the dashboard cannot change the test.
Only `setup` reads the dashboard's saved data.
"""
from __future__ import annotations

import argparse
import bz2
import datetime
import hashlib
import http.client
import json
import math
import re
import subprocess
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

import numpy as np

from src.data.sorted_dump import SortedFile, by_page

ROOT = Path(__file__).resolve().parents[2]
DATA = ROOT / "samples" / "validation" / "march_2027"
LOG = ROOT / "docs" / "BLIND_TEST_LOG_2027_03.md"
BLIND, REFERENCE = "2027-03", "2026-08"
EDITS_2026_08 = ROOT / "samples" / "validation" / "blind_edits_2026_08.json"
FROZEN = (
    "docs/BLIND_TEST_PLAN_2027_03.md", "samples/validation/blind_test_2027_03.py", "src/data/sorted_dump.py",
    "samples/validation/march_2027/topics.json", "samples/validation/march_2027/alarm_levels.json",
    "samples/validation/blind_edits_2026_08.json", "src/__init__.py", "src/data/__init__.py",
)
FREEZE_BY, DATA_BY = datetime.date(2027, 2, 28), datetime.date(2027, 7, 31)
HISTORY_URL = "https://dumps.wikimedia.org/other/mediawiki_history/{0}/enwiki/{1}"
EDIT_NAME = re.compile(r"(\d{4}-\d{2})\.enwiki\.(\d{4}-\d{2})\.tsv(\.bz2)?")
RETRY = (429, 500, 502, 503, 504)
USER_AGENT = "pageview-research-client/1.0 (generic research sample; contact not provided)"
DUMP_URL = "https://dumps.wikimedia.org/other/pageview_complete/monthly/{0}/{1}/pageviews-{2}-user.bz2"
TOTALS_URL = "https://wikimedia.org/api/rest_v1/metrics/pageviews/aggregate/en.wikipedia/all-access/user/monthly"
API = "https://en.wikipedia.org/w/api.php"
LEFT_OUT, NO_ALARM = "PSV Eindhoven", "Signify N.V."
MIN_LINK, MAX_ALARMS, MIN_FOUND, MIN_STABLE = 0.50, 3, 0.80, 0.90
MIN_TOPICS, MAX_NO_ID = 23, 0.10
QUANTILE, FIRST_LEVEL, LAST_LEVEL = 0.95, "2020-05", "2023-12"
DUMP_FIELDS, MAX_MALFORMED = 78, 0.001
PAUSE, ATTEMPTS = 1.0, 6


def load(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def save(path: Path, data: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_name(path.name + ".tmp")
    temporary.write_text(json.dumps(data, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    temporary.replace(path)  # all of the file, or none of it


def month_add(month: str, step: int) -> str:
    index = int(month[:4]) * 12 + int(month[5:]) - 1 + step
    return f"{index // 12:04d}-{index % 12 + 1:02d}"


def window(month: str) -> list[str]:
    """The 12 months before `month`."""
    return [month_add(month, step) for step in range(-12, 0)]


def folder(month: str) -> Path:
    return DATA if month == BLIND else DATA / f"rehearsal_{month}"


# --- guards ------------------------------------------------------------------------------

def git(*args: str) -> subprocess.CompletedProcess:
    return subprocess.run(["git", *args], cwd=ROOT, capture_output=True, text=True, check=False)


def log_text() -> str:
    return LOG.read_text(encoding="utf-8") if LOG.exists() else ""


def freeze_commit() -> str | None:
    found = re.search(r"^\*\*Freeze commit:\*\* `([0-9a-f]{40})`", log_text(), re.M)
    return found.group(1) if found else None


def fix_commits() -> list[str]:
    """Bug fixes made after the freeze, each logged with a reason."""
    return re.findall(r"^\*\*Fix commit:\*\* `([0-9a-f]{40})` +\S", log_text(), re.M)


def require_freeze() -> str:
    """The frozen files must be as at the freeze, or as at the last logged fix."""
    commit = freeze_commit()
    if not commit:
        raise SystemExit("refused: the log has no freeze commit")
    require_committed(LOG)
    for known in (commit, *fix_commits()):
        if git("merge-base", "--is-ancestor", known, "HEAD").returncode:
            raise SystemExit(f"refused: {known} is not part of this branch's history")
    made = git("show", "-s", "--format=%cs", commit).stdout.strip()
    if not made or datetime.date.fromisoformat(made) > FREEZE_BY:
        raise SystemExit(f"refused: the freeze commit is dated {made or 'unknown'}, after {FREEZE_BY}")
    current = (fix_commits() or [commit])[-1]
    for path in FROZEN:
        if git("cat-file", "-e", f"{current}:{path}").returncode:
            raise SystemExit(f"refused: {path} is not in {current}")
    changed = git("diff", "--name-only", current, "--", *FROZEN)
    if changed.returncode:
        raise SystemExit(f"refused: cannot compare with {current}: {changed.stderr.strip()}")
    if changed.stdout.strip():
        raise SystemExit("refused: frozen files changed since the freeze:\n" + changed.stdout.strip())
    return commit


def require_committed(path: Path) -> None:
    name = str(path.relative_to(ROOT))
    if not path.exists() or git("ls-files", "--error-unmatch", name).returncode or git("status", "--porcelain", "--", name).stdout.strip():
        raise SystemExit(f"refused: {name} must exist and be committed first")


def guard(month: str, today: datetime.date | None = None) -> None:
    """Open months are free, for rehearsal. The blind month needs the freeze, and to be over."""
    if not re.fullmatch(r"\d{4}-(0[1-9]|1[0-2])", month):
        raise SystemExit(f"refused: {month} is not a month, written as 2027-03")
    if month > BLIND:
        raise SystemExit(f"refused: {month} is after the blind month")
    if month == BLIND:
        require_freeze()
        if (today or datetime.date.today()) < datetime.date(2027, 4, 1):
            raise SystemExit("refused: the blind month is not over")


def digest(path: Path) -> str:
    with path.open("rb") as fh:
        return hashlib.file_digest(fh, "sha256").hexdigest()


def code_hash() -> str:
    """Changes when the code that counts changes, so half-done work from older code is not reused."""
    return hashlib.sha256("".join(digest(ROOT / name) for name in FROZEN if name.endswith(".py")).encode()).hexdigest()


def refuse_existing(path: Path) -> None:
    if path.exists():
        raise SystemExit(f"refused: {path.name} exists")


# --- network -----------------------------------------------------------------------------

def patient(call, sleep=time.sleep):
    """Waits and tries again when rate-limited or the connection fails. A failure never counts as zero."""
    for attempt in range(ATTEMPTS):
        try:
            return call()
        except urllib.error.HTTPError as error:
            if error.code not in RETRY or attempt == ATTEMPTS - 1:
                raise
            sleep(int(error.headers.get("Retry-After") or 60) + 1)
        except (urllib.error.URLError, http.client.HTTPException, TimeoutError, ConnectionError):
            if attempt == ATTEMPTS - 1:
                raise
            sleep(60)
    raise AssertionError("unreachable")


def open_url(url: str, **headers):
    return urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": USER_AGENT, **headers}), timeout=120)


def get_json(url: str) -> dict:
    def call():
        time.sleep(PAUSE)
        with open_url(url) as response:
            return json.load(response)
    return patient(call)


def head(url: str) -> dict:
    """Size and date of a file on the server."""
    def call():
        request = urllib.request.Request(url, headers={"User-Agent": USER_AGENT}, method="HEAD")
        with urllib.request.urlopen(request, timeout=60) as response:
            return {"url": url, "bytes": int(response.headers["Content-Length"]),
                    "modified": response.headers.get("Last-Modified")}
    return patient(call)


def remote(month: str) -> SortedFile:
    about = head(DUMP_URL.format(month[:4], month, month.replace("-", "")))
    url, size = about["url"], about["bytes"]

    def read(offset: int, length: int) -> bytes:
        def call():
            time.sleep(PAUSE)
            end = min(size, offset + length) - 1
            with open_url(url, Range=f"bytes={offset}-{end}") as response:
                data = response.read()
                if response.status != 206 or len(data) != end - offset + 1:
                    raise http.client.IncompleteRead(data)
                return data
        return patient(call)
    source = SortedFile(read, size)
    source.about = about
    return source


def total_views(month: str) -> int:
    """All views of English Wikipedia in the month, without known bots."""
    last = datetime.date(int(month_add(month, 1)[:4]), int(month_add(month, 1)[5:]), 1) - datetime.timedelta(days=1)
    items = get_json(f"{TOTALS_URL}/{month[:4]}{month[5:]}0100/{last:%Y%m%d}00")["items"]
    if len(items) != 1 or items[0]["timestamp"][:6] != month.replace("-", ""):
        raise SystemExit(f"refused: no total for {month}")
    return items[0]["views"]


def ask_log(title: str) -> list[dict]:
    query = {"action": "query", "format": "json", "formatversion": 2, "list": "logevents", "letype": "move",
             "letitle": title, "lelimit": 500, "leprop": "ids|type|timestamp|details"}
    return get_json(f"{API}?{urllib.parse.urlencode(query)}")["query"]["logevents"]


# --- the steps ---------------------------------------------------------------------------

def setup() -> None:
    """Article IDs, names and alarm levels, from the dashboard's saved data."""
    # Imported here only: after the freeze the dashboard may change.
    from samples.validation import blind_plan_figures as figures, dashboard_redirects, pageview_trends
    from samples.validation.redirect_page_ids import PAGES

    for path in (DATA / "topics.json", DATA / "alarm_levels.json"):
        refuse_existing(path)
    titles, added, ids, pages = (pageview_trends.titles(), dashboard_redirects.saved_counted(),
                                 figures.article_ids(), load(PAGES))
    topics = {topic: {"names": list(dict.fromkeys(titles[topic] + added[topic])),
                      "articles": {page: pages[page] for page in sorted(ids[topic])}}
              for topic in titles if topic != LEFT_OUT}
    shares: dict[str, dict[str, float]] = {}
    for row in pageview_trends.saved_rows():
        if FIRST_LEVEL <= row["month"] <= LAST_LEVEL:
            shares.setdefault(row["keyword"], {})[row["month"]] = row["per_million"]
    levels = {}
    for topic in topics:
        if topic == NO_ALARM:
            continue
        series = [shares[topic][m] for m in sorted(shares[topic])]
        if len(series) != 44:
            raise SystemExit(f"refused: {topic} has {len(series)} months to set its alarm level, not 44")
        levels[topic] = float(np.quantile([score(series[i], series[i - 12:i]) for i in range(12, len(series))], QUANTILE))
    save(DATA / "topics.json", {"made": datetime.date.today().isoformat(), "topics": topics})
    save(DATA / "alarm_levels.json", levels)


def new_names(topics: dict, until: str, ask=ask_log) -> dict[str, list[str]]:
    """Titles each topic's articles were moved to, up to the end of `until`."""
    end = month_add(until, 1) + "-01"
    found: dict[str, list[str]] = {}
    for topic, spec in topics.items():
        for page, title in spec["articles"].items():
            queue, seen = [title], {title}
            while queue:
                for event in ask(queue.pop().replace("_", " ")):
                    if str(event.get("logpage")) != page or event["timestamp"][:10] >= end:
                        continue
                    target = event["params"]["target_title"].replace(" ", "_")
                    if target not in seen:
                        seen.add(target)
                        queue.append(target)
            extra = sorted(seen - set(spec["names"]))
            found[topic] = sorted(set(found.get(topic, [])) | set(extra))
    return {topic: names for topic, names in found.items() if names}


def fetch_moves(month: str) -> None:
    guard(month)
    out = folder(month) / "moves.json"
    refuse_existing(out)
    save(out, new_names(load(DATA / "topics.json")["topics"], month))


def names_by_topic(month: str) -> dict[str, list[str]]:
    topics, moved = load(DATA / "topics.json")["topics"], load(folder(month) / "moves.json")
    return {topic: list(dict.fromkeys(spec["names"] + moved.get(topic, []))) for topic, spec in topics.items()}


def fetch_views(month: str, of: str, source_for=remote, total_for=total_views) -> None:
    """Views per name and page ID in the month `of`. An interrupted run carries on from its partial file."""
    if of not in {month, REFERENCE, *window(month)}:
        raise SystemExit(f"refused: the test of {month} does not use {of}")
    guard(month)
    if month == BLIND:
        require_committed(folder(month) / "moves.json")
        if of == month:
            for earlier in window(month):
                require_committed(folder(month) / f"views_{earlier}.json")
    out = folder(month) / f"views_{of}.json"
    partial = out.with_name(f"partial_{of}.json")
    refuse_existing(out)
    wanted = sorted({name for names in names_by_topic(month).values() for name in names})
    source = source_for(of)
    origin = {"month": of, "code": code_hash(), "source": getattr(source, "about", None)}
    data = load(partial) if partial.exists() else {**origin, "names": {}, "lines": {"read": 0, "left_out": 0}}
    if any(data.get(key) != value for key, value in origin.items()) or not set(data["names"]) <= set(wanted):
        raise SystemExit(f"refused: {partial.name} was made by other code or from another file. Delete it and run again")
    before = dict(data["lines"])
    for name in wanted:
        if name in data["names"]:
            continue
        data["names"][name] = by_page(source.find((b"en.wikipedia", name.encode())))  # {} means not found
        read, left_out = getattr(source, "tally", (0, 0))
        data["lines"] = {"read": before["read"] + read, "left_out": before["left_out"] + left_out}
        save(partial, data)
        print(of, len(data["names"]), "of", len(wanted), name, flush=True)
    if data["lines"]["left_out"] > MAX_MALFORMED * data["lines"]["read"]:
        raise ValueError(f"integrity check failed: lines left out as incomplete: {data['lines']}")
    data["total"] = total_for(of)
    save(out, data)
    partial.unlink(missing_ok=True)


def count_edits(dump: Path, month: str, articles: dict[str, list[str]]) -> dict:
    """Revisions of each topic's articles in one MediaWiki history file, with integrity counts."""
    name = EDIT_NAME.fullmatch(dump.name)
    if not name or name.group(2) != month or name.group(1) not in (month, month_add(month, 1)):
        raise SystemExit(f"refused: the file name must be that of the English Wikipedia history of {month}")
    wanted = {page.encode(): topic for topic, pages in articles.items() for page in pages}
    edits = {topic: 0 for topic in articles}
    rows = malformed = article_edits = 0
    inside = month.encode()
    opener = bz2.open if dump.name.endswith(".bz2") else open
    with opener(dump, "rb") as fh:
        for line in fh:
            rows += 1
            if line.count(b"\t") + 1 != DUMP_FIELDS:
                malformed += 1
                continue
            fields = line.split(b"\t", 32)
            if fields[0] != b"enwiki":
                raise ValueError(f"integrity check failed: row {rows} is not from English Wikipedia")
            if fields[2] != b"revision":
                continue
            if not fields[4].startswith(inside):
                raise ValueError(f"integrity check failed: row {rows} is dated outside {month}")
            if fields[3] != b"create" or fields[31] != b"0":
                continue
            article_edits += 1
            if fields[28] in wanted:
                edits[wanted[fields[28]]] += 1
    if not rows or malformed / rows > MAX_MALFORMED or not article_edits:
        raise ValueError(f"integrity check failed: {malformed} malformed of {rows} rows, {article_edits} article edits")
    return {"month": month, "file": dump.name, "bytes": dump.stat().st_size, "sha256": digest(dump),
            "rows": rows, "malformed": malformed, "article_edits": article_edits, "edits": edits}


def view_files(month: str) -> list[Path]:
    return [folder(month) / f"views_{m}.json" for m in sorted({*window(month), month, REFERENCE})]


def fetch_edits(month: str, dump: Path, look_up=head) -> None:
    guard(month)
    if month == BLIND:
        for path in (folder(month) / "moves.json", *view_files(month)):
            require_committed(path)
    out = folder(month) / f"edits_{month}.json"
    refuse_existing(out)
    name = EDIT_NAME.fullmatch(dump.name)
    if month == BLIND:
        if not dump.name.endswith(".bz2"):
            raise SystemExit("refused: use the file as downloaded, ending .tsv.bz2")
        if name and name.group(1) != month and not re.search(r"^\*\*Later edit snapshot:\*\* +\S", log_text(), re.M):
            raise SystemExit("refused: a later snapshot needs a line in the log saying why")
    server = None
    if name and month == BLIND:
        try:
            server = look_up(HISTORY_URL.format(name.group(1), dump.name))["bytes"]
        except urllib.error.HTTPError as error:
            if error.code != 404:  # old snapshots are removed; the file kept is then all there is
                raise
        if server is not None and server != dump.stat().st_size:
            raise SystemExit(f"refused: the file has {dump.stat().st_size} bytes and the server's has {server}")
    topics = load(DATA / "topics.json")["topics"]
    counted = count_edits(dump, month, {topic: list(spec["articles"]) for topic, spec in topics.items()})
    save(out, {**counted, "server_bytes": server})


# --- the tests ---------------------------------------------------------------------------

def score(value: float, before: list[float]) -> float:
    """Natural log of a month against the median of the 12 months before it."""
    return math.log(value / float(np.median(before)))


def ranks(values: list[float]) -> np.ndarray:
    """Ranks from 1, ties getting the average."""
    values = np.asarray(values, float)
    order = np.sort(values)
    return (np.searchsorted(order, values, "left") + np.searchsorted(order, values, "right") + 1) / 2


def rank_match(first: list[float], second: list[float]) -> float | None:
    """Spearman correlation. None if either side has a single value."""
    if len(set(first)) < 2 or len(set(second)) < 2:
        return None
    return float(np.corrcoef(ranks(first), ranks(second))[0, 1])


def summarise(spec: dict, names: list[str], data: dict) -> dict:
    """One topic in one month: views on its articles, and what happened to the rest under its names."""
    found = [(page, views) for name in names for page, views in data["names"][name].items()]
    total = sum(views for _, views in found)
    per_article = {page: sum(v for p, v in found if p == page) for page in spec["articles"]}
    right = sum(per_article.values())
    no_id = sum(v for p, v in found if p == "null")
    return {"views": right, "per_million": right * 1_000_000 / data["total"], "empty_article": not all(per_article.values()),
            "no_id_share": no_id / total if total else 0.0, "other_page_share": (total - right - no_id) / total if total else 0.0,
            "all_under_names": total}


def run_tests(month: str, topics: dict, names: dict, views: dict[str, dict], edits: dict | None, levels: dict) -> dict:
    """The four tests. `views` maps each month used to its saved file; `edits` maps topic to count.

    Without `edits`, test 1 is "not tested" and the other three run.
    """
    table = {m: {t: summarise(spec, names[t], views[m]) for t, spec in topics.items()} for m in views}
    used = [*window(month), month]
    dropped = {}
    for topic in topics:
        for m in used:
            row = table[m][topic]
            if row["empty_article"]:
                dropped[topic] = f"an article ID has no views in {m}"
            elif row["no_id_share"] > MAX_NO_ID:
                dropped[topic] = f"{row['no_id_share']:.0%} of views have no ID in {m}"
            if topic in dropped:
                break
    kept = [t for t in topics if t not in dropped]
    result = {"month": month, "topics": len(kept), "dropped": dropped}
    result["shares"] = {t: {m: {k: table[m][t][k] for k in ("no_id_share", "other_page_share")} for m in used}
                        for t in topics}
    if len(kept) < MIN_TOPICS:
        return {**result, "outcome": f"not tested: fewer than {MIN_TOPICS} topics left"}
    now = [table[month][t]["views"] for t in kept]
    stable = rank_match([table[REFERENCE][t]["views"] for t in kept], now)
    alarm_topics = [t for t in kept if t != NO_ALARM]
    scores = {t: score(table[month][t]["per_million"], [table[m][t]["per_million"] for m in window(month)])
              for t in alarm_topics}
    off = [t for t in alarm_topics if scores[t] > levels[t]]
    found = [t for t in alarm_topics if scores[t] + math.log(2) > levels[t]]
    needed = math.ceil(MIN_FOUND * len(alarm_topics))
    if edits is None:
        result["test_1_primary"] = {"outcome": "not tested: the edit data was not usable", "passed": None}
    else:
        link = rank_match([edits[t] for t in kept], now)
        result["test_1_primary"] = {"correlation": link, "passed": link is not None and link >= MIN_LINK}
    result["test_2"] = {"alarms": off, "of": len(alarm_topics), "at_most": MAX_ALARMS, "passed": len(off) <= MAX_ALARMS}
    result["test_3"] = {"found": len(found), "of": len(alarm_topics), "needed": needed,
                        "missed": [t for t in alarm_topics if t not in found], "passed": len(found) >= needed}
    result["test_4"] = {"correlation": stable, "passed": stable is not None and stable >= MIN_STABLE}
    result["values"] = {t: {"edits": None if edits is None else edits[t], **table[month][t], "score": scores.get(t)}
                        for t in kept}
    return result


def unscored(result: dict, names: dict, views: dict[str, dict], topics: dict, edits: dict, edits_before: dict) -> dict:
    """Reported, never scored. See the plan."""
    kept = list(result["values"])
    month = result["month"]
    now = {t: result["values"][t]["views"] for t in kept}
    before = {t: summarise(topics[t], names[t], views[REFERENCE])["views"] for t in kept}
    edited = [t for t in kept if edits[t] > 0]
    others = [t for t in kept if t not in ("Philips", "Respironics")]
    moved = [t for t in others if edits[t] != edits_before.get(t, 0) and now[t] != before[t]]  # as in the first test
    return {
        "edits_with_reference_views": rank_match([edits[t] for t in kept], [before[t] for t in kept]),
        "edited_topics_only": rank_match([edits[t] for t in edited], [now[t] for t in edited]), "edited_topics": len(edited),
        "without_philips_and_respironics": rank_match([edits[t] for t in others], [now[t] for t in others]),
        "every_view_under_the_names": rank_match([edits[t] for t in kept],
                                                 [result["values"][t]["all_under_names"] for t in kept]),
        "changes_follow": {"agree": sum((edits[t] > edits_before.get(t, 0)) == (now[t] > before[t]) for t in moved),
                           "of": len(moved), "from": REFERENCE, "to": month},
    }


def evaluate(month: str, edits_not_usable: bool = False, today: datetime.date | None = None) -> dict:
    guard(month)
    here = folder(month)
    out = here / "result.json"
    refuse_existing(out)
    edit_file = here / f"edits_{month}.json"
    if edits_not_usable:
        if month == BLIND and (today or datetime.date.today()) <= DATA_BY:
            raise SystemExit(f"refused: the edit data may still become usable until {DATA_BY}")
        if edit_file.exists():
            raise SystemExit(f"refused: {edit_file.name} exists")
        if month == BLIND and not re.search(r"^\*\*Edits not usable:\*\* +\S", log_text(), re.M):
            raise SystemExit("refused: the log must say why the edits are not usable")
    inputs = [here / "moves.json", *view_files(month), *([] if edits_not_usable else [edit_file])]
    for path in inputs:
        if month == BLIND:
            require_committed(path)
        elif not path.exists():
            raise SystemExit(f"refused: {path.name} is missing")
    topics, names = load(DATA / "topics.json")["topics"], names_by_topic(month)
    wanted = {name for listed in names.values() for name in listed}
    views = {m: load(here / f"views_{m}.json") for m in {*window(month), month, REFERENCE}}
    for m, data in views.items():
        if data["month"] != m:
            raise SystemExit(f"refused: views_{m}.json holds {data['month']}")
        if set(data["names"]) != wanted:
            raise SystemExit(f"refused: views_{m}.json does not hold exactly the listed names")
    edit_data = None if edits_not_usable else load(edit_file)
    if edit_data and edit_data["month"] != month:
        raise SystemExit(f"refused: the edits are for {edit_data['month']}")
    edits = edit_data["edits"] if edit_data else None
    result = run_tests(month, topics, names, views, edits, load(DATA / "alarm_levels.json"))
    if "values" in result and edits is not None:
        result["not_scored"] = unscored(result, names, views, topics, edits, load(EDITS_2026_08)["edits"])
    result["freeze_commit"] = require_freeze() if month == BLIND else None
    result["fix_commits"] = fix_commits() if month == BLIND else []
    result["run"] = {"head": git("rev-parse", "HEAD").stdout.strip(), "numpy": np.__version__,
                     "inputs": {path.name: digest(path) for path in inputs}}
    if edit_data:
        result["edit_file"] = {k: edit_data[k] for k in ("file", "bytes", "sha256", "rows", "malformed")}
    save(out, result)
    return result


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("step", choices=("setup", "moves", "views", "edits", "evaluate"))
    parser.add_argument("--month")
    parser.add_argument("--of")
    parser.add_argument("--dump", type=Path)
    parser.add_argument("--edits-not-usable", action="store_true")
    args = parser.parse_args(argv)
    needs = {"moves": ["month"], "views": ["month", "of"], "edits": ["month", "dump"], "evaluate": ["month"]}
    missing = [f"--{name}" for name in needs.get(args.step, []) if not getattr(args, name)]
    if missing:
        parser.error(f"{args.step} needs {', '.join(missing)}")
    if args.step == "setup":
        setup()
    elif args.step == "moves":
        fetch_moves(args.month)
    elif args.step == "views":
        fetch_views(args.month, args.of)
    elif args.step == "edits":
        fetch_edits(args.month, args.dump)
    else:
        result = evaluate(args.month, args.edits_not_usable)
        print(json.dumps({k: v for k, v in result.items() if k != "shares"}, indent=1, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
