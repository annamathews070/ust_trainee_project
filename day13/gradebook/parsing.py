PASS_MARK = 60


def parse_line(raw: str) -> tuple[str, int]:
    """Parse a 'name:score' string into (Name, score)."""
    if ':' not in raw:
        raise ValueError(f"Expected 'name:score', got {raw!r}")

    name_part, score_part = raw.split(':', maxsplit=1)
    name = name_part.strip().title()
    if not name:
        raise ValueError(f"Missing name in {raw!r}")

    score = int(score_part.strip())
    if score < 0 or score > 100:
        raise ValueError(f"Score out of range (0-100): {score}")

    return name, score


# Tested both ways:
#   python -m gradebook.parsing -> runs the demo below and prints ('Demo', 75)
#   import gradebook.parsing    -> __name__ is 'gradebook.parsing', so this block stays silent
if __name__ == '__main__':
    print(parse_line('demo:75'))
