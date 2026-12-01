from unittest.mock import Mock, patch

import requests

from services import API_BASE, create_post, get_user, retry


def test_get_user_success() -> None:
    fake = Mock()
    fake.json.return_value = {'id': 3, 'name': 'Alice'}

    with patch('services.requests.get', return_value=fake) as mock_get:
        user = get_user(3)

    assert user == {'id': 3, 'name': 'Alice'}
    mock_get.assert_called_once()


def test_get_user_timeout_returns_none() -> None:
    with patch('services.requests.get', side_effect=requests.exceptions.Timeout):
        assert get_user(3) is None


def test_get_user_connection_error_returns_none() -> None:
    with patch('services.requests.get', side_effect=requests.exceptions.ConnectionError):
        assert get_user(3) is None


def test_get_user_http_error_returns_none() -> None:
    fake_resp = Mock()
    fake_resp.status_code = 404
    err = requests.exceptions.HTTPError(response=fake_resp)
    fake_resp.raise_for_status.side_effect = err

    with patch('services.requests.get', return_value=fake_resp):
        assert get_user(9999) is None


def test_create_post_calls_session_with_json() -> None:
    fake = Mock()
    fake.json.return_value = {'id': 101, 'title': 'Hello'}

    with patch('services.session.post', return_value=fake) as mock_post:
        created = create_post('Hello', 'World', 1)

    assert created == {'id': 101, 'title': 'Hello'}
    mock_post.assert_called_once_with(
        f'{API_BASE}/posts',
        json={'title': 'Hello', 'body': 'World', 'userId': 1},
        timeout=5,
    )


def test_retry_wrapper_recovers_after_timeout() -> None:
    fake = Mock()
    fake.json.return_value = {'id': 3, 'name': 'Alice'}
    reliable_get_user = retry(attempts=2)(get_user)

    with patch(
        'services.requests.get',
        side_effect=[requests.exceptions.Timeout, fake],
    ) as mock_get:
        user = reliable_get_user(3)

    assert user == {'id': 3, 'name': 'Alice'}
    assert mock_get.call_count == 2


# Initial coverage (`pytest --cov=gradebook --cov=services --cov-report=term-missing test_gradebook.py test_services.py`):
#   Name           Stmts   Miss  Cover   Missing
#   --------------------------------------------
#   gradebook.py      28      2    93%   30, 38
#   services.py       55     14    75%   26, 43-46, 59-67
#   --------------------------------------------
#   TOTAL             83     16    81%
#
# Improved coverage after adding `test_get_user_http_error_returns_none` and refactoring shared error handling:
#   Name           Stmts   Miss  Cover   Missing
#   --------------------------------------------
#   gradebook.py      28      2    93%   30, 38
#   services.py       46      3    93%   26, 45-46
#   --------------------------------------------
#   TOTAL             74      5    93%
#
# Final coverage: 93% total (93% on services.py); next I would test the `RequestException` fallback (lines 45-46).
#
# Reflection:
# 1) Classroom or demo Wi-Fi dropping out no longer breaks the test suite mid-review.
# 2) External API rate limits, slow responses, or temporary server downtime on
#    jsonplaceholder.typicode.com cannot cause flaky test failures.
