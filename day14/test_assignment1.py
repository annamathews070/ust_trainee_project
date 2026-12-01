from pathlib import Path

from assignment1_generators import Roster, flatten, parse, read_lines, run_lazy_pipeline, top_scorers


def test_roster_iteration() -> None:
    roster = Roster(['Alice', 'Bob', 'Charlie'])
    assert list(roster) == ['Alice', 'Bob', 'Charlie']
    a, b, c = roster
    assert (a, b, c) == ('Alice', 'Bob', 'Charlie')


def test_lazy_pipeline_stops_early(tmp_path: Path) -> None:
    lines_read = run_lazy_pipeline(tmp_path)
    assert lines_read == 9


def test_pipeline_helpers(tmp_path: Path) -> None:
    sample = tmp_path / 'sample.txt'
    sample.write_text('alice:92\n\nbob:55\ncharlie:80\n')
    result = list(top_scorers(parse(read_lines(sample)), mark=75))
    assert result == [('Alice', 92), ('Charlie', 80)]


def test_flatten() -> None:
    assert list(flatten([1, 2], [3], [4, 5])) == [1, 2, 3, 4, 5]
