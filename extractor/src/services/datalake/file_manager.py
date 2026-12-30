from azure.core.exceptions import ResourceExistsError


async def create_directories(
    file_system_client,
    directory_path
):
    """
    Creates directories in ADLS Gen2 if they do not exist.

    Args:
        file_system_client: ADLS Gen2 file system client.
        directory_path: Path of the directory to create.

    """

    if not directory_path or not directory_path.strip("/"):
        raise ValueError("Invalid directory path.")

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
            file_system_client.get_directory_client(
                current_path
            )
        )

        try:
            await directory_client.create_directory()

        except ResourceExistsError:
            pass


async def append_bytes(
    file_client,
    content,
    offset
):
    """
    Appends bytes to a file in ADLS Gen2.
    
    Args:
        file_client: ADLS Gen2 file client.
        content: Bytes to append to the file.
        offset: Current offset in the file.

    Returns:
        The new offset after appending the bytes.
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


async def upload_json_batches(
    file_system_client,
    directory_path,
    file_name,
    batches
):
    """
    Uploads JSON batches to a file in ADLS Gen2.

    Args:
        file_system_client: ADLS Gen2 file system client.
        directory_path: Path of the directory to upload the file.
        file_name: Name of the file to upload.
        batches: An asynchronous generator yielding batches of records.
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

            if not records:
                continue

            serialized_records = [
                __import__("json").dumps(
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

        offset = await append_bytes(
            file_client,
            b"]",
            offset
        )

        await file_client.flush_data(offset)

        await file_client.rename_file(
            f"{file_system_client.file_system_name}/{final_path}"
        )

        return total_records

    except Exception:
        raise