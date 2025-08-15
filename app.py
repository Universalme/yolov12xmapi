# app.py
from flask import Flask, request, jsonify
import os, time
from datetime import datetime

app = Flask(__name__)
API_KEY = os.environ.get("API_KEY", "")  # Railway 环境变量里设置

# ---- 可选：Postgres（有 DATABASE_URL 时启用） ----
USE_DB = False
DB_CONN = None
try:
    import psycopg2
    from psycopg2.extras import Json
    if os.getenv("DATABASE_URL"):
        DB_CONN = psycopg2.connect(os.getenv("DATABASE_URL"))
        DB_CONN.autocommit = True
        with DB_CONN.cursor() as cur:
            cur.execute("""
            CREATE TABLE IF NOT EXISTS detections(
              id BIGSERIAL PRIMARY KEY,
              ts_utc TIMESTAMP NOT NULL,
              device_id TEXT NOT NULL,
              image_w INT,
              image_h INT,
              detections JSONB NOT NULL
            );
            """)
        USE_DB = True
except Exception as e:
    print("DB disabled:", e)

@app.get("/healthz")
def healthz():
    return {"status": "ok", "time": datetime.utcnow().isoformat()}

@app.post("/api/v1/detections")
def detections():
    # 1) 鉴权
    client_key = request.headers.get("X-API-Key", "")
    if not API_KEY or client_key != API_KEY:
        return jsonify({"error": "unauthorized"}), 401

    # 2) 解析 JSON
    try:
        payload = request.get_json(force=True)
    except Exception as e:
        return jsonify({"error": f"bad json: {e}"}), 400

    # 3) 校验字段
    if not isinstance(payload, dict):
        return jsonify({"error": "payload must be JSON object"}), 400
    if "device_id" not in payload or "detections" not in payload:
        return jsonify({"error": "missing fields: device_id/detections"}), 400

    device_id = str(payload.get("device_id"))
    ts = payload.get("ts") or int(time.time())
    image_meta = payload.get("image_meta") or {}
    w = int(image_meta.get("w", 0) or 0)
    h = int(image_meta.get("h", 0) or 0)
    dets = payload.get("detections") or []

    # 4) 打日志
    print(f"[{datetime.utcnow().isoformat()}] {device_id} -> {len(dets)} dets")

    # 5) 可选入库
    if USE_DB and DB_CONN:
        try:
            with DB_CONN.cursor() as cur:
                cur.execute(
                    "INSERT INTO detections(ts_utc, device_id, image_w, image_h, detections) "
                    "VALUES (to_timestamp(%s), %s, %s, %s, %s);",
                    (ts, device_id, w, h, Json(dets))
                )
        except Exception as e:
            print("DB insert error:", e)

    return jsonify({"ok": True})
