from datetime import date, datetime, timedelta
import json
import logging
from pathlib import Path

from gradebook import grade, parse_line

log = logging.getLogger(__name__)

DATA_DIR = Path(__file__).parent / 'data'


def build_results(data_dir: Path) -> Path:
    """Create scores.txt, parse records, and save results.json."""
    data_dir.mkdir(exist_ok=True)
    scores_path = data_dir / 'scores.txt'
    results_path = data_dir / 'results.json'

    scores_path.write_text(
        'alice:92\nbob:55\ncharlie:84\ndiana:73\nevan:61\n'
    )

    lines = scores_path.read_text().splitlines()
    records = [parse_line(line) for line in lines if line.strip()]

    payload = {
        'generated': datetime.now().isoformat(timespec='seconds'),
        'count': len(records),
        'records': [
            {'name': name, 'score': score, 'grade': grade(score)}
            for name, score in records
        ],
    }

    with results_path.open('w') as f:
        json.dump(payload, f, indent=2)

    log.info('wrote %d records to %s', payload['count'], results_path.name)
    return results_path


def verify_results(results_path: Path) -> str:
    """Read results.json back, check the count, and format the timestamp."""
    with results_path.open() as f:
        parsed = json.load(f)

    if parsed['count'] != len(parsed['records']):
        raise ValueError('record count does not match')

    dt = datetime.strptime(parsed['generated'], '%Y-%m-%dT%H:%M:%S')
    formatted = dt.strftime('%d %b %Y, %H:%M')
    log.info('verified %d records, generated %s', parsed['count'], formatted)
    return formatted


def days_until(deadline_iso: str) -> int:
    """Return days remaining from today until an ISO date string."""
    deadline = date.fromisoformat(deadline_iso)
    delta: timedelta = deadline - date.today()
    return delta.days


def try_bad_json(raw: str) -> None:
    """Parse broken JSON and log the error position."""
    try:
        json.loads(raw)
    except json.JSONDecodeError as e:
        log.error('bad json: %s (line %d, col %d, pos %d)', e.msg, e.lineno, e.colno, e.pos)


def list_json_timestamps(data_dir: Path) -> None:
    """Stretch: scan *.json files in data_dir and log their generated timestamps."""
    for path in sorted(data_dir.glob('*.json')):
        try:
            with path.open() as f:
                data = json.load(f)
            ts = data['generated']
        except (OSError, json.JSONDecodeError, KeyError) as e:
            log.warning('skipping %s: %s', path.name, e)
            continue
        log.info('%s -> %s', path.name, ts)


def main() -> None:
    results_path = build_results(DATA_DIR)
    verify_results(results_path)

    next_month = (date.today() + timedelta(days=30)).isoformat()
    log.info('days until %s: %d', next_month, days_until(next_month))

    try_bad_json('{"name": "Alice", "score": }')
    list_json_timestamps(DATA_DIR)


if __name__ == '__main__':
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s %(levelname)-8s %(name)s: %(message)s',
    )
    main()


# Reflection:
# Why store ISO 8601 in files and APIs but strftime only at the display edge?
# ISO 8601 is unambiguous across countries, sorts properly as plain text, and parses
# cleanly in any language. If programs exchange '29/07/26' instead, US vs UK date order
# gets mixed up (like '04/07/26'), two-digit years lose the century, and text sorting
# puts July after December.
