
import logging
from logging.handlers import RotatingFileHandler
from pathlib import Path
from time import strftime

import sqlglot
from sqlglot import exp


# Create the logs directory
BASE_DIR = Path(__file__).resolve().parent
LOG_DIR = BASE_DIR / "logs"
LOG_DIR.mkdir(exist_ok=True)

LOG_FILE = LOG_DIR / "sql_agent.log"


# Configure rotating log file
logger = logging.getLogger("sql_agent")
logger.setLevel(logging.INFO)

if not logger.handlers:
    file_handler = RotatingFileHandler(
        LOG_FILE,
        maxBytes=5 * 1024 * 1024,
        backupCount=3,
        encoding="utf-8"
    )

    formatter = logging.Formatter(
        "%(asctime)s | %(levelname)s | %(message)s"
    )

    file_handler.setFormatter(formatter)
    logger.addHandler(file_handler)


def sanitize_sql(query: str) -> str:
    """
    Replace SQL literal values before writing SQL to the log.
    This helps prevent sensitive values from appearing in logs.
    """
    try:
        parsed_query = sqlglot.parse_one(query, read="mysql")

        def redact_literals(node):
            if isinstance(node, exp.Literal):
                return exp.Placeholder()
            return node

        sanitized_query = parsed_query.transform(redact_literals)

        return sanitized_query.sql(dialect="mysql")

    except Exception:
        return "[SQL omitted because it could not be safely sanitized]"


def log_sql_event(
    query: str,
    status: str,
    duration_ms: float,
    error_type: str = None
):
    """
    Record SQL execution information.
    """

    safe_query = sanitize_sql(query)

    logger.info(
        "STATUS=%s | DURATION_MS=%.2f | ERROR_TYPE=%s | SQL=%s",
        status,
        duration_ms,
        error_type or "None",
        safe_query
    )
