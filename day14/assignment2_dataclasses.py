from dataclasses import dataclass, field
import json
from typing import Any

from errors import ScoreRangeError
from gradebook import grade as letter_grade


@dataclass
class TraineeRecord:
    name: str
    score: int
    tags: list[str] = field(default_factory=list)
    grade: str = field(init=False)

    def __post_init__(self) -> None:
        if not 0 <= self.score <= 100:
            raise ScoreRangeError(self.score)
        self.grade = letter_grade(self.score)

    def to_dict(self) -> dict[str, Any]:
        """Stretch: convert record to a JSON-serializable dict."""
        return {'name': self.name, 'score': self.score, 'tags': list(self.tags)}

    @classmethod
    def from_dict(cls, d: dict[str, Any]) -> 'TraineeRecord':
        """Stretch: rebuild TraineeRecord from a dict."""
        return cls(name=d['name'], score=d['score'], tags=list(d.get('tags', [])))


@dataclass(order=True)
class Ranked:
    score: int
    name: str


@dataclass(frozen=True)
class Slot:
    day: str
    hour: int


def find(roster: list[TraineeRecord], name: str) -> TraineeRecord | None:
    """Return the matching trainee or None."""
    for t in roster:
        if t.name == name:
            return t
    return None


def best_by_tag(roster: list[TraineeRecord], tag: str) -> TraineeRecord | None:
    """Return the highest-scoring trainee with the given tag, or None."""
    matches = [t for t in roster if tag in t.tags]
    if not matches:
        return None
    return max(matches, key=lambda t: t.score)


def load_score(raw: str) -> int | str:
    """Return parsed int score on success, or an error string."""
    try:
        return int(raw)
    except ValueError:
        return f'unparseable: {raw!r}'


def caller_demo(roster: list[TraineeRecord]) -> None:
    """Use Optional returns safely with None narrowing and isinstance narrowing."""
    # Before adding None checks, `mypy assignment2_dataclasses.py` reported:
    #   assignment2_dataclasses.py:71: error: Item "None" of "TraineeRecord | None" has no attribute "score"  [union-attr]
    #   assignment2_dataclasses.py:71: error: Item "None" of "TraineeRecord | None" has no attribute "name"  [union-attr]
    #   Found 2 errors in 1 file (checked 1 source file)
    found = find(roster, 'Alice')
    if found is not None:
        print('found:', found.name, found.score)

    tagged = best_by_tag(roster, 'python')
    if tagged is not None:
        print('best python:', tagged.name, tagged.score)

    for raw in ['92', 'bad']:
        result = load_score(raw)
        if isinstance(result, int):
            print('parsed score:', result)
        else:
            print('score error:', result)
    # When failure carries extra context or needs to stop a caller, Day 12's custom
    # exceptions are better than returning `int | str`.

# After fixing None checks, `mypy assignment2_dataclasses.py` output:
#   Success: no issues found in 1 source file


if __name__ == '__main__':
    alice = TraineeRecord('Alice', 92, ['python'])
    bob = TraineeRecord('Bob', 55, ['python'])
    print(alice)
    print('equal:', alice == TraineeRecord('Alice', 92, ['python']))

    ranked = [Ranked(78, 'Charlie'), Ranked(92, 'Alice'), Ranked(55, 'Bob')]
    print('sorted:', sorted(ranked))

    slot = Slot('Mon', 9)
    schedule = {slot: 'Python Lab'}
    print('slot dict:', schedule[slot])
    # slot.hour = 10  -> raises dataclasses.FrozenInstanceError: cannot assign to field 'hour'

    caller_demo([alice, bob])

    # Stretch: JSON round-trip via to_dict / from_dict
    raw_json = json.dumps(alice.to_dict())
    rebuilt = TraineeRecord.from_dict(json.loads(raw_json))
    assert rebuilt == alice
    print('round-trip:', rebuilt)


# Reflection:
# Writing __init__, __repr__, and __eq__ by hand on Days 10-11 showed us exactly
# how object creation, string display, and equality work under the hood. Because we
# already built those dunders ourselves, @dataclass does not feel like magic when
# it generates them from type hints. That makes it easy to know when to customize
# __post_init__ or fall back to a normal class for richer behaviour.
