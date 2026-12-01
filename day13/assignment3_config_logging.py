import logging
import os
from pathlib import Path
import re

from dotenv import load_dotenv

from gradebook import parse_line

# .gitignore matches .env on lines 8-9 (.env and .env.*) while keeping .env.example on line 10.
load_dotenv(Path(__file__).parent / '.env')

ID_PATTERN = re.compile(r'^T-\d{4}$')


def is_valid_id(tid: str) -> bool:
    """Check whether tid matches the T-#### format."""
    return ID_PATTERN.match(tid) is not None


def extract_ids(text: str) -> list[str]:
    """Find all T-#### IDs inside text."""
    return re.findall(r'\bT-\d{4}\b', text)


def redact(text: str) -> str:
    """Replace every T-#### ID in text with 'T-****'."""
    return re.sub(r'\b(T-)\d{4}\b', r'\1****', text)


def setup_logger(log_level_name: str) -> logging.Logger:
    """Create a logger with a console handler and a DEBUG file handler."""
    logger = logging.getLogger('day13.assignment3')
    logger.setLevel(logging.DEBUG)

    console_level = getattr(logging, log_level_name.upper(), logging.INFO)
    console = logging.StreamHandler()
    console.setLevel(console_level)

    log_path = Path(__file__).parent / 'run.log'
    file_handler = logging.FileHandler(log_path)
    file_handler.setLevel(logging.DEBUG)

    console_fmt = logging.Formatter('%(asctime)s %(levelname)-8s %(name)s: %(message)s')
    # Stretch: include %(funcName)s and %(lineno)d in the file log format.
    file_fmt = logging.Formatter(
        '%(asctime)s %(levelname)-8s %(name)s [%(funcName)s:%(lineno)d]: %(message)s'
    )
    console.setFormatter(console_fmt)
    file_handler.setFormatter(file_fmt)

    logger.addHandler(console)
    logger.addHandler(file_handler)
    return logger


def main() -> None:
    data_dir = Path(os.environ.get('DATA_DIR', 'data'))
    log_level = os.environ.get('LOG_LEVEL', 'INFO')
    log = setup_logger(log_level)

    for tid in ['T-1041', 'T-9', 'XT-1041', 'T-10411']:
        log.debug('validating %s -> %s', tid, is_valid_id(tid))

    sample = 'T-1041 passed, T-2210 failed'
    found = extract_ids(sample)
    masked = redact(sample)

    # Emit one message at each of the five levels
    log.debug('data directory is %s', data_dir)
    log.info('extracted=%s | redacted=%s', found, masked)
    log.warning('some sample IDs failed validation')
    log.error('sample error level message')
    log.critical('sample critical level message')

    # Catch a planted parsing failure and log its traceback
    try:
        parse_line('alice-92')
    except ValueError:
        log.exception('failed to parse record')

    log.info('program continued after error')


if __name__ == '__main__':
    main()


# Console outputs (run twice with no code changes, only LOG_LEVEL in .env):
#
# Run 1 (LOG_LEVEL=INFO):
# 2026-12-01 10:27:22,066 INFO     day13.assignment3: extracted=['T-1041', 'T-2210'] | redacted=T-**** passed, T-**** failed
# 2026-12-01 10:27:22,066 WARNING  day13.assignment3: some sample IDs failed validation
# 2026-12-01 10:27:22,066 ERROR    day13.assignment3: sample error level message
# 2026-12-01 10:27:22,068 CRITICAL day13.assignment3: sample critical level message
# 2026-12-01 10:27:22,068 ERROR    day13.assignment3: failed to parse record
# Traceback (most recent call last):
#   ...
# ValueError: Expected 'name:score', got 'alice-92'
# 2026-12-01 10:27:22,074 INFO     day13.assignment3: program continued after error
#
# Run 2 (LOG_LEVEL=DEBUG):
# 2026-12-01 10:27:22,204 DEBUG    day13.assignment3: validating T-1041 -> True
# 2026-12-01 10:27:22,204 DEBUG    day13.assignment3: validating T-9 -> False
# 2026-12-01 10:27:22,204 DEBUG    day13.assignment3: validating XT-1041 -> False
# 2026-12-01 10:27:22,204 DEBUG    day13.assignment3: validating T-10411 -> False
# 2026-12-01 10:27:22,204 DEBUG    day13.assignment3: data directory is data
# 2026-12-01 10:27:22,204 INFO     day13.assignment3: extracted=['T-1041', 'T-2210'] | redacted=T-**** passed, T-**** failed
# 2026-12-01 10:27:22,204 WARNING  day13.assignment3: some sample IDs failed validation
# 2026-12-01 10:27:22,204 ERROR    day13.assignment3: sample error level message
# 2026-12-01 10:27:22,204 CRITICAL day13.assignment3: sample critical level message
# 2026-12-01 10:27:22,204 ERROR    day13.assignment3: failed to parse record
# Traceback (most recent call last):
#   ...
# ValueError: Expected 'name:score', got 'alice-92'
# 2026-12-01 10:27:22,209 INFO     day13.assignment3: program continued after error
#
# run.log check:
# Opened day13/run.log and confirmed DEBUG entries (with [main:63], [main:70]) and the
# full ValueError traceback from log.exception() were saved while the program continued.
#
# Stretch note:
# Lazy %-style logging like log.debug('x %s', v) skips string formatting completely
# when DEBUG is filtered out, whereas an f-string builds the string every single time.
#
# Reflection:
# Your program misbehaved at a client site yesterday and nobody was watching the console.
# Explain, concretely, how today's logging setup changes what happens next.
# Because FileHandler writes DEBUG logs and full log.exception() tracebacks to run.log
# with timestamps, function names, and line numbers, we can open run.log today and see
# the exact inputs and stack trace from the failure instead of guessing.
