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