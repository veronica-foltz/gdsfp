import re


COUNTRY_CODE_PATTERN = re.compile(
    r"^[A-Z]{3}$"
)


def validate_country_code(
    country_code: str
) -> str:

    normalized_code = (
        country_code.strip().upper()
    )

    if not COUNTRY_CODE_PATTERN.fullmatch(
        normalized_code
    ):

        raise ValueError(
            "Country code must contain "
            "exactly three ASCII letters"
        )

    return normalized_code