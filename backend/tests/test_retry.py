import pytest
import httpx

from unittest.mock import patch

from app.utils.retry import (
    request_with_retry
)


URL = "https://example.com"

REQUEST = httpx.Request("GET", URL)


def make_response(status_code):

    return httpx.Response(
        status_code,
        request=REQUEST
    )


@patch("app.utils.retry.time.sleep")
@patch("app.utils.retry.httpx.get")
def test_successful_request(mock_get, mock_sleep):

    mock_get.return_value = make_response(200)

    response = request_with_retry(
        url=URL,
        params={}
    )

    assert response.status_code == 200
    assert mock_get.call_count == 1

    mock_sleep.assert_not_called()


@patch("app.utils.retry.time.sleep")
@patch("app.utils.retry.httpx.get")
def test_retry_after_server_error(
    mock_get,
    mock_sleep
):

    mock_get.side_effect = [
        make_response(503),
        make_response(200)
    ]

    response = request_with_retry(
        url=URL,
        params={}
    )

    assert response.status_code == 200
    assert mock_get.call_count == 2
    assert mock_sleep.call_count == 1


@patch("app.utils.retry.time.sleep")
@patch("app.utils.retry.httpx.get")
def test_permanent_client_error(
    mock_get,
    mock_sleep
):

    mock_get.return_value = make_response(404)

    with pytest.raises(httpx.HTTPStatusError):

        request_with_retry(
            url=URL,
            params={}
        )

    assert mock_get.call_count == 1

    mock_sleep.assert_not_called()


@patch("app.utils.retry.time.sleep")
@patch("app.utils.retry.httpx.get")
def test_retry_exhaustion(mock_get, mock_sleep):

    mock_get.return_value = make_response(503)

    with pytest.raises(httpx.HTTPStatusError):

        request_with_retry(
            url=URL,
            params={},
            max_attempts=3
        )

    assert mock_get.call_count == 3
    assert mock_sleep.call_count == 2


@patch("app.utils.retry.time.sleep")
@patch("app.utils.retry.httpx.get")
def test_network_timeout_retry(
    mock_get,
    mock_sleep
):

    mock_get.side_effect = [
        httpx.ReadTimeout("Timeout"),
        make_response(200)
    ]

    response = request_with_retry(
        url=URL,
        params={}
    )

    assert response.status_code == 200
    assert mock_get.call_count == 2


@patch("app.utils.retry.time.sleep")
@patch("app.utils.retry.random.uniform", return_value=0)
@patch("app.utils.retry.httpx.get")
def test_exponential_backoff(
    mock_get,
    mock_random,
    mock_sleep
):

    mock_get.side_effect = [
        make_response(503),
        make_response(503),
        make_response(200)
    ]

    request_with_retry(
        url=URL,
        params={},
        base_delay=1
    )

    delays = [
        call.args[0]
        for call in mock_sleep.call_args_list
    ]

    assert delays == [1, 2]