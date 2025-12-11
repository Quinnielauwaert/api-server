from datetime import datetime
from typing import Literal, List, Dict, Any
from db import get_clickhouse_client

Granularity = Literal["hour", "day", "week", "month"]

def fetch_tx_metrics(
    granularity: Granularity,
    start: datetime,
    end: datetime,
    limit: int | None = None,
):
    client = get_clickhouse_client()

    if granularity == "hour":
        sql = '''
            SELECT
                period_start AS ts,
                volume_sats,
                volume_btc,
                tx_count,
                output_count
            FROM metrics.tx_metrics_1h
            WHERE period_start >= %(start)s
              AND period_start < %(end)s
            ORDER BY period_start
        '''
    elif granularity == "day":
        sql = '''
            SELECT
                day AS ts,
                volume_sats,
                volume_btc,
                tx_count,
                output_count
            FROM metrics.v_tx_metrics_1d
            WHERE day >= toDate(%(start)s)
              AND day <  toDate(%(end)s)
            ORDER BY day
        '''
    elif granularity == "week":
        sql = '''
            SELECT
                week_start AS ts,
                volume_sats,
                volume_btc,
                tx_count,
                output_count
            FROM metrics.v_tx_metrics_1w
            WHERE week_start >= toDateTime(%(start)s)
              AND week_start <  toDateTime(%(end)s)
            ORDER BY week_start
        '''
    elif granularity == "month":
        sql = '''
            SELECT
                month_start AS ts,
                volume_sats,
                volume_btc,
                tx_count,
                output_count
            FROM metrics.v_tx_metrics_1m
            WHERE month_start >= toDateTime(%(start)s)
              AND month_start <  toDateTime(%(end)s)
            ORDER BY month_start
        '''
    else:
        raise ValueError("Unsupported granularity")

    params = {"start": start, "end": end}

    if limit is not None:
        sql += " LIMIT %(limit)s"
        params["limit"] = limit

    result = client.query(sql, parameters=params)
    cols = result.column_names
    return [dict(zip(cols, row)) for row in result.result_rows]
