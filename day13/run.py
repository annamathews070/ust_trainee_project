"""Assignment 1 driver demonstrating package imports and import forms."""

# Form 1 (from-import): Best for pulling a few well-known names from a curated package API.
from gradebook import grade, parse_line, passing

# Form 2 (module import): Best when using many attributes or preventing name clashes via namespace.
import gradebook.grading

# Form 3 (aliased import): Best for shortening long module paths or resolving local name collisions.
import gradebook.parsing as gp


def main() -> None:
    """Run Assignment 1 gradebook demonstrations using all three import forms."""
    raw_lines = ['alice:92', 'bob:55']
    records = [parse_line(line) for line in raw_lines]

    formatted = ' | '.join(f"{name}: {score} ({grade(score)})" for name, score in records)
    print(formatted)

    # Demonstrate Form 2 (`import gradebook.grading`) and Form 3 (`as` alias)
    passed = gradebook.grading.passing(records)
    demo_record = gp.parse_line('demo:75')
    assert passing(records) == passed
    assert demo_record == ('Demo', 75)


# Shadowing trap explanation (do NOT create/commit a json.py file):
# If a file named `json.py` sits in the same folder as `run.py`, Python checks
# `sys.path[0]` (the script's directory) BEFORE the standard library directory.
# Any `import json` (even inside third-party packages like `requests`) loads the
# local `json.py` instead of stdlib `json`, causing `AttributeError` when calling
# `json.dumps` or `json.loads`. Never name modules after stdlib or installed packages.


if __name__ == '__main__':
    main()


# Reflection:
# Why must __init__.py stay light?
# Python executes `__init__.py` automatically the very first time ANY module or
# symbol inside the package is imported. If `__init__.py` performs slow I/O,
# network calls, database connections, or heavy computation, every script, test,
# or CLI tool that imports even one tiny helper from the package pays that startup
# cost and inherits unwanted side effects. Keeping `__init__.py` limited to light
# re-exports keeps imports fast, predictable, and side-effect-free.
