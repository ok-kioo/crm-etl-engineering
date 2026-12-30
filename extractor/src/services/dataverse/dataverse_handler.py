import aiohttp


async def fetch_page(session, url, headers, params=None):
    """
    Fetches a single page of records from Dataverse.

    Args:
        session: An aiohttp ClientSession instance.
        url: The URL to fetch.
        headers: Headers to include in the request.
        params: Query parameters for the request.

    Returns:
        The JSON response from the request.
    """
    
    async with session.get(
        url,
        params=params,
        headers=headers
    ) as response:

        if response.status >= 400:
            error_body = await response.text()

            raise RuntimeError(
                f"Dataverse error: "
                f"{response.status} - {error_body}"
            )

        return await response.json()