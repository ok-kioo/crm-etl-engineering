import asyncio
import os

from aiohttp import ClientSession, ClientTimeout

from src.infra.entities import ENTITIES
from src.infra.clients.datalake_client import get_datalake_client

from src.core.datetime import (
    get_date_path,
    get_timestamp,
)

from src.services.dataverse.initial_load_service import (
    get_initial_load_batches,
)

from src.services.dataverse.incremental_load_service import (
    get_incremental_batches,
)

from src.services.datalake.initial_upload_service import (
    upload_initial_load,
)

from src.services.datalake.incremental_upload_service import (
    upload_incremental_changes,
)

from src.infra.repository.checkpoint_repository import (
    get_delta_link,
    save_delta_link,
)


async def process_entity(
    entity_name,
    config,
    session,
    file_system_client,
    date_path,
    timestamp,
    semaphore,
):
    """
    Processes one Dataverse entity.

    Performs an initial load if no checkpoint exists.
    Otherwise, performs an incremental load using the saved deltaLink.
    """

    async with semaphore:

        metadata = {}

        # Retrieve the last saved deltaLink for this entity
        delta_link = await get_delta_link(
            file_system_client=file_system_client,
            entity_name=entity_name,
        )

        if delta_link is None:

            print(f"{entity_name}: starting initial load.")

            batches = get_initial_load_batches(
                session=session,
                entity_set=config["entity_set"],
                columns=config["columns"],
                page_size=5000,
                metadata=metadata,
            )

            total_records = await upload_initial_load(
                file_system_client=file_system_client,
                entity_name=entity_name,
                timestamp=timestamp,
                batches=batches,
            )

        else:

            print(f"{entity_name}: starting incremental load.")

            batches = get_incremental_batches(
                session=session,
                delta_link=delta_link,
                page_size=5000,
                metadata=metadata,
            )

            total_records = await upload_incremental_changes(
                file_system_client=file_system_client,
                entity_name=entity_name,
                date_path=date_path,
                timestamp=timestamp,
                batches=batches,
            )

        # The new deltaLink is available after the generator is exhausted
        new_delta_link = metadata.get("delta_link")

        if not new_delta_link:
            raise RuntimeError(
                f"{entity_name}: no deltaLink returned by Dataverse."
            )

        # Update checkpoint only after successful upload
        await save_delta_link(
            file_system_client=file_system_client,
            entity_name=entity_name,
            delta_link=new_delta_link,
        )

        print(
            f"{entity_name}: {total_records} records uploaded successfully."
        )

        return entity_name, total_records


async def main():

    failures = []

    date_path = get_date_path()
    timestamp = get_timestamp()

    timeout = ClientTimeout(
        total=None,
        sock_connect=30,
        sock_read=120,
    )

    semaphore = asyncio.Semaphore(4)

    async with ClientSession(
        timeout=timeout,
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
                        timestamp=timestamp,
                        semaphore=semaphore,
                    )
                )
                for entity_name, config in ENTITIES.items()
            }

            results = await asyncio.gather(
                *tasks.values(),
                return_exceptions=True,
            )

    for entity_name, result in zip(tasks.keys(), results):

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