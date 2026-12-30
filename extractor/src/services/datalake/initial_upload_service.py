from src.services.datalake.file_manager import (
    upload_json_batches
)


async def upload_initial_load(
    file_system_client,
    entity_name,
    timestamp,
    batches
):
    """
    Uploads the initial snapshot of a Dataverse entity.
    """

    directory_path = (
        f"bronze/{entity_name}/snapshot"
    )

    file_name = (
        f"initial_load_{timestamp}.json"
    )

    total_records = await upload_json_batches(
        file_system_client=file_system_client,
        directory_path=directory_path,
        file_name=file_name,
        batches=batches
    )

    print(
        f"Initial load completed: "
        f"{entity_name} | {total_records} records"
    )

    return total_records