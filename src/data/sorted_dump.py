"""Find lines by title in a sorted bzip2 dump without downloading all of it.

Used for Wikimedia's "pageview complete" files, which are sorted by wiki and title.
"""
from __future__ import annotations

import bz2

MAGIC = 0x314159265359  # starts every bzip2 block, at any bit
CHUNK = 700_000
FIELDS = 6  # a few titles contain line breaks, which split a record into shorter lines


def first_block(data: bytes) -> int | None:
    """Bit position of the first bzip2 block that starts in the data."""
    best = None
    for shift in range(8):
        pattern = (MAGIC << (8 - shift)).to_bytes(7, "big")
        core = pattern[1:6] if shift else pattern[:6]
        at = data.find(core, 1 if shift else 0)
        while at >= 0:
            start = (at - 1) * 8 + shift if shift else at * 8
            window = int.from_bytes(data[start // 8:start // 8 + 7].ljust(7, b"\0"), "big") >> (8 - start % 8)
            if window & ((1 << 48) - 1) == MAGIC:
                best = start if best is None else min(best, start)
                break
            at = data.find(core, at + 1)
    return best


def unpack(data: bytes, tally: list[int] | None = None) -> list[bytes]:
    """The complete records in the whole blocks of a piece cut from the middle of a bzip2 file.

    `tally`, if given, adds up the lines read and the lines left out as incomplete.
    """
    start = first_block(data)
    if start is None:
        return []
    data, shift = data[start // 8:], start % 8
    if shift:
        bits = 8 * len(data)
        data = ((int.from_bytes(data, "big") << shift) & ((1 << bits) - 1)).to_bytes(len(data), "big")
    reader, text = bz2.BZ2Decompressor(), b""
    data = b"BZh9" + data
    for at in range(0, len(data), 50_000):
        try:
            text += reader.decompress(data[at:at + 50_000])
        except OSError:
            break  # the end of the file holds a checksum of the whole file, which a piece cannot match
    lines = text.split(b"\n")[1:-1]
    good = [line for line in lines if line.count(b" ") == FIELDS - 1]
    if tally is not None:
        tally[0] += len(lines)
        tally[1] += len(lines) - len(good)
    return good


def key(line: bytes) -> tuple[bytes, bytes]:
    """The wiki and title, as the file is sorted.

    A title holding a quotation mark is written inside extra quotes, with its own quotes escaped,
    but sorts by the title itself. Left as written, it sends the search to the wrong place.
    """
    wiki, title = line.split(b" ", 2)[:2]
    if len(title) > 1 and title.startswith(b'"') and title.endswith(b'"'):
        title = title[1:-1].replace(b'\\"', b'"').replace(b"\\\\", b"\\")
    return wiki, title


class SortedFile:
    """Finds lines by title in a sorted bzip2 file, through `read(offset, length)`."""

    def __init__(self, read, size: int, chunk: int = CHUNK):
        self.read, self.size, self.chunk = read, size, chunk
        self.seen: dict[int, tuple] = {}  # offset -> first and last key found from there
        self.tally = [0, 0]  # lines read, lines left out

    def find(self, wanted: tuple[bytes, bytes]) -> list[bytes]:
        low = max((o for o, (_, last) in self.seen.items() if last < wanted), default=0)
        high = min((o for o, (first, _) in self.seen.items() if first > wanted), default=self.size)
        while high - low > self.chunk:
            middle = (low + high) // 2
            lines = unpack(self.read(middle, self.chunk), self.tally)
            if not lines:
                break
            first, last = key(lines[0]), key(lines[-1])
            self.seen[middle] = (first, last)
            if first < wanted < last:
                return [line for line in lines if key(line) == wanted]
            if wanted <= first:
                high = middle
            else:
                low = middle
        # The lines may cross a block, so read from the last piece before them into the next one after.
        # A piece that ends in the wanted title starts before it, so it counts as "before".
        start = low if low in self.seen and self.seen[low][0] < wanted else max(0, low - self.chunk)
        lines = unpack(self.read(start, high - start + 2 * self.chunk), self.tally)
        if not lines or not key(lines[0]) < wanted < key(lines[-1]):
            raise ValueError(f"{wanted} is not inside the piece read")
        return [line for line in lines if key(line) == wanted]


def by_page(lines: list[bytes]) -> dict[str, int]:
    """Views per page ID. The ID is "null" where it was not recorded."""
    found: dict[str, int] = {}
    for line in lines:
        page, _, views = line.decode("utf-8").split(" ")[2:5]
        found[page] = found.get(page, 0) + int(views)
    return found
