"""Assignment 3: regex validation/redaction, .env config, and logging."""

import logging
import os
from pathlib import Path
import re

from dotenv import load_dotenv

from gradebook import parse_line

BASE_DIR: Path = Path(__file__).resolve().parent

# Confirmed in repo-root `.gitignore` (line 7: `.env`, line 8: `.env.*`) so real
# environment values stay untracked while `.env.example` (line 9: `!.env.example`) is committed.
load_dotenv(BASE_DIR / '.env')

ID_PATTERN: re.Pattern[str] = re.compile(r'^T-\d{4}\Z')
FIND_ID_PATTERN: re.Pattern[str] = re.compile(r'\bT-\d{4}\b')
REDACT_ID_PATTERN: re.Pattern[str] = re.compile(r'\b(T-)\d{4}\b')


def is_valid_id(tid: str) -> bool:
    """Return True if tid strictly matches the anchored T-#### format."""
    return ID_PATTERN.match(tid) is not None


def extract_ids(text: str) -> list[str]:
    """Return all T-#### trainee IDs found in text."""
    return FIND_ID_PATTERN.findall(text)


def redact(text: str) -> str:
    """Replace every T-#### ID in text with 'T-****' using a capturing group."""
    return REDACT_ID_PATTERN.sub(r'\1****', text)


def configure_logger(name: str, log_level_name: str, log_file: Path) -> logging.Logger:
    """Configure a logger with a .env-controlled console handler and DEBUG file handler."""
    logger = logging.getLogger(name)
    logger.setLevel(logging.DEBUG)
    logger.propagate = False

    if logger.handlers:
        logger.handlers.clear()

    console_level = getattr(logging, log_level_name.upper(), logging.INFO)
    console_handler = logging.StreamHandler()
    console_handler.setLevel(console_level)

    file_handler = logging.FileHandler(log_file, encoding='utf-8')
    file_handler.setLevel(logging.DEBUG)

    console_fmt = logging.Formatter('%(asctime)s %(levelname)-8s %(name)s: %(message)s')
    # Stretch: add %(funcName)s and %(lineno)d to the file formatter for pinpoint diagnostics.
    file_fmt = logging.Formatter(
        '%(asctime)s %(levelname)-8s %(name)s [%(funcName)s:%(lineno)d]: %(message)s'
    )

    console_handler.setFormatter(console_fmt)
    file_handler.setFormatter(file_fmt)
    logger.addHandler(console_handler)
    logger.addHandler(file_handler)
    return logger


def run_demo(log: logging.Logger, data_dir: Path) -> None:
    """Run regex checks, five-level logging, and planted exception capture."""
    sample_ids = ['T-1041', 'T-9', 'XT-1041', 'T-10411']
    for tid in sample_ids:
        log.debug('ID check %s -> %s', tid, is_valid_id(tid))

    assert is_valid_id('T-1041') is True
    assert is_valid_id('T-9') is False
    assert is_valid_id('XT-1041') is False
    assert is_valid_id('T-10411') is False

    sample_text = 'T-1041 passed, T-2210 failed'
    extracted = extract_ids(sample_text)
    redacted = redact(sample_text)
    assert extracted == ['T-1041', 'T-2210']
    assert redacted == 'T-**** passed, T-**** failed'

    # Emit one message at each of the five levels
    log.debug('DEBUG: configured DATA_DIR=%s', data_dir)
    log.info('INFO: extracted=%s | redacted=%r', extracted, redacted)
    log.warning('WARNING: sample invalid IDs detected in batch')
    log.error('ERROR: simulated recoverable validation error')
    log.critical('CRITICAL: simulated critical alert')

    # Task 2.3: catch a planted parsing failure and log full traceback with log.exception
    try:
        parse_line('alice-92')
    except ValueError:
        log.exception('Planted parsing failure while reading record')

    log.info('Program continued cleanly after capturing planted parsing exception')


