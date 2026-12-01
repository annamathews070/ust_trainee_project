"""Assignment 2: pathlib, datetime, and json pipeline."""

from datetime import date, datetime, timedelta
import json
import logging
from pathlib import Path
from typing import Any

from gradebook import grade, parse_line

log = logging.getLogger(__name__)

BASE_DIR: Path = Path(__file__).resolve().parent
DATA_DIR: Path = BASE_DIR / 'data'


def build_results_pipeline(data_dir: Path) -> Path:
    """Create scores.txt, parse via gradebook, and write results.json."""
    data_dir.mkdir(exist_ok=True)
    scores_file = data_dir / 'scores.txt'
    results_file = data_dir / 'results.json'

    sample_scores = '\n'.join([
        'alice:92',
        'bob:55',
        'charlie:84',
        'diana:73',
        'evan:61',
    ]) + '\n'
    scores_file.write_text(sample_scores, encoding='utf-8')

    raw_lines = [line for line in scores_file.read_text(encoding='utf-8').splitlines() if line.strip()]
    parsed_records: list[tuple[str, int]] = [parse_line(line) for line in raw_lines]

    payload: dict[str, Any] = {
        'generated': datetime.now().isoformat(timespec='seconds'),
        'count': len(parsed_records),
        'records': [
            {'name': name, 'score': score, 'grade': grade(score)}
            for name, score in parsed_records
        ],
    }

    with results_file.open('w', encoding='utf-8') as f:
        json.dump(payload, f, indent=2)

    log.info('Wrote %d records to %s', payload['count'], results_file.name)
    return results_file


def verify_and_format_results(results_file: Path) -> str:
    """Read results.json, verify count round-trip, and format timestamp for humans."""
    with results_file.open('r', encoding='utf-8') as f:
        parsed: dict[str, Any] = json.load(f)

    if parsed['count'] != len(parsed['records']):
        raise ValueError(
            f"Round-trip mismatch: count={parsed['count']} vs len={len(parsed['records'])}"
        )

    dt = datetime.strptime(parsed['generated'], '%Y-%m-%dT%H:%M:%S')
    human_ts = dt.strftime('%d %b %Y, %H:%M')
    log.info('Round-trip verified (%d records), generated: %s', parsed['count'], human_ts)
    return human_ts


def days_until(deadline_iso: str) -> int:
    """Return whole days from today until an ISO 8601 date string (YYYY-MM-DD)."""
    deadline = date.fromisoformat(deadline_iso)
    delta: timedelta = deadline - date.today()
    return delta.days


def test_bad_json(raw: str) -> dict[str, Any] | None:
    """Attempt to parse JSON, logging JSONDecodeError position details on failure."""
    try:
        return json.loads(raw)
    except json.JSONDecodeError as exc:
        log.error(
            'JSON parse failed: %s (line %d, col %d, char %d)',
            exc.msg,
            exc.lineno,
            exc.colno,
            exc.pos,
        )
        return None


def scan_json_timestamps(data_dir: Path) -> list[tuple[str, str]]:
    """Stretch: glob *.json files under data_dir and extract 'generated' timestamps."""
    found: list[tuple[str, str]] = []
    for json_path in sorted(data_dir.glob('*.json')):
        try:
            with json_path.open('r', encoding='utf-8') as f:
                data: Any = json.load(f)
            ts = data['generated']
            if not isinstance(ts, str):
                raise TypeError(f"Expected str for 'generated', got {type(ts).__name__}")
        except (OSError, json.JSONDecodeError, KeyError, TypeError) as exc:
            log.warning('Skipping unreadable JSON file %s: %s', json_path.name, exc)
            continue

        log.info('JSON file %s -> generated: %s', json_path.name, ts)
        found.append((json_path.name, ts))
    return found


def main() -> None:
    """Execute Tasks 1, 2, and Stretch for Assignment 2."""
    results_file = build_results_pipeline(DATA_DIR)
    verify_and_format_results(results_file)

    next_month_date = (date.today() + timedelta(days=30)).isoformat()
    remaining = days_until(next_month_date)
    log.info('Days until %s: %d', next_month_date, remaining)

    test_bad_json('{"name": "Alice", "score": }')
    scan_json_timestamps(DATA_DIR)


if __name__ == '__main__':
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s %(levelname)-8s %(name)s: %(message)s',
    )
    main()


# Reflection:
# Why store ISO 8601 in files and APIs but strftime only at the display edge?
# ISO 8601 (e.g. '2026-07-29T14:05:11') is unambiguous, locale-independent,
# chronologically sortable as plain text, and directly parseable across languages
# and databases. When programs exchange '29/07/26' instead:
# 1) Day/month order breaks across locales (US MM/DD/YY vs UK/India DD/MM/YY — e.g.
#    '04/07/26' could be 4 July or 7 April).
# 2) Two-digit years create century ambiguity ('26' -> 1926 or 2026).
# 3) Lexicographical sorting puts '29/07/26' after '01/12/26' even though July is
#    earlier, and missing timezone/time-unit standards corrupt date comparisons.
