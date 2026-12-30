
import os

from azure.storage.filedatalake import DataLakeServiceClient
from dotenv import load_dotenv

load_dotenv()

STORAGE_ACCOUNT_NAME = os.getenv("STORAGE_ACCOUNT_NAME")
CONTAINER_NAME = os.getenv("CONTAINER_NAME")
SAS_TOKEN = os.getenv("DATALAKE_SAS_TOKEN")


def get_file_system_client():
    """Establishes a connection to the ADLS Gen2 container."""

    if not all([
        STORAGE_ACCOUNT_NAME,
        CONTAINER_NAME,
        SAS_TOKEN
    ]):
        raise ValueError(
            "Missing required environment variables for ADLS Gen2 connection."
        )

    account_url = (
        f"https://{STORAGE_ACCOUNT_NAME}.dfs.core.windows.net"
    )

    service_client = DataLakeServiceClient(
        account_url=account_url,
        credential=SAS_TOKEN.lstrip("?")
    )

    return service_client.get_file_system_client(
        file_system=CONTAINER_NAME
    )
