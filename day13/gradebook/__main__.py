"""Package entry point executed when running `python -m gradebook`."""

# Execution note: `python -m gradebook` initializes `gradebook/__init__.py`
# and then executes this file (`gradebook/__main__.py`) with __name__ == '__main__'.
from gradebook import grade, parse_line, passing


def main() -> None:
    """Run a full end-to-end gradebook package demonstration."""
    raw_lines = ['alice:92', 'bob:55', 'charlie:78']
    records = [parse_line(line) for line in raw_lines]
    summary = ' | '.join(f"{name}: {score} ({grade(score)})" for name, score in records)
    print(summary)
    print('Passing:', passing(records))


if __name__ == '__main__':
    main()
