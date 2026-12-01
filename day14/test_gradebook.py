from pathlib import Path

import pytest

from assignment2_dataclasses import TraineeRecord
from errors import RecordFormatError, ScoreRangeError
from gradebook import grade, parse_line


def test_parse_line_valid() -> None:
    # Arrange
    raw = ' alice :92'
    # Act
    name, score = parse_line(raw)
    # Assert
    assert name == 'Alice'
    assert score == 92


def test_grade_valid() -> None:
    # Arrange
    score = 84
    # Act
    letter = grade(score)
    # Assert
    assert letter == 'B'


def test_roster_fixture_used(roster: list[TraineeRecord]) -> None:
    passing_names = [t.name for t in roster if t.grade != 'F']
    assert passing_names == ['Alice', 'Charlie']


def test_scores_file_fixture_used(scores_file: Path) -> None:
    lines = scores_file.read_text().splitlines()
    parsed = [parse_line(line) for line in lines]
    assert parsed == [('Alice', 92), ('Bob', 55)]


@pytest.mark.parametrize('raw, expected', [
    ('alice:92', ('Alice', 92)),
    (' BOB : 55 ', ('Bob', 55)),
    ('zero:0', ('Zero', 0)),
    ('perfect:100', ('Perfect', 100)),
    ('  charlie : 70 ', ('Charlie', 70)),
])
def test_parse_line_variants(raw: str, expected: tuple[str, int]) -> None:
    assert parse_line(raw) == expected


@pytest.mark.parametrize('bad_raw', [
    'alice-92',
    'no_colon',
    ':55',
    'bob:abc',
])
def test_parse_line_bad_format(bad_raw: str) -> None:
    with pytest.raises(RecordFormatError):
        parse_line(bad_raw)


def test_score_range_payload() -> None:
    with pytest.raises(ScoreRangeError) as exc:
        parse_line('Eve:150')
    assert exc.value.value == 150


# Observed green output (`pytest -v test_gradebook.py`):
#   14 passed in 0.09s
#   test_gradebook.py::test_parse_line_valid PASSED
#   test_gradebook.py::test_grade_valid PASSED
#   test_gradebook.py::test_roster_fixture_used PASSED
#   test_gradebook.py::test_scores_file_fixture_used PASSED
#   test_gradebook.py::test_parse_line_variants[...] PASSED (5 cases)
#   test_gradebook.py::test_parse_line_bad_format[...] PASSED (4 cases)
#   test_gradebook.py::test_score_range_payload PASSED
#
# Observed failure diff when asserting `name == 'alice'`:
#   >       assert name == 'alice'
#   E       AssertionError: assert 'Alice' == 'alice'
#   E
#   E         - alice
#   E         ? ^
#   E         + Alice
#   E         ? ^
#   1 failed, 13 passed in 0.14s
#
# Reflection:
# First I run pytest to confirm everything starts green, then I update the boundary
# in gradebook.py and update or add a test for the new rule. Running pytest again
# immediately proves the new boundary works and nothing else broke, turning a
# stressful live edit into a calm two-minute check.
