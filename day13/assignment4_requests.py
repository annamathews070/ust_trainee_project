from collections.abc import Callable
from functools import wraps
import logging
import os
from pathlib import Path
import time
from typing import Any

from dotenv import load_dotenv
import requests

load_dotenv(Path(__file__).parent / '.env')
API_BASE = os.environ['API_BASE'].rstrip('/')

log = logging.getLogger(__name__)

# Task 2: module-level Session sharing headers and connection pool
session = requests.Session()
session.headers.update({'Accept': 'application/json'})


def timed(func: Callable[..., Any]) -> Callable[..., Any]:
    """Stretch: Day 9 decorator logging call duration at DEBUG level."""
    @wraps(func)
    def wrapper(*args: Any, **kwargs: Any) -> Any:
        start = time.perf_counter()
        result = func(*args, **kwargs)
        elapsed = time.perf_counter() - start
        log.debug('%s took %.3fs', func.__name__, elapsed)
        return result
    return wrapper


def call_api(fn: Callable[..., requests.Response], url: str, **kwargs: Any) -> requests.Response | None:
    """Run an HTTP call, check status, and catch request errors."""
    try:
        resp = fn(url, **kwargs)
        resp.raise_for_status()
        return resp
    except requests.exceptions.Timeout:
        log.error('API timed out: %s', url)
    except requests.exceptions.ConnectionError:
        log.error('API unreachable: %s', url)
    except requests.exceptions.HTTPError as e:
        log.error('bad response: %s', e.response.status_code)
    except requests.exceptions.RequestException:
        log.exception('unexpected HTTP failure: %s', url)
    return None


def run_five_verbs() -> None:
    """Task 1: GET, GET with params, POST, PUT, DELETE, plus failure drill."""
    resp = call_api(requests.get, f'{API_BASE}/users', timeout=5)
    if resp is not None:
        log.info('fetched %d users', len(resp.json()))

    resp = call_api(requests.get, f'{API_BASE}/users', params={'id': 3}, timeout=5)
    if resp is not None:
        users = resp.json()
        if users:
            log.info('user 3: %s', users[0]['name'])

    new_post = {'title': 'Sprint 1 done', 'body': 'Day 13 requests', 'userId': 1}
    resp = call_api(requests.post, f'{API_BASE}/posts', json=new_post, timeout=5)
    if resp is not None:
        log.info('created post id=%s status=%d', resp.json().get('id'), resp.status_code)

    updated = {'id': 1, 'title': 'Sprint 1 updated', 'body': 'Day 13 requests', 'userId': 1}
    resp = call_api(requests.put, f'{API_BASE}/posts/1', json=updated, timeout=5)
    if resp is not None:
        log.info('updated post status=%d', resp.status_code)

    resp = call_api(requests.delete, f'{API_BASE}/posts/1', timeout=5)
    if resp is not None:
        log.info('deleted post status=%d', resp.status_code)

    # Failure drill: 404, Timeout, ConnectionError
    call_api(requests.get, f'{API_BASE}/users/9999', timeout=5)
    call_api(requests.get, API_BASE, timeout=0.001)
    call_api(requests.get, 'https://no-such-host.invalid', timeout=5)


# Corresponds to Sprint 4 service: get_all()
@timed
def get_all_users() -> list[dict]:
    """Fetch all users using the shared Session."""
    resp = call_api(session.get, f'{API_BASE}/users', timeout=5)
    return resp.json() if resp is not None else []


# Corresponds to Sprint 4 service: get_one(user_id)
@timed
def get_user(user_id: int) -> dict | None:
    """Fetch one user by ID using the shared Session."""
    resp = call_api(session.get, f'{API_BASE}/users/{user_id}', timeout=5)
    return resp.json() if resp is not None else None


# Corresponds to Sprint 4 service: create(payload)
@timed
def create_post(title: str, body: str, user_id: int) -> dict:
    """Create a post using the shared Session."""
    payload = {'title': title, 'body': body, 'userId': user_id}
    resp = call_api(session.post, f'{API_BASE}/posts', json=payload, timeout=5)
    return resp.json() if resp is not None else {}


if __name__ == '__main__':
    level_name = os.environ.get('LOG_LEVEL', 'INFO').upper()
    logging.basicConfig(
        level=getattr(logging, level_name, logging.INFO),
        format='%(asctime)s %(levelname)-8s %(name)s: %(message)s',
    )

    run_five_verbs()

    users = get_all_users()
    log.info('get_all_users -> %d users', len(users))

    user = get_user(1)
    log.info('get_user(1) -> %s', user['name'] if user else None)

    created = create_post('Services layer', 'Session demo', 1)
    log.info('create_post -> %s', created)


# Reflection:
# Why is a missing timeout= on a requests call a production incident waiting to happen?
# Without timeout=, requests uses timeout=None and waits forever on the socket if a
# server hangs or drops packets silently. That Python thread stays blocked forever, and
# in a web app like Flask every incoming request that hits that endpoint ties up another
# worker until all workers are stuck and the whole app stops responding.
