import asyncio
import os

from uuid import uuid4
from aiohttp import ClientSession, ClientTimeout

from infra.entities import ENTITIES
from infra.clients.dataverse_client import get_access_token_headers
from infra.clients.datalake_client import get_datalake_client

from core.datetime import (
    get_date_path,
    get_timestamp,
)

from services.dataverse_service import get_record_batches
from services.datalake_service import upload_batches


async def process_entity(
    entity_name,
    config,
    session,
    file_system_client,
    date_path,
    timestamp
):
    """
    Extracts an entity from Dataverse and uploads all records into a single JSON file in ADLS Gen2.

    Args:
        entity_name: Name of the entity to process.
        config: Configuration dictionary for the entity.
        session: An aiohttp ClientSession instance.
        file_system_client: ADLS Gen2 file system client.
        date_path: Date path for organizing files in ADLS Gen2.
        timestamp: Timestamp for the file name.

    Returns:
        Tuple containing the entity name and the total number of records uploaded.
    """

    batches = get_record_batches(
        session=session,
        entity_set=config["entity_set"],
        columns=config["columns"],
        page_size=5000
    )

    file_name = (
        f"{entity_name}_{timestamp}_{uuid4().hex[:8]}.json"
    )

    # Define the directory path by entity name and date
    directory_path = (
        f"bronze/{entity_name}/history/{date_path}"
    )

    total_records = await upload_batches(
        file_system_client=file_system_client,
        directory_path=directory_path,
        file_name=file_name,
        batches=batches
    )

    print(
        f"{entity_name}: {total_records} records uploaded."
    )

    return entity_name, total_records


async def main():

    failures = []

    date_path = get_date_path()
    timestamp = get_timestamp()

    auth_headers = get_access_token_headers()

    timeout = ClientTimeout(
        total=None,
        sock_connect=30,
        sock_read=120
    )

    # Maximum number of entities processed simultaneously
    semaphore = asyncio.Semaphore(4)

    # Shared asynchronous HTTP session
    async with ClientSession(
        headers=auth_headers,
        timeout=timeout
    ) as session:

        async with get_datalake_client() as datalake_client:

            file_system_client = (
                datalake_client.get_file_system_client(
                    os.getenv("CONTAINER_NAME")
                )
            )

            tasks = {
                entity_name: asyncio.create_task(
                    process_entity(
                        entity_name=entity_name,
                        config=config,
                        session=session,
                        file_system_client=file_system_client,
                        date_path=date_path,
                        timestamp=timestamp
                    )
                )
                for entity_name, config in ENTITIES.items()
            }

            results = await asyncio.gather(
                *tasks.values(),
                return_exceptions=True
            )

    for entity_name, result in zip(
        tasks.keys(),
        results
    ):

        if isinstance(result, Exception):
            
            print(
                f"Error processing {entity_name}: {result}"
            )
            failures.append(entity_name)

        else:
            name, total_records = result

            print(
                f"{name}: {total_records} records uploaded."
            )

    if failures:
        raise RuntimeError(
            f"Failed to process entities: {failures}"
        )


if __name__ == "__main__":
    asyncio.run(main())