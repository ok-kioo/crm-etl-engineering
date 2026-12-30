from datetime import datetime
from zoneinfo import ZoneInfo


RECIFE_TZ = ZoneInfo("America/Recife")


def get_datetime():
    return datetime.now(RECIFE_TZ)


def get_date_path():
    now = get_datetime()
    return now.strftime("%Y/%m/%d")


def get_timestamp():
    now = get_datetime()
    return now.strftime("%Y%m%d_%H%M%S")