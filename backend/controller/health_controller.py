import logging

import psycopg2
from flask import jsonify

from config.database import get_connection

logger = logging.getLogger(__name__)


def health_check():
    connection = None
    try:
        connection = get_connection()
        with connection.cursor() as cursor:
            cursor.execute("SELECT 1")
        return jsonify({"status": "ok", "database": "connected"}), 200
    except psycopg2.Error:
        logger.exception("Database health check failed")
        return jsonify({"status": "error", "database": "unavailable"}), 503
    finally:
        if connection is not None:
            connection.close()
