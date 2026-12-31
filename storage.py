"""Нигоҳдории обунашудагон дар Postgres.

Агар DATABASE_URL набошад, ҳеҷ чиз сабт намешавад ва рӯйхат баъди restart гум мешавад.
"""
import json
import logging
import os

logger = logging.getLogger(__name__)

DATABASE_URL = os.environ.get("DATABASE_URL", "")


def _connect():
    import psycopg
    return psycopg.connect(DATABASE_URL, connect_timeout=10)


def load_subscribers():
    """Ҳама обунашудагонро мехонад. Хаторо пинҳон намекунад, то рӯйхати сабтшуда бо холӣ иваз нашавад."""
    if not DATABASE_URL:
        logger.warning("DATABASE_URL нест: обунаҳо баъди restart гум мешаванд")
        return {}
    with _connect() as conn:
        conn.execute(
            "CREATE TABLE IF NOT EXISTS subscribers ("
            "user_id BIGINT PRIMARY KEY, name TEXT NOT NULL, pairs TEXT NOT NULL)"
        )
        rows = conn.execute("SELECT user_id, name, pairs FROM subscribers").fetchall()
    return {uid: {"pairs": json.loads(pairs), "name": name} for uid, name, pairs in rows}


def save_subscriber(user_id, info):
    """Як обунашударо сабт мекунад. Хато ботро намеистонад."""
    if not DATABASE_URL:
        return
    try:
        with _connect() as conn:
            conn.execute(
                "INSERT INTO subscribers (user_id, name, pairs) VALUES (%s, %s, %s) "
                "ON CONFLICT (user_id) DO UPDATE SET name = EXCLUDED.name, pairs = EXCLUDED.pairs",
                (user_id, info["name"], json.dumps(info["pairs"])),
            )
    except Exception:
        logger.exception("Обуна сабт нашуд")
