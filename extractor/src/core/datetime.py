from datetime import datetime
from zoneinfo import ZoneInfo


RECIFE_TZ = ZoneInfo("America/Recife")


def get_datetime():
    return datetime.now(RECIFE_TZ)


def get_date_path():
    """Gets the current date path in the format YYYY/MM/DD.

    Returns:
        str: The current date path.
    """

    now = get_datetime()
    return now.strftime("%Y/%m/%d")


def get_timestamp():
    """Gets the current timestamp in the format YYYYMMDD_HHMMSS.

    Returns:
        str: The current timestamp.
    """

    now = get_datetime()
    return now.strftime("%Y%m%d_%H%M%S")