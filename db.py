from clickhouse_connect import get_client
from config import Config

_client = None

def get_clickhouse_client():
    global _client
    if _client is None:
        _client = get_client(
            host=Config.CLICKHOUSE_HOST,
            port=Config.CLICKHOUSE_PORT,
            username=Config.CLICKHOUSE_USER,
            password=Config.CLICKHOUSE_PASSWORD,
            secure=Config.CLICKHOUSE_SECURE,
            verify=Config.CLICKHOUSE_VERIFY,
        )
    return _client
