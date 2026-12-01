from collections.abc import Iterable, Iterator
from contextlib import contextmanager
from pathlib import Path
import time

from gradebook import parse_line


class Roster:
    """Iterable collection of trainee names."""

    def __init__(self, members: list[str]) -> None:
        self._members = members

    def __iter__(self) -> Iterator[str]:
        return iter(self._members)


def drive_manual_iteration() -> None:
    """Task 1: drive iter/next manually and show iterator exhaustion."""
    scores = [92, 55, 78]
    it = iter(scores)
    while True:
        try:
            print('next:', next(it))
        except StopIteration:
            print('next(it) --> StopIteration (caught)')
            break
    # A `for` loop does this exact thing: calls iter() once, then next() until StopIteration.

    # Exhaustion demo
    cursor = iter(scores)
    first = list(cursor)
    second = list(cursor)
    print('list(it) -->', first, 'then', second)
    print('original list:', scores)
    # The list survives because `scores` is an iterable that creates a fresh cursor on each iter().
    # `cursor` itself is one-shot and only moves forward once.

    roster = Roster(['Alice', 'Bob', 'Charlie'])
    for name in roster:
        print('for:', name)
    print('list(roster):', list(roster))
    a, b, c = roster
    print('unpacked:', a, b, c)


def read_lines(path: Path, counter: list[int] | None = None) -> Iterator[str]:
    """Yield stripped non-empty lines lazily from a file."""
    with path.open() as f:
        for line in f:
            if counter is not None:
                counter[0] += 1
            text = line.strip()
            if text:
                yield text


def parse(lines: Iterable[str]) -> Iterator[tuple[str, int]]:
    """Parse raw lines lazily using gradebook.parse_line."""
    for line in lines:
        yield parse_line(line)


def top_scorers(records: Iterable[tuple[str, int]], mark: int = 75) -> Iterator[tuple[str, int]]:
    """Return a generator expression yielding records with score >= mark."""
    return (rec for rec in records if rec[1] >= mark)


def flatten(*iterables: Iterable[int]) -> Iterator[int]:
    """Yield items from each iterable one level deep using yield from."""
    for items in iterables:
        yield from items


@contextmanager
def stopwatch(label: str) -> Iterator[None]:
    """Stretch: Day 12 @contextmanager stopwatch with generator phases annotated."""
    start = time.perf_counter()            # before-yield: runs inside __enter__
    try:
        yield                              # paused: caller's with-block runs here
    finally:
        elapsed = time.perf_counter() - start  # after-yield: runs inside __exit__
        print(f'{label}: {elapsed:.4f}s')      # after-yield: cleanup always runs


def run_lazy_pipeline(data_dir: Path) -> int:
    """Generate a 1,000-line file, take 5 top scorers, and return lines read."""
    data_dir.mkdir(exist_ok=True)
    big_file = data_dir / 'big_scores.txt'

    # Alternate passing (90) and failing (50) rows so 5 passing records need 9 lines.
    rows = [
        f'trainee{i}:{90 if i % 2 == 0 else 50}'
        for i in range(1000)
    ]
    big_file.write_text('\n'.join(rows) + '\n')

    lines_read = [0]
    pipeline = top_scorers(parse(read_lines(big_file, lines_read)), mark=75)

    first_five: list[tuple[str, int]] = []
    for rec in pipeline:
        first_five.append(rec)
        if len(first_five) == 5:
            break

    print('first 5:', first_five)
    print(f'lines read before 5 results: {lines_read[0]} (not 1000)')
    return lines_read[0]


if __name__ == '__main__':
    drive_manual_iteration()

    with stopwatch('lazy pipeline'):
        run_lazy_pipeline(Path(__file__).parent / 'data')

    print('flatten:', list(flatten([1, 2], [3, 4], [5])))


# Reflection:
# If a production service reads a 5 GB log or CSV file to find the first 5 errors,
# loading all lines into a list could crash the server with an OutOfMemoryError.
# A lazy generator pipeline streams one line at a time in constant memory and stops
# reading the file as soon as the 5th match is found.
