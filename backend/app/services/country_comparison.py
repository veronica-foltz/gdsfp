import httpx

from app.services.country_profile import (
    build_country_profile
)


def get_country_profiles(
    country_codes: list
) -> dict:

    if not country_codes:
        raise ValueError(
            "At least one country is required"
        )

    normalized_codes = [
        code.strip().upper()
        for code in country_codes
    ]

    unique_codes = list(
        dict.fromkeys(normalized_codes)
    )

    if len(unique_codes) > 10:
        raise ValueError(
            "A maximum of 10 countries is allowed"
        )

    profiles = {}

    errors = {}

    for country_code in unique_codes:

        try:

            profile = build_country_profile(
                country_code
            )

            profiles[country_code] = profile

        except ValueError as error:

            errors[country_code] = str(error)

        except httpx.TimeoutException:

            errors[country_code] = (
                "World Bank API timed out"
            )

        except httpx.HTTPError:

            errors[country_code] = (
                "World Bank API request failed"
            )

    return {
        "requested_countries": len(unique_codes),
        "successful_countries": len(profiles),
        "failed_countries": len(errors),
        "profiles": profiles,
        "errors": errors
    }