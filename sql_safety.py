
import re

from sqlglot import parse, exp
from sqlglot.errors import ParseError


def validate_sql(query):

    query = query.strip()

    # Remove SQL markdown fences
    query = re.sub(
        r"^```(?:sql)?\s*",
        "",
        query,
        flags=re.IGNORECASE
    )
    query = re.sub(r"\s*```$", "", query)

    try:
        statements = parse(query, read="mysql")

        # Only one SQL statement
        if len(statements) != 1 or statements[0] is None:
            raise ValueError("Only one SQL statement is allowed.")

        sql_ast = statements[0]

        # Only SELECT is permitted
        if not isinstance(sql_ast, exp.Select):
            raise ValueError("Only SELECT queries are allowed.")

        # Every referenced table must be employees
        tables = list(sql_ast.find_all(exp.Table))

        if not tables:
            raise ValueError("Query must reference an approved table.")

        for table in tables:
            if (
                table.name.lower() != "employees"
                or table.db
                or table.catalog
            ):
                raise ValueError("Access to this table is not allowed.")

        # Block dangerous MySQL operations
        normalized_sql = sql_ast.sql(
            dialect="mysql"
        ).upper()

        blocked_patterns = [
            r"\bINTO\s+(OUTFILE|DUMPFILE)\b",
            r"\bFOR\s+(UPDATE|SHARE)\b",
            r"\bLOCK\s+IN\s+SHARE\s+MODE\b",
            r"\bLOAD_FILE\s*\("
        ]

        for pattern in blocked_patterns:
            if re.search(pattern, normalized_sql):
                raise ValueError("Unsafe SQL detected.")

        # Enforce a maximum of 100 rows
        limit_clause = sql_ast.args.get("limit")

        if limit_clause is None:
            sql_ast = sql_ast.limit(100)
        else:
            limit_value = limit_clause.expression

            if (
                not isinstance(limit_value, exp.Literal)
                or limit_value.is_string
            ):
                raise ValueError("Only numeric LIMIT values are allowed.")

            requested_limit = int(limit_value.this)

            if requested_limit < 1:
                raise ValueError("LIMIT must be positive.")

            if requested_limit > 100:
                sql_ast = sql_ast.limit(100)

        return sql_ast.sql(dialect="mysql")

    except ParseError as e:
        raise ValueError(f"Invalid SQL syntax: {e}")
