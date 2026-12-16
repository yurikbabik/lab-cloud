import logging

from flask import jsonify
from mysql.connector import errorcode
from mysql.connector.errors import DataError, IntegrityError, InterfaceError, OperationalError
from werkzeug.exceptions import HTTPException

from config.db_config import DatabaseUnavailable

log = logging.getLogger(__name__)

BAD_VALUE_ERRORS = (errorcode.ER_TRUNCATED_WRONG_VALUE_FOR_FIELD, errorcode.ER_CHECK_CONSTRAINT_VIOLATED)


def error_response(e):
    """Перетворює виняток на JSON-відповідь. Деталі бази йдуть у лог, а не користувачу."""
    if isinstance(e, HTTPException):
        return jsonify({"error": e.description}), e.code
    if isinstance(e, KeyError):
        return jsonify({"error": f"Field '{e.args[0]}' is required"}), 400
    if isinstance(e, IntegrityError):
        if e.errno == errorcode.ER_DUP_ENTRY:
            return jsonify({"error": "Such record already exists"}), 409
        return jsonify({"error": "Invalid data: check required fields and related ids"}), 400
    if isinstance(e, DataError) or getattr(e, "errno", None) in BAD_VALUE_ERRORS:
        return jsonify({"error": "Invalid field value"}), 400

    log.error("Request failed", exc_info=e)
    if isinstance(e, (DatabaseUnavailable, InterfaceError, OperationalError)):
        return jsonify({"error": "Database is unavailable"}), 503
    return jsonify({"error": "Internal server error"}), 500
