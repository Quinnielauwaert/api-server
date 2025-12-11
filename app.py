from datetime import datetime, timedelta
from dateutil import parser as date_parser
from flask import Flask, request, jsonify
from flask_limiter import Limiter
from flask_limiter.util import get_remote_address
from flask_cors import CORS
from queries import fetch_tx_metrics
import os

app = Flask(__name__)

# Enable CORS
CORS(app, resources={r"/*": {"origins": "*"}})

# Simple rate limiting: 100 requests per minute per IP
limiter = Limiter(
    app=app,
    key_func=get_remote_address,
    default_limits=["100 per minute"],
    storage_uri="memory://"
)
)

def parse_iso_dt(s: str):
    return date_parser.isoparse(s)

@app.route("/health", methods=["GET"])
def health():
    return jsonify({"status": "ok"})

@app.route("/metrics/tx", methods=["GET"])
def get_tx():
    granularity = request.args.get("granularity", "day").lower()
    if granularity not in ("hour", "day", "week", "month"):
        return jsonify({"error": "invalid granularity"}), 400

    start_str = request.args.get("start")
    end_str = request.args.get("end")
    days_str = request.args.get("days")

    try:
        if start_str and end_str:
            start = parse_iso_dt(start_str)
            end = parse_iso_dt(end_str)
        elif days_str:
            days = int(days_str)
            end = datetime.utcnow()
            start = end - timedelta(days=days)
        else:
            end = datetime.utcnow()
            default_days = 7 if granularity == "hour" else 30
            start = end - timedelta(days=default_days)
    except Exception as e:
        return jsonify({"error": f"invalid date parameters: {e}"}), 400

    limit_str = request.args.get("limit")
    limit = int(limit_str) if limit_str else None

    try:
        data = fetch_tx_metrics(granularity, start, end, limit)
    except Exception as e:
        return jsonify({"error": str(e)}), 500

    for row in data:
        if isinstance(row.get("ts"), datetime):
            row["ts"] = row["ts"].isoformat()

    return jsonify({
        "granularity": granularity,
        "start": start.isoformat(),
        "end": end.isoformat(),
        "count": len(data),
        "data": data,
    })

if __name__ == "__main__":
    # Disable debug in production!
    is_production = os.getenv("ENVIRONMENT", "development") == "production"
    app.run(host="0.0.0.0", port=8000, debug=not is_production)
