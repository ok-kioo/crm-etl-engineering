import json

from azure.core.exceptions import ResourceExistsError
from infra.clients.datalake_client import get_file_system_client


def create_directories(file_system_client, directory_path):
    """Creates directories in ADLS Gen2 if they do not exist."""
    current_path = ""

    for directory in directory_path.strip("/").split("/"):
        if not directory:
            continue

        current_path = (
            f"{current_path}/{directory}"
            if current_path
            else directory
        )

        directory_client = file_system_client.get_directory_client(
            current_path
        )

        try:
            directory_client.create_directory()
        except ResourceExistsError:
            pass


def upload_json(directory_path, file_name, json_content):
    """Uploads a JSON file to ADLS Gen2."""

    file_system_client = get_file_system_client()

    directory_path = directory_path.strip("/")
    file_path = f"{directory_path}/{file_name}"

    print(f"Filesystem: {file_system_client.file_system_name}")
    print(f"Diretório: {directory_path}")
    print(f"Arquivo: {file_path}")

    json_bytes = json.dumps(
        json_content,
        ensure_ascii=False,
        indent=2,
        default=str
    ).encode("utf-8")

    directory_client = file_system_client.get_directory_client(
        directory_path
    )

    file_client = directory_client.create_file(file_name)

    file_client.append_data(
        data=json_bytes,
        offset=0,
        length=len(json_bytes)
    )

    file_client.flush_data(len(json_bytes))