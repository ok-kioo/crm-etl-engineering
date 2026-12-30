from uuid import uuid4

from src.services.datalake.file_manager import (
    upload_json_batches
)


async def upload_incremental_changes(
    file_system_client,
    entity_name,
    date_path,
    timestamp,
    batches
):
    """
    Uploads incremental changes from a Dataverse entity.
    """

    directory_path = (
        f"bronze/{entity_name}/changes/{date_path}"
    )

    file_name = (
        f"batch_{timestamp}_{uuid4().hex[:8]}.json"
    )

    total_records = await upload_json_batches(
        file_system_client=file_system_client,
        directory_path=directory_path,
        file_name=file_name,
        batches=batches
    )

    print(
        f"Incremental load completed: "
        f"{entity_name} | {total_records} changes"
    )

    return total_records