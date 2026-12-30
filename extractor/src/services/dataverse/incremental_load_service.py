from src.infra.clients.dataverse_client import (
    get_access_token_headers
)

from src.services.dataverse.dataverse_handler import fetch_page


async def get_incremental_batches(
    session,
    delta_link,
    page_size=5000,
    metadata=None
):
    """
    Extracts changes from Dataverse using a previously saved deltaLink.

    Args:
        session: aiohttp ClientSession.
        delta_link: Previously saved Dataverse deltaLink.
        page_size: Requested page size.
        metadata: Dictionary used to return extraction metadata.

    Yields:
        Lists containing changed records and deleted entity
        notifications returned by Dataverse.

    Metadata:
        metadata["delta_link"]: New deltaLink.
    """

    if not delta_link:
        raise ValueError(
            "A valid deltaLink is required for incremental load."
        )

    headers = get_access_token_headers()

    headers["Prefer"] = (
        f"odata.maxpagesize={page_size}"
    )

    if metadata is None:
        metadata = {}

    metadata["delta_link"] = None

    next_url = delta_link

    while next_url:

        data = await fetch_page(
            session=session,
            url=next_url,
            headers=headers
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
                    "Dataverse did not return a new deltaLink "
                    "after incremental synchronization."
                )