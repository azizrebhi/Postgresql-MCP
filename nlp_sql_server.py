import os
from pathlib import Path
from dotenv import load_dotenv
from mcp.server.fastmcp import FastMCP
from db.connection import get_schema, run_sql
import re
import psycopg2
import json
import csv
from functools import wraps
from io import StringIO
import traceback
import datetime
from tabulate import tabulate


# --- env + paths ---
env_path = Path(__file__).with_name(".env")
if env_path.exists():
    load_dotenv(dotenv_path=env_path)

# Define LOG_DIR for PostgreSQL log files
LOG_DIR = os.getenv("LOG_DIR", "logs")  # Default to 'logs' directory

# Create logs directory if it doesn't exist
os.makedirs("logs", exist_ok=True)

mcp = FastMCP("nlp_sql_agent")


# --- helpers ---
def extract_sql_from_log_line(line: str) -> str:
    """Extract SQL from PostgreSQL logs by finding 'instruction:' or 'statement:'."""
    match = re.search(r'instruction\s*:\s*(.*)', line, re.IGNORECASE)
    if match:
        return match.group(1).strip()
    match = re.search(r'statement\s*:\s*(.*)', line, re.IGNORECASE)
    if match:
        return match.group(1).strip()
    return line.strip()


def safe_tool(func):
    """
    Decorator to make MCP tools safe:
    - Catches exceptions
    - Logs error with timestamp
    - Returns structured JSON
    """
    @wraps(func)
    def wrapper(*args, **kwargs):
        try:
            result = func(*args, **kwargs)
            return {
                "status": "success",
                "timestamp": datetime.datetime.utcnow().isoformat(),
                "data": result
            }
        except Exception as e:
            error_msg = str(e)
            traceback.print_exc()
            with open("logs/errors.log", "a") as f:
                f.write(f"{datetime.datetime.utcnow().isoformat()} - {func.__name__} - {error_msg}\n")
            return {
                "status": "error",
                "timestamp": datetime.datetime.utcnow().isoformat(),
                "message": error_msg
            }
    return wrapper


# --- tools ---
@mcp.tool()
@safe_tool
def get_schema_tool() -> dict:
    """Return the current database schema for analysis."""
    return {"schema": get_schema()}


