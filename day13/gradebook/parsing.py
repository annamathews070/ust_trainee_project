"""Parsing utilities for trainee score records."""

PASS_MARK: int = 60


def parse_line(raw: str) -> tuple[str, int]:
    """Parse a 'name:score' string into a normalized (name, score) tuple.

    Raises ValueError if the format is invalid or the score is out of 0..100.
    """
    parts = raw.split(':')
    if len(parts) != 2:
        raise ValueError(f"Expected 'name:score' format, got: {raw!r}")

    raw_name, raw_score = parts
    name = raw_name.strip().title()
    if not name:
        raise ValueError(f"Trainee name cannot be empty in: {raw!r}")

    try:
        score = int(raw_score.strip())
    except ValueError as exc:
        raise ValueError(f"Score must be an integer in: {raw!r}") from exc

    if not 0 <= score <= 100:
        raise ValueError(f"Score must be between 0 and 100, got: {score}")

    return name, score


# Proven both ways:
#   python -m gradebook.parsing  -> runs this guard and prints ('Demo', 75)
#   import gradebook.parsing     -> __name__ is 'gradebook.parsing'; guard is skipped (silent)
if __name__ == '__main__':
    print(parse_line('demo:75'))
