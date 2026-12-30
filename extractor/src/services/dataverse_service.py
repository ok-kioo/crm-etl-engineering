
import requests

from infra.clients.dataverse_client import (
    DATAVERSE_URL,
    get_access_token_headers
)


def get_records(
    entity_set,
    columns=None,
    filters=None,
    page_size=5000
):
    """
    Fetches records from any Dataverse table.

    Args:
        entity_set: Dataverse entity set name.
        columns: List of columns to retrieve.
        filters: Optional OData filter expression.
        page_size: Maximum page size requested.

    Returns:
        List of records.
    """

    headers = get_access_token_headers()

    headers["Prefer"] = f"odata.maxpagesize={page_size}"

    url = f"{DATAVERSE_URL}/api/data/v9.2/{entity_set}"

    params = {}

    if columns:
        params["$select"] = ",".join(columns)

    if filters:
        params["$filter"] = filters

    records = []

    while url:

        response = requests.get(
            url,
            headers=headers,
            params=params if params else None,
            timeout=60
        )

        if not response.ok:
            raise Exception(
                f"Error fetching {entity_set}: "
                f"{response.status_code} - {response.text}"
            )

        result = response.json()

        records.extend(result.get("value", []))

        # Dataverse provides the complete URL for the next page.
        url = result.get("@odata.nextLink")

        # nextLink already contains the query parameters.
        params = None

    return records
