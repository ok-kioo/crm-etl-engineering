from src.infra.clients.dataverse_client import (
    DATAVERSE_URL,
    get_access_token_headers
)

from src.services.dataverse.dataverse_handler import fetch_page


async def get_initial_load_batches(
    session,
    entity_set,
    columns=None,
    filters=None,
    page_size=5000,
    metadata=None
):
    """
    Extracts all records from a Dataverse table and captures
    the initial deltaLink for future incremental synchronization.

    Args:
        session: aiohttp ClientSession.
        entity_set: Dataverse EntitySetName.
        columns: Columns to retrieve.
        filters: Optional OData filter expression.
        page_size: Requested page size.
        metadata: Dictionary used to return extraction metadata.

    Yields:
        Lists of records from each Dataverse page.

    Metadata:
        metadata["delta_link"]: Initial deltaLink.
    """

    headers = get_access_token_headers()

    headers["Prefer"] = (
        f"odata.maxpagesize={page_size}, "
        "odata.track-changes"
    )

    base_url = (
        f"{DATAVERSE_URL.rstrip('/')}"
        f"/api/data/v9.2/{entity_set}"
    )

    params = {}

    if columns:
        params["$select"] = ",".join(columns)

    if filters:
        params["$filter"] = filters

    next_url = base_url

    if metadata is None:
        metadata = {}

    metadata["delta_link"] = None

    while next_url:

        data = await fetch_page(
            session=session,
            url=next_url,
            headers=headers,
            params=params
        )

        records = data.get("value", [])

        if records:
            yield records

        next_url = data.get("@odata.nextLink")

        if not next_url:
            metadata["delta_link"] = data.get(
                "@odata.deltaLink"
            )

            if not metadata["delta_link"]:
                raise RuntimeError(
                    f"Dataverse did not return deltaLink "
                    f"for entity '{entity_set}'. "
                    "Check whether Change Tracking is enabled "
                    "and supported for this table."
                )

        # The nextLink already contains the query parameters.
        params = None