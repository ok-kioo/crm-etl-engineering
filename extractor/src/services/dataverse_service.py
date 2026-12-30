import aiohttp

from infra.clients.dataverse_client import (
    DATAVERSE_URL,
    get_access_token_headers
)


async def get_record_batches(
    session,
    entity_set,
    columns=None,
    filters=None,
    page_size=5000
):
    """
    Fetches records from any Dataverse table.

    Args:
        session: An aiohttp ClientSession instance.
        entity_set: Dataverse entity set name.
        columns: List of columns to retrieve.
        filters: Optional OData filter expression.
        page_size: Maximum page size requested.

    Returns:
        List of records.
    """
    
    headers = get_access_token_headers()

    headers["Prefer"] = f"odata.maxpagesize={page_size}"

    base_url = (
        f"{DATAVERSE_URL}/api/data/v9.2/{entity_set}"
    )

    params = {}

    if columns:
        params["$select"] = ",".join(columns)

    if filters:
        params["$filter"] = filters

    next_url = base_url

    while next_url:
        async with session.get(
            next_url,
            params=params,
            headers=headers
        ) as response:

            if response.status >= 400:
                error_body = await response.text()

                raise RuntimeError(
                    f"Error fetching {entity_set}: "
                    f"{response.status} - {error_body}"
                )

            data = await response.json()

        records = data.get("value", [])

        if records:
            yield records

        next_url = data.get("@odata.nextLink")

        # Reset params for subsequent requests to avoid duplicating query parameters
        params = None
