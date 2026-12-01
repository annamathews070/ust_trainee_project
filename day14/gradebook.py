from errors import RecordFormatError, ScoreRangeError

PASS_MARK = 60


def parse_line(raw: str) -> tuple[str, int]:
    """Split a 'name:score' string into (Name, score)."""
    if ':' not in raw:
        raise RecordFormatError(f'missing colon in {raw!r}')

    name_part, score_part = raw.split(':', 1)
    name = name_part.strip().title()
    if not name:
        raise RecordFormatError(f'missing name in {raw!r}')

    try:
        score = int(score_part.strip())
    except ValueError as exc:
        raise RecordFormatError(f'invalid score in {raw!r}') from exc

    if not 0 <= score <= 100:
        raise ScoreRangeError(score)

    return name, score


def grade(score: int) -> str:
    """Turn a 0..100 score into a letter grade."""
    if not 0 <= score <= 100:
        raise ScoreRangeError(score)
    if score >= 90:
        return 'A'
    if score >= 80:
        return 'B'
    if score >= 70:
        return 'C'
    if score >= PASS_MARK:
        return 'D'
    return 'F'