@mcp.tool()
@safe_tool
def get_error_queries_from_plain_logs(limit=10, offset=0):
    """
    Parse PostgreSQL logs to extract error queries.
    Supports pagination for large result sets.
    
    Args:
        limit: Maximum queries to return (default: 10, max: 100)
        offset: Number of queries to skip (for pagination)
    """
    # Enforce reasonable limits for token efficiency
    limit = min(limit, 100)
    error_queries = []

    # Check if LOG_DIR exists and has files
    if not os.path.exists(LOG_DIR) or not os.listdir(LOG_DIR):
        return {"error_queries": [], "message": f"No log files found in {LOG_DIR}", "total": 0}

    error_message_pattern = re.compile(
        r'^(?P<timestamp>\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2}\.\d+ .+?) \[\d+\] (?:ERREUR|ERROR):\s*(?P<message>.+)$',
        re.IGNORECASE
    )
    instruction_pattern = re.compile(
        r'^\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2}\.\d+ .+?\[\d+\] INSTRUCTION\s*:\s*(?P<sql>.*)$',
        re.IGNORECASE
    )
    log_line_prefix_pattern = re.compile(r'^\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2}\.\d+')

    files = sorted(
        (f for f in os.listdir(LOG_DIR) if os.path.isfile(os.path.join(LOG_DIR, f))),
        reverse=True
    )

    for filename in files:
        filepath = os.path.join(LOG_DIR, filename)
        try:
            with open(filepath, 'r', encoding='latin1') as f:
                lines = [
                    l.encode('latin1').decode('utf-8', errors='ignore').rstrip()
                    for l in f
                ]

            i = 0
            while i < len(lines):
                error_match = error_message_pattern.match(lines[i])
                if error_match:
                    timestamp = error_match.group("timestamp")
                    message = error_match.group("message").strip()
                    sql_query = ""

                    j = i + 1
                    if j < len(lines):
                        instr_match = instruction_pattern.match(lines[j])
                        if instr_match:
                            sql_lines = [instr_match.group("sql").strip()]
                            j += 1
                            while j < len(lines) and not log_line_prefix_pattern.match(lines[j]):
                                sql_lines.append(lines[j].strip())
                                j += 1
                            sql_query = " ".join(sql_lines).strip()

                    error_queries.append({
                        "timestamp": timestamp,
                        "error_message": message,
                        "query": sql_query
                    })

                    if len(error_queries) >= limit + offset:
                        break

                    i = j
                else:
                    i += 1

        except Exception:
            traceback.print_exc()

    # Apply pagination
    total = len(error_queries)
    start = offset
    end = offset + limit
    paginated = error_queries[start:end]
    , offset=0):
    """
    Parse PostgreSQL logs to extract slow queries.
    Supports pagination for large result sets.
    
    Args:
        limit: Maximum queries to return (default: 10, max: 100)
        min_duration_ms: Minimum duration to consider slow (default: 0)
        offset: Number of queries to skip (for pagination)
    """
    # Enforce reasonable limits for token efficiency
    limit = min(limit, 100)
    slow_queries = []

    # Check if LOG_DIR exists and has files
    if not os.path.exists(LOG_DIR) or not os.listdir(LOG_DIR):
        return {"slow_queries": [], "message": f"No log files found in {LOG_DIR}", "total": 0

@mcp.tool()
@safe_tool
def get_slow_queries_from_plain_logs(limit=10, min_duration_ms=0):
    """
    Parse PostgreSQL logs to extract slow queries.
    """
    slow_queries = []

    # Check if LOG_DIR exists and has files
    if not os.path.exists(LOG_DIR) or not os.listdir(LOG_DIR):
        return {"slow_queries": [], "message": f"No log files found in {LOG_DIR}"}

    log_entry_start_pattern = re.compile(
        r'^(?P<timestamp>\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2}\.\d+).*dur(?:ée|ee|ation)\s*:\s*(?P<duration>[\d\.]+)\s*ms\s*[:,]?\s*(?:instruction|statement)\s*:\s*(?P<sql>.*)$',
        re.IGNORECASE
    )
    log_line_prefix_pattern = re.compile(r'^\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2}\.\d+')

    files = sorted(
        (f for f in os.listdir(LOG_DIR) if os.path.isfile(os.path.join(LOG_DIR, f))),
        reverse=True
    )

    for filename in files:
        filepath = os.path.join(LOG_DIR, filename)
        try:
            with open(filepath, 'r', encoding='latin1') as f:
                lines = [
                    l.encode('latin1').decode('utf-8', errors='ignore').rstrip()
                    for l in f
                ] + offset:
                            break
            i = 0
            while i < len(lines):
                match = log_entry_start_pattern.match(lines[i])
                if match:
                    duration = float(match.group("duration"))
                    if duration >= min_duration_ms:
                        sql_lines = [match.group("sql").strip()]
                        i += 1
                        while i < len(lines) and not log_line_prefix_pattern.match(lines[i]):
                            sql_lines.append(lines[i].strip())
                            i += 1

                        slow_queries.append({
                            "timestamp": match.group("timestamp"),
                            "duration_ms": duration,
                            "query": " ".join(sql_lines).strip()
                        })

                        if len(slow_queries) >= limit:
                            return {"slow_queries": slow_queries[:limit]}
    # Apply pagination
    total = len(slow_queries)
    start = offset
    end = offset + limit
    paginated = slow_queries[start:end]
    , limit: int = 100) -> dict:
    """
    Executes a SQL query and returns raw + markdown table.
    
    Args:
        sql: SQL query to execute
        limit: Maximum rows to return (default: 100, prevents token overflow)
    """
    try:
        # Add LIMIT if not present in SELECT queries (for token efficiency)
        sql_upper = sql.strip().upper()
        if sql_upper.startswith('SELECT') and 'LIMIT' not in sql_upper:
            sql = f"{sql.rstrip(';')} LIMIT {limit}"
        "slow_queries": paginated,
        "total": total,
        "limit": limit,
        "offset": offset,
        "has_more": end < total,
        "min_duration_ms": min_duration_ms
    
                        i += 1
                else:
                    i += 1

        except Exception:
            traceback.print_exc()

    return {"slow_queries": slow_queries[:limit]}


@mcp.tool()
@safe_tool
def run_query(sql: str) -> dict:
    """Executes a SQL query and returns raw + markdown table."""
    try:
        results = run_sql(sql)

        if isinstance(results, list) and results:
            if isinstance(results[0], dict):
                headers = results[0].keys()
                rows = [list(row.values()) for row in results]
            else:
                headers = [f"col_{i+1}" for i in range(len(results[0]))]
                rows = results
            table_str = tabulate(rows, headers=headers, tablefmt="github")
        else:
            table_str = "No results."

        return {
            "status": "success",
            "timestamp": datetime.datetime.utcnow().isoformat(),
            "sql": sql,
            "results": results,
            "table_markdown": table_str
        }

    except Exception as e:
        traceback.print_exc()
        return {
            "status": "error",
            "timestamp": datetime.datetime.utcnow().isoformat(),
            "sql": sql,
            "error": str(e)
        }


@mcp.tool()
@safe_tool
def get_execution_plan(query: str) -> dict:
    """Runs EXPLAIN ANALYZE for query execution plan."""
    plan_sql = f"EXPLAIN ANALYZE {query}"
    try:
        results = run_sql(plan_sql)
        return {"execution_plan": results}
    except Exception as e:
        traceback.print_exc()
        return {"error": str(e)}





if __name__ == "__main__":
    mcp.run(transport="stdio")
