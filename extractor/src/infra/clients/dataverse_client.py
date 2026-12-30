
import os
import msal

from dotenv import load_dotenv

load_dotenv()

TENANT_ID = os.getenv("ENTRA_ID_TENANT_ID")
CLIENT_ID = os.getenv("ENTRA_ID_CLIENT_ID")
CLIENT_SECRET = os.getenv("ENTRA_ID_CLIENT_SECRET")
DATAVERSE_URL = os.getenv("DATAVERSE_URL", "").rstrip("/")


def get_access_token_headers():
    """Obtains authentication headers for Dataverse API.
    
    Returns:
        dict: Headers containing the access token for Dataverse API."""

    required = {
        "ENTRA_ID_TENANT_ID": TENANT_ID,
        "ENTRA_ID_CLIENT_ID": CLIENT_ID,
        "ENTRA_ID_CLIENT_SECRET": CLIENT_SECRET,
        "DATAVERSE_URL": DATAVERSE_URL
    }

    missing = [key for key, value in required.items() if not value]

    if missing:
        raise ValueError(
            f"Missing environment variables: {', '.join(missing)}"
        )

    authority = (
        f"https://login.microsoftonline.com/{TENANT_ID}"
    )

    app = msal.ConfidentialClientApplication(
        client_id=CLIENT_ID,
        authority=authority,
        client_credential=CLIENT_SECRET
    )

    result = app.acquire_token_for_client(
        scopes=[f"{DATAVERSE_URL}/.default"]
    )

    if "access_token" not in result:
        raise Exception(
            f"Authentication error: "
            f"{result.get('error_description', result)}"
        )

    return {
        "Authorization": f"Bearer {result['access_token']}",
        "Accept": "application/json",
        "OData-Version": "4.0",
        "OData-MaxVersion": "4.0"
    }
