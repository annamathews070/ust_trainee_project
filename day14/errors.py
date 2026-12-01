class GradebookError(Exception):
    """Base error for gradebook operations."""


class RecordFormatError(GradebookError):
    """Raised when a raw record string is badly formatted."""


class ScoreRangeError(GradebookError):
    """Raised when a score is outside 0..100."""

    def __init__(self, value: int) -> None:
        self.value = value
        super().__init__(f'score must be 0-100, got {value}')
