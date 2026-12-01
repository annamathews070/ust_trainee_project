from dataclasses import FrozenInstanceError
import json

import pytest

from assignment2_dataclasses import Ranked, Slot, TraineeRecord, best_by_tag, find, load_score
from errors import ScoreRangeError


def test_trainee_record_defaults_and_grade() -> None:
    rec = TraineeRecord('Alice', 92)
    assert rec.tags == []
    assert rec.grade == 'A'
    assert rec == TraineeRecord('Alice', 92)


def test_trainee_record_invalid_score() -> None:
    with pytest.raises(ScoreRangeError) as exc:
        TraineeRecord('Eve', 150)
    assert exc.value.value == 150


def test_ranked_order_and_frozen_slot() -> None:
    items = sorted([Ranked(78, 'Charlie'), Ranked(92, 'Alice')])
    assert items == [Ranked(78, 'Charlie'), Ranked(92, 'Alice')]

    slot = Slot('Mon', 9)
    table = {slot: 'Lab'}
    assert table[slot] == 'Lab'
    with pytest.raises(FrozenInstanceError):
        setattr(slot, 'hour', 10)


def test_find_best_by_tag_and_union() -> None:
    roster = [TraineeRecord('Alice', 92, ['python']), TraineeRecord('Bob', 55, ['sql'])]
    found = find(roster, 'Alice')
    assert found is not None and found.score == 92
    assert find(roster, 'Missing') is None
    assert best_by_tag(roster, 'rust') is None
    assert load_score('88') == 88
    assert isinstance(load_score('nope'), str)


def test_json_round_trip() -> None:
    alice = TraineeRecord('Alice', 92, ['python'])
    rebuilt = TraineeRecord.from_dict(json.loads(json.dumps(alice.to_dict())))
    assert rebuilt == alice