def main() -> None:
    """Load .env configuration, configure logging, and execute Assignment 3."""
    data_dir = Path(os.environ.get('DATA_DIR', 'data'))
    log_level_name = os.environ.get('LOG_LEVEL', 'INFO')
    log_file = BASE_DIR / 'run.log'

    log = configure_logger(__name__, log_level_name, log_file)
    run_demo(log, data_dir)


if __name__ == '__main__':
    main()


# ==============================================================================
# Observed outputs (run twice with no code changes — only LOG_LEVEL in .env):
#
# Run 1 (LOG_LEVEL=INFO in .env):
# 2026-12-01 10:23:12,732 INFO     __main__: INFO: extracted=['T-1041', 'T-2210'] | redacted='T-**** passed, T-**** failed'
# 2026-12-01 10:23:12,732 WARNING  __main__: WARNING: sample invalid IDs detected in batch
# 2026-12-01 10:23:12,732 ERROR    __main__: ERROR: simulated recoverable validation error
# 2026-12-01 10:23:12,732 CRITICAL __main__: CRITICAL: simulated critical alert
# 2026-12-01 10:23:12,733 ERROR    __main__: Planted parsing failure while reading record
# Traceback (most recent call last):
#   ...
# ValueError: Expected 'name:score' format, got: 'alice-92'
# 2026-12-01 10:23:12,739 INFO     __main__: Program continued cleanly after capturing planted parsing exception
#
# Run 2 (LOG_LEVEL=DEBUG in .env — no code changes):
# 2026-12-01 10:23:13,033 DEBUG    __main__: ID check T-1041 -> True
# 2026-12-01 10:23:13,033 DEBUG    __main__: ID check T-9 -> False
# 2026-12-01 10:23:13,033 DEBUG    __main__: ID check XT-1041 -> False
# 2026-12-01 10:23:13,033 DEBUG    __main__: ID check T-10411 -> False
# 2026-12-01 10:23:13,033 DEBUG    __main__: DEBUG: configured DATA_DIR=data
# 2026-12-01 10:23:13,034 INFO     __main__: INFO: extracted=['T-1041', 'T-2210'] | redacted='T-**** passed, T-**** failed'
# 2026-12-01 10:23:13,034 WARNING  __main__: WARNING: sample invalid IDs detected in batch
# 2026-12-01 10:23:13,034 ERROR    __main__: ERROR: simulated recoverable validation error
# 2026-12-01 10:23:13,034 CRITICAL __main__: CRITICAL: simulated critical alert
# 2026-12-01 10:23:13,034 ERROR    __main__: Planted parsing failure while reading record
# Traceback (most recent call last):
#   ...
# ValueError: Expected 'name:score' format, got: 'alice-92'
# 2026-12-01 10:23:13,039 INFO     __main__: Program continued cleanly after capturing planted parsing exception
#
# run.log confirmation:
# Opened `day13/run.log` after the runs and confirmed both DEBUG lines (with
# `[run_demo:<lineno>]` from the Stretch file formatter) and the full ValueError
# traceback from `log.exception(...)` were recorded to disk while the following
# INFO line ("Program continued cleanly...") executed normally.
#
# Stretch note — Why lazy %-style arguments (`log.debug('x %s', v)`) beat f-strings:
# An f-string like `log.debug(f'x {expensive(v)}')` is evaluated eagerly BEFORE
# `log.debug()` is even called, wasting CPU and formatting memory even when DEBUG
# is filtered out. Passing `('x %s', v)` defers string interpolation until the
# logger confirms the message level actually passes a handler's threshold.
#
# Reflection:
# Your program misbehaved at a client site yesterday and nobody was watching the console.
# Explain, concretely, how today's logging setup changes what happens next.
# Because `FileHandler('run.log')` records at DEBUG level with timestamps, logger
# names, function names, line numbers, and full `log.exception()` tracebacks even
# when the console is quiet (INFO) or unattended, we can open `run.log` today and
# inspect the exact timeline of inputs, config values, warnings, and the full stack
# trace at the moment of failure instead of guessing or asking the client to
# reproduce the bug.
# ==============================================================================
