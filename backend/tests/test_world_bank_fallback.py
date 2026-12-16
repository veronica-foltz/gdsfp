from unittest.mock import patch, Mock

import httpx

from app.services.world_bank import (
    get_indicator,
    clear_economic_cache
)


def test_world_bank_timeout_fallback():

    clear_economic_cache()

    response = Mock()

    response.json.return_value = [
        {"sourceid": "2"},
        [
            {"date": "2024", "value": 115.79},
            {"date": "2023", "value": 112.50}
        ]
    ]

    try:
        with patch(
            "app.services.world_bank.request_with_retry"
        ) as mock_request:

            mock_request.side_effect = [
                httpx.ReadTimeout("Request timed out"),
                response
            ]

            result = get_indicator(
                "USA",
                "GC.DOD.TOTL.GD.ZS"
            )

            assert len(result) == 2
            assert result[0]["year"] == 2024
            assert result[0]["value"] == 115.79

            assert mock_request.call_count == 2

            primary = mock_request.call_args_list[0]
            fallback = mock_request.call_args_list[1]

            assert primary.kwargs["params"]["source"] == 2
            assert "source" not in fallback.kwargs["params"]

    finally:
        clear_economic_cache()
    
def test_world_bank_502_fallback():
    clear_economic_cache()

    request = httpx.Request(
        "GET", "https://api.worldbank.org"
    )

    error_response = httpx.Response(
        502, request=request
    )

    response = Mock()
    response.json.return_value = [
        {"sourceid": "2"},
        [{"date": "2024", "value": 250.0}]
    ]

    try:
        with patch(
            "app.services.world_bank.request_with_retry"
        ) as mock_request:

            mock_request.side_effect = [
                httpx.HTTPStatusError(
                    "Bad Gateway",
                    request=request,
                    response=error_response
                ),
                response
            ]

            result = get_indicator(
                "JPN", "GC.DOD.TOTL.GD.ZS"
            )

            assert len(result) == 1
            assert result[0]["value"] == 250.0
            assert mock_request.call_count == 2

            primary = mock_request.call_args_list[0]
            fallback = mock_request.call_args_list[1]

            assert primary.kwargs["params"]["source"] == 2
            assert "source" not in fallback.kwargs["params"]

    finally:
        clear_economic_cache()


def test_world_bank_404_does_not_fallback():
    import pytest

    clear_economic_cache()

    request = httpx.Request(
        "GET", "https://api.worldbank.org"
    )

    response = httpx.Response(
        404, request=request
    )

    try:
        with patch(
            "app.services.world_bank.request_with_retry"
        ) as mock_request:

            mock_request.side_effect = httpx.HTTPStatusError(
                "Not Found",
                request=request,
                response=response
            )

            with pytest.raises(httpx.HTTPStatusError):
                get_indicator(
                    "DEU", "GC.DOD.TOTL.GD.ZS"
                )

            assert mock_request.call_count == 1

    finally:
        clear_economic_cache()


def test_world_bank_fallback_rejects_wrong_source():
    import pytest

    clear_economic_cache()

    response = Mock()
    response.json.return_value = [
        {"sourceid": "3"},
        [{"date": "2024", "value": 100.0}]
    ]

    try:
        with patch(
            "app.services.world_bank.request_with_retry"
        ) as mock_request:

            mock_request.side_effect = [
                httpx.ReadTimeout("Request timed out"),
                response
            ]

            with pytest.raises(
                ValueError,
                match="Unexpected World Bank data source"
            ):
                get_indicator(
                    "JPN", "GC.DOD.TOTL.GD.ZS"
                )

            assert mock_request.call_count == 2

    finally:
        clear_economic_cache()