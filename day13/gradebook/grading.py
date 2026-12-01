from gradebook.parsing import PASS_MARK


def grade(score: int) -> str:
    """Return a letter grade for a numeric score."""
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
    """Return only records with a passing score."""
    return [(name, score) for name, score in records if score >= PASS_MARK]


# Tested both ways:
#   python -m gradebook.grading -> runs the demo below
#   import gradebook.grading    -> __name__ is 'gradebook.grading', so this block stays silent
if __name__ == '__main__':
    sample = [('Alice', 92), ('Bob', 55)]
    print([(name, grade(score)) for name, score in sample])
    print('Passing:', passing(sample))
