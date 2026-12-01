"""Assignment 4: HTTP client operations and miniature services layer with requests."""

from collections.abc import Callable
from functools import wraps
import logging
import os
from pathlib import Path
import time
from typing import Any, ParamSpec, TypeVar

from dotenv import load_dotenv
import requests

BASE_DIR: Path = Path(__file__).resolve().parent
load_dotenv(BASE_DIR / '.env')

API_BASE: str = os.environ['API_BASE'].rstrip('/')
DEFAULT_TIMEOUT: float = 5.0

log = logging.getLogger(__name__)

# Task 2.1: module-level Session sharing headers and pooled TCP connections
session = requests.Session()
session.headers.update({'Accept': 'application/json'})

P = ParamSpec('P')
R = TypeVar('R')


def timed(func: Callable[P, R]) -> Callable[P, R]:
    """Stretch: Day 9 decorator logging call duration at DEBUG level."""

    @wraps(func)
    def wrapper(*args: P.args, **kwargs: P.kwargs) -> R:
        start = time.perf_counter()
        try:
            return func(*args, **kwargs)
        finally:
            elapsed = time.perf_counter() - start
            log.debug('%s finished in %.3fs', func.__name__, elapsed)

    return wrapper


def _send_request(
    client: requests.Session | Any,
    method: str,
    url: str,
    *,
    timeout: float = DEFAULT_TIMEOUT,
    params: dict[str, Any] | None = None,
    json_body: dict[str, Any] | None = None,
) -> requests.Response | None:
    """Execute an HTTP call with mandatory timeout, status check, and error ladder."""
    try:
        resp = client.request(
            method=method,
            url=url,
            params=params,
            json=json_body,
            timeout=timeout,
        )
        resp.raise_for_status()
        return resp
    except requests.exceptions.Timeout:
        log.error('API timed out (%s %s, timeout=%ss)', method, url, timeout)
    except requests.exceptions.ConnectionError:
        log.error('API unreachable (%s %s)', method, url)
    except requests.exceptions.HTTPError as exc:
        status = exc.response.status_code if exc.response is not None else 'unknown'
        log.error('bad response: %s (%s %s)', status, method, url)
    except requests.exceptions.RequestException:
        log.exception('unexpected HTTP failure (%s %s)', method, url)
    return None


def run_five_verbs_and_failure_drill() -> None:
    """Task 1: exercise GET, GET with params, POST, PUT, DELETE, and 3-way failure drill."""
    # 1. GET /users
    resp = _send_request(requests, 'GET', f'{API_BASE}/users')
    if resp is not None:
        users = resp.json()
        log.info('fetched %d users', len(users))

    # 2. GET /users?id=3 via params=
    resp = _send_request(requests, 'GET', f'{API_BASE}/users', params={'id': 3})
    if resp is not None:
        matched_users = resp.json()
        if matched_users:
            print(matched_users[0]['name'], flush=True)

    # 3. POST /posts with json=
    new_post = {'title': 'Sprint 1 done', 'body': 'Day 13 requests lab', 'userId': 1}
    resp = _send_request(requests, 'POST', f'{API_BASE}/posts', json_body=new_post)
    if resp is not None:
        created = resp.json()
        log.info('created post id=%s with status %d', created.get('id'), resp.status_code)

    # 4. PUT /posts/1 with changed title
    updated_post = {'id': 1, 'title': 'Sprint 1 updated', 'body': 'Day 13 requests lab', 'userId': 1}
    resp = _send_request(requests, 'PUT', f'{API_BASE}/posts/1', json_body=updated_post)
    if resp is not None:
        log.info('updated post 1 with status %d (title=%r)', resp.status_code, resp.json().get('title'))

    # 5. DELETE /posts/1
    resp = _send_request(requests, 'DELETE', f'{API_BASE}/posts/1')
    if resp is not None:
        log.info('deleted post 1 with status %d', resp.status_code)

    # Failure drill: 404, Timeout, ConnectionError
    _send_request(requests, 'GET', f'{API_BASE}/users/9999', timeout=DEFAULT_TIMEOUT)
    _send_request(requests, 'GET', API_BASE, timeout=0.001)
    _send_request(requests, 'GET', 'https://no-such-host.invalid', timeout=DEFAULT_TIMEOUT)


# Sprint 4 service mapping:
#   get_all_users() -> Sprint 4 services.get_all()
@timed
def get_all_users() -> list[dict[str, Any]]:
    """Fetch all users using the shared Session; return [] on any HTTP failure."""
    resp = _send_request(session, 'GET', f'{API_BASE}/users')
    if resp is None:
        return []
    return resp.json()


# Sprint 4 service mapping:
#   get_user(user_id) -> Sprint 4 services.get_one(user_id)
@timed
def get_user(user_id: int) -> dict[str, Any] | None:
    """Fetch a single user by ID using the shared Session; return None on failure."""
    resp = _send_request(session, 'GET', f'{API_BASE}/users/{user_id}')
    if resp is None:
        return None
    return resp.json()


# Sprint 4 service mapping:
#   create_post(title, body, user_id) -> Sprint 4 services.create(payload)
@timed
def create_post(title: str, body: str, user_id: int) -> dict[str, Any] | None:
    """Create a post using the shared Session; return parsed JSON or None on failure."""
    payload = {'title': title, 'body': body, 'userId': user_id}
    resp = _send_request(session, 'POST', f'{API_BASE}/posts', json_body=payload)
    if resp is None:
        return None
    return resp.json()


def main() -> None:
    """Run Task 1 (five verbs + failure drill) and Task 2 (Session services layer)."""
    run_five_verbs_and_failure_drill()

    all_users = get_all_users()
    log.info('Service get_all_users returned %d users', len(all_users))

    user_one = get_user(1)
    log.info('Service get_user(1) -> %s', user_one.get('name') if user_one else None)

    missing_user = get_user(9999)
    log.info('Service get_user(9999) -> %s', missing_user)

    created = create_post('Services layer', 'Session + @timed demo', 1)
    log.info('Service create_post -> %s', created)


if __name__ == '__main__':
    log_level_name = os.environ.get('LOG_LEVEL', 'INFO').upper()
    logging.basicConfig(
        level=getattr(logging, log_level_name, logging.INFO),
        format='%(asctime)s %(levelname)-8s %(name)s: %(message)s',
    )
    main()


# Reflection:
# Why is a missing timeout= on a requests call a production incident waiting to happen?
# Walk through exactly what your program does while a dead server says nothing.
# By default, `requests` has `timeout=None`, meaning the underlying OS socket waits
# indefinitely for TCP packets. When a remote server accepts a connection (or drops
# packets silently behind a firewall/load balancer) and never sends bytes back:
# 1) The calling Python thread blocks forever inside socket `recv()`, never raising
#    an exception and never reaching fallback/cleanup code.
# 2) In a web server (like Flask/Gunicorn in Sprint 4), every incoming request
#    that calls that dead upstream consumes one worker thread/process permanently.
# 3) Within minutes all worker slots are stuck waiting, causing cascading failure:
#    healthy endpoints stop responding, queues back up, and the entire service
#    goes down until restarted. Always passing `timeout=` bounds the wait and lets
#    `requests.exceptions.Timeout` trigger graceful degradation.
