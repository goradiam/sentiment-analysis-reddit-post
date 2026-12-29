"""The search of sorted dump files, on invented lines."""
import bz2

from src.data import sorted_dump


def line(title):
    return f"en.wikipedia {title} 7 desktop 1 A1"


def test_a_quoted_title_is_placed_where_the_file_sorts_it():
    assert sorted_dump.key(line(r'"Cornelius_\"Cornbread\"_Givens"').encode())[1] == b'Cornelius_"Cornbread"_Givens'
    assert sorted_dump.key(line("Philips").encode())[1] == b"Philips"


def test_a_quoted_title_at_the_end_of_a_piece_does_not_move_the_search():
    titles = [f"A{i:05d}" for i in range(3000)] + ["Compact", "Copper", r'"Corn_\"x\""']
    data = bz2.compress(("\n".join(map(line, ["0", *titles, "zz"])) + "\n").encode())
    found = sorted_dump.SortedFile(lambda at, n: data, len(data)).find((b"en.wikipedia", b"Compact"))
    assert sorted_dump.by_page(found) == {"7": 1}
