"""Grading helpers for parsed trainee score records."""

from gradebook.parsing import PASS_MARK


def grade(score: int) -> str:
    """Convert a numeric score (0..100) into a letter grade."""
    if not 0 <= score <= 100:
        raise ValueError(f"Score must be between 0 and 100, got: {score}")
    if score >= 90:
        return 'A'
    if score >= 80:
        return 'B'
    if score >= 70:
        return 'C'
    if score >= PASS_MARK:
        return 'D'
    return 'F'


def passing(records: list[tuple[str, int]]) -> list[tuple[str, int]]:
    """Return only records whose score meets or exceeds PASS_MARK."""
    return [(name, score) for name, score in records if score >= PASS_MARK]


# Proven both ways:
#   python -m gradebook.grading  -> runs this guard and prints sample grades/passing list
#   import gradebook.grading     -> __name__ is 'gradebook.grading'; guard is skipped (silent)
if __name__ == '__main__':
    sample: list[tuple[str, int]] = [('Alice', 92), ('Bob', 55)]
    print([(name, score, grade(score)) for name, score in sample])
    print('Passing:', passing(sample))
