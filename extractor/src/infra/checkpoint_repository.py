
import json

from datetime import datetime, timezone

from azure.core.exceptions import ResourceNotFoundError


CHECKPOINT_DIRECTORY = "bronze/_checkpoints"


async def get_delta_link(
    file_system_client,
    entity_name,
):
    """
    Retrieves the last saved deltaLink for an entity.

    Args:
        file_system_client: An instance of the file system client.
        entity_name: The name of the Dataverse entity.

    Returns:
        str | None: Saved deltaLink or None if no checkpoint exists.
    """

    file_path = (
        f"{CHECKPOINT_DIRECTORY}/{entity_name}.json"
    )

    file_client = file_system_client.get_file_client(
        file_path
    )

    try:
        download = await file_client.download_file()
        content = await download.readall()

    except ResourceNotFoundError:
        return None

    checkpoint = json.loads(content)

    delta_link = checkpoint.get("delta_link")

    if not isinstance(delta_link, str) or not delta_link:
        raise ValueError(
            f"Invalid checkpoint for entity: {entity_name}"
        )

    return delta_link


async def save_delta_link(
    file_system_client,
    entity_name,
    delta_link,
):
    """
    Saves the latest deltaLink for an entity.

    Args:
        file_system_client: An instance of the file system client.
        entity_name: The name of the Dataverse entity.
        delta_link: The deltaLink to save.
    """

    if not delta_link:
        raise ValueError(
            f"Cannot save an empty deltaLink for {entity_name}."
        )

    file_path = (
        f"{CHECKPOINT_DIRECTORY}/{entity_name}.json"
    )

    checkpoint = {
        "entity": entity_name,
        "delta_link": delta_link,
        "updated_at": datetime.now(
            timezone.utc
        ).isoformat(),
    }

    content = json.dumps(
        checkpoint,
        ensure_ascii=False,
        indent=4,
    )

    file_client = file_system_client.get_file_client(
        file_path
    )

    await file_client.upload_data(
        content.encode("utf-8"),
        overwrite=True,
    )

    print(
        f"{entity_name}: checkpoint saved successfully."
    )
