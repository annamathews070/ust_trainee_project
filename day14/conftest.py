from pathlib import Path

import pytest

from assignment2_dataclasses import TraineeRecord


# Stretch: pytest automatically loads conftest.py in the test directory and injects
# its fixtures by parameter name into any test file without importing them.
@pytest.fixture
def roster() -> list[TraineeRecord]:
    return [
        TraineeRecord('Alice', 92),
        TraineeRecord('Bob', 55),
        TraineeRecord('Charlie', 78),
    ]


@pytest.fixture
def scores_file(tmp_path: Path) -> Path:
    path = tmp_path / 'scores.txt'
    path.write_text('alice:92\nbob:55\n')
    return path
