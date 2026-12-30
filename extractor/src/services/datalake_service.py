import json

from azure.core.exceptions import ResourceExistsError


async def create_directories(file_system_client, directory_path):
    """Creates directories in ADLS Gen2 if they do not exist.
    
    Args:   
        file_system_client: An ADLS Gen2 file system client.
        directory_path: Path of the directory to create.
    
    Raises:
        ValueError: If the directory_path is empty or invalid.
    """
    current_path = ""

    for directory in directory_path.strip("/").split("/"):
        if not directory:
            continue

        current_path = (
            f"{current_path}/{directory}"
            if current_path
            else directory
        )

        directory_client = (
            file_system_client.get_directory_client(current_path)
        )

        try:
            await directory_client.create_directory()
        except ResourceExistsError:
            pass


async def append_bytes(file_client, content, offset):
    """
    Appends bytes to a file in ADLS Gen2 at the specified offset.

    Args:
        file_client: An ADLS Gen2 file client.
        content: Bytes to append.
        offset: Offset at which to append the bytes.

    Returns:
        New offset after appending the bytes.
    """

    chunk_size = 4 * 1024 * 1024

    for start in range(0, len(content), chunk_size):
        chunk = content[start:start + chunk_size]

        await file_client.append_data(
            data=chunk,
            offset=offset,
            length=len(chunk)
        )

        offset += len(chunk)

    return offset


async def upload_batches(
    file_system_client,
    directory_path,
    file_name,
    batches
):
    """
    Uploads batches of records to a JSON file in ADLS Gen2.

    Args:
        file_system_client: An ADLS Gen2 file system client.
        directory_path: Directory path in ADLS Gen2.
        file_name: Name of the JSON file to create.
        batches: An asynchronous generator yielding batches of records.

    Returns:
        Total number of records uploaded.
    """

    await create_directories(
        file_system_client,
        directory_path
    )

    final_path = f"{directory_path}/{file_name}"
    temporary_path = f"{final_path}.inprogress"

    file_client = file_system_client.get_file_client(
        temporary_path
    )

    await file_client.create_file()

    offset = 0
    first_batch = True
    total_records = 0

    try:
        offset = await append_bytes(
            file_client,
            b"[",
            offset
        )

        async for records in batches:

            serialized_records = [
                json.dumps(
                    record,
                    ensure_ascii=False,
                    default=str,
                    separators=(",", ":")
                )
                for record in records
            ]

            content = ",".join(serialized_records)

            if not first_batch:
                content = "," + content

            offset = await append_bytes(
                file_client,
                content.encode("utf-8"),
                offset
            )

            first_batch = False
            total_records += len(records)

            print(
                f"Uploaded batch: {len(records)} records | "
                f"Total: {total_records}"
            )

        offset = await append_bytes(
            file_client,
            b"]",
            offset
        )

        await file_client.flush_data(offset)

        await file_client.rename_file(
            f"{file_system_client.file_system_name}/{final_path}"
        )

        print(
            f"File uploaded: {final_path} "
            f"({total_records} records)"
        )

        return total_records

    except Exception:
        # inprogress file invalid for bronze layer
        raise