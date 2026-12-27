import gzip

from src.data.wiki_logging import find_events, iter_logitem_blocks, parse_logitem

DUMP = """<mediawiki>
  <logitem>
    <id>1</id>
    <timestamp>2025-05-02T10:00:00Z</timestamp>
    <contributor><username>Editor &amp; Co</username><id>5</id></contributor>
    <comment>moved &quot;Philips Respironics&quot;</comment>
    <type>move</type>
    <action>move</action>
    <logtitle>Philips_Respironics</logtitle>
    <params xml:space="preserve">Respironics_Inc</params>
  </logitem>
  <logitem>
    <id>2</id>
    <timestamp>2019-01-01T00:00:00Z</timestamp>
    <contributor><username>Other</username><id>6</id></contributor>
    <type>delete</type>
    <action>delete</action>
    <logtitle>CD-i</logtitle>
    <params xml:space="preserve" />
  </logitem>
</mediawiki>
"""


def test_blocks_are_split_per_logitem():
    blocks = list(iter_logitem_blocks(DUMP.splitlines(keepends=True)))
    assert len(blocks) == 2
    assert blocks[0].startswith("  <logitem>") and blocks[0].rstrip().endswith("</logitem>")


def test_parse_logitem_unescapes_and_reads_fields():
    block = list(iter_logitem_blocks(DUMP.splitlines(keepends=True)))[0]
    event = parse_logitem(block)
    assert event.timestamp == "2025-05-02T10:00:00Z"
    assert event.user == "Editor & Co"
    assert event.log_type == "move"
    assert event.title == "Philips_Respironics"
    assert event.params == "Respironics_Inc"
    assert event.comment == 'moved "Philips Respironics"'


def test_find_events_matches_source_or_target_and_filters_type(tmp_path):
    path = tmp_path / "logging.xml.gz"
    with gzip.open(path, "wt", encoding="utf-8") as fh:
        fh.write(DUMP)
    moves = find_events(path, ["Respironics_Inc"], log_type="move")
    assert [e.title for e in moves] == ["Philips_Respironics"]
    assert find_events(path, ["CD-i"], log_type="move") == []
    assert [e.action for e in find_events(path, ["CD-i"])] == ["delete"]


def test_find_events_accepts_plain_lines_and_spaces_in_titles():
    events = find_events(DUMP.splitlines(keepends=True), ["Philips Respironics"])
    assert len(events) == 1 and events[0].title == "Philips_Respironics"


def test_find_events_requires_a_title():
    import pytest
    with pytest.raises(ValueError):
        find_events(DUMP.splitlines(), [])
