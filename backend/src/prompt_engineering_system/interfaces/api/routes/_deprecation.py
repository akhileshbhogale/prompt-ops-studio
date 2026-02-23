from fastapi import Response


def set_deprecation_headers(
    response: Response,
    *,
    replacement: str,
    sunset: str = "TBD",
) -> None:
    response.headers["Deprecation"] = "true"
    response.headers["Sunset"] = sunset
    response.headers["Link"] = f'<{replacement}>; rel="successor-version"'
    response.headers["Warning"] = (
        f'299 - "Deprecated endpoint. Use {replacement} instead."'
    )
