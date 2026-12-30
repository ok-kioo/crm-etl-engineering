import os

from azure.storage.filedatalake.aio import DataLakeServiceClient
from dotenv import load_dotenv

load_dotenv()

STORAGE_ACCOUNT_NAME = os.getenv("STORAGE_ACCOUNT_NAME")
CONTAINER_NAME = os.getenv("CONTAINER_NAME")
SAS_TOKEN = os.getenv("DATALAKE_SAS_TOKEN")


def get_datalake_client():
    """Creates an asynchronous ADLS Gen2 service client.
    
    Returns:
        DataLakeServiceClient: An asynchronous client for ADLS Gen2.
    """

    if not all([
        STORAGE_ACCOUNT_NAME,
        CONTAINER_NAME,
        SAS_TOKEN
    ]):
        raise ValueError(
            "Missing required environment variables "
            "for ADLS Gen2 connection."
        )

    account_url = (
        f"https://{STORAGE_ACCOUNT_NAME}.dfs.core.windows.net"
    )

    return DataLakeServiceClient(
        account_url=account_url,
        credential=SAS_TOKEN.lstrip("?")
    )