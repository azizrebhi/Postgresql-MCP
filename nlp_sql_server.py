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

# --- env + paths ---
env_path = Path(__file__).with_name(".env")
print(f"[DEBUG] Looking for .env at: {env_path}")
if env_path.exists():
    load_dotenv(dotenv_path=env_path)
else:
    print("[DEBUG] .env not found; relying on OS env vars (Docker/VS Code inputs)")

# LOG_DIR comes from env, defaults to /pglogs inside Docker
LOG_DIR = os.getenv("LOG_DIR", "/pglogs")
print(f"[DEBUG] Using LOG_DIR={LOG_DIR}")



mcp = FastMCP("nlp_sql_agent")

#a function that extracts SQL from a log line used in the get_slow_queries_from_plain_logs function
def extract_sql_from_log_line(line: str) -> str:
    # Try to find 'instruction : ' or 'statement: ' and extract the SQL after it
    match = re.search(r'instruction\s*:\s*(.*)', line, re.IGNORECASE)
    if match:
        return match.group(1).strip()
    match = re.search(r'statement\s*:\s*(.*)', line, re.IGNORECASE)
    if match:
        return match.group(1).strip()
    # fallback: return whole line if no match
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
            # Log error to console
            print(f"[ERROR] {datetime.datetime.utcnow().isoformat()} - {func.__name__} failed")
            traceback.print_exc()
            # Optional: Save to error log file
            with open("logs/errors.log", "a") as f:
                f.write(f"{datetime.datetime.utcnow().isoformat()} - {func.__name__} - {error_msg}\n")
            return {
                "status": "error",
                "timestamp": datetime.datetime.utcnow().isoformat(),
                "message": error_msg
            }
    return wrapper
@mcp.tool()
@safe_tool
def get_schema_tool() -> dict:
    """
    Return the current database schema for analysis.
    """
    print("[DEBUG] Returning DB schema")
    return {"schema": get_schema()}
#Returns a list of recent slow queries
@mcp.tool()
@safe_tool
def get_error_queries_from_plain_logs(limit=10):
    """
    Parse PostgreSQL plain text logs to extract error or malformed SQL queries.
    Matches 'ERREUR:' or 'ERROR:' lines, captures error message, and then grabs
    the SQL from the following 'INSTRUCTION :' line (including multi-line SQL)
    until the next timestamped log entry.
    """

    error_queries = []

    # Match error message lines
    error_message_pattern = re.compile(
        r'^(?P<timestamp>\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2}\.\d+ .+?) \[\d+\] (?:ERREUR|ERROR):\s*(?P<message>.+)$',
        re.IGNORECASE
    )

    # Match the INSTRUCTION line after an error
    instruction_pattern = re.compile(
        r'^\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2}\.\d+ .+?\[\d+\] INSTRUCTION\s*:\s*(?P<sql>.*)$',
        re.IGNORECASE
    )

    # Detect start of *any* new PostgreSQL log entry (stop marker)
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

                    # Look ahead for an INSTRUCTION line
                    j = i + 1
                    if j < len(lines):
                        instr_match = instruction_pattern.match(lines[j])
                        if instr_match:
                            sql_lines = [instr_match.group("sql").strip()]
                            j += 1
                            # Collect continuation lines
                            while j < len(lines) and not log_line_prefix_pattern.match(lines[j]):
                                sql_lines.append(lines[j].strip())
                                j += 1
                            sql_query = " ".join(sql_lines).strip()

                    error_queries.append({
                        "timestamp": timestamp,
                        "error_message": message,
                        "query": sql_query
                    })

                    if len(error_queries) >= limit:
                        return {"error_queries": error_queries[:limit]}

                    i = j
                else:
                    i += 1

        except Exception as e:
            print(f"[ERROR] Failed to process file {filename}: {e}")

    return {"error_queries": error_queries[:limit]}
@mcp.tool()
@safe_tool
def get_slow_queries_from_plain_logs(limit=10, min_duration_ms=0):
    """
    Parse PostgreSQL plain text logs to extract slow queries, including multi-line statements.
    Stops reading at the next log entry (timestamp line) to avoid including unrelated log chatter.
    Handles encoding issues where 'durée' may appear corrupted.
    Returns list of queries with timestamps, duration, and SQL.
    """

    slow_queries = []

    # Detect start of slow query entry
    log_entry_start_pattern = re.compile(
        r'^(?P<timestamp>\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2}\.\d+).*dur(?:ée|ee|ation)\s*:\s*(?P<duration>[\d\.]+)\s*ms\s*[:,]?\s*(?:instruction|statement)\s*:\s*(?P<sql>.*)$',
        re.IGNORECASE
    )

    # Detect start of *any* new PostgreSQL log line (used as stop marker)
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
                match = log_entry_start_pattern.match(lines[i])
                if match:
                    duration = float(match.group("duration"))
                    if duration >= min_duration_ms:
                        sql_lines = [match.group("sql").strip()]
                        i += 1
                        # Collect continuation lines until next log entry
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
                    else:
                        i += 1
                else:
                    i += 1

        except Exception as e:
            print(f"[ERROR] Failed to process file {filename}: {e}")

    return {"slow_queries": slow_queries[:limit]}

from tabulate import tabulate

@mcp.tool()
@safe_tool
def run_query(sql: str) -> dict:
    """
    Executes a given SQL query directly and returns both raw results and a
    well-formatted table (Markdown) for display.
    The SQL must be pre-generated and validated on the client side.
    """
    db_url = os.getenv("DB_URL")
    print(f"[DEBUG] run_query DB_URL: {db_url}")

    try:
        results = run_sql(sql)

        # If results are a list of dicts, make a markdown table
        if isinstance(results, list) and results:
            if isinstance(results[0], dict):
                headers = results[0].keys()
                rows = [list(row.values()) for row in results]
            else:
                # Assume list of tuples — no column names
                headers = [f"col_{i+1}" for i in range(len(results[0]))]
                rows = results

            table_str = tabulate(rows, headers=headers, tablefmt="github")
        else:
            table_str = "No results."

        return {
            "status": "success",
            "timestamp": datetime.datetime.utcnow().isoformat(),
            "sql": sql,
            "results": results,      # raw data
            "table_markdown": table_str  # human-readable table
        }

    except Exception as e:
        import traceback
        print("[ERROR] run_query failed:")
        traceback.print_exc()
        return {
            "status": "error",
            "timestamp": datetime.datetime.utcnow().isoformat(),
            "sql": sql,
            "error": str(e)
        }

@mcp.tool()# Returns execution details for a given query.
@safe_tool
def get_execution_plan(query: str) -> dict:
    """
    Runs EXPLAIN ANALYZE on a given SQL query and returns the execution plan.
    WARNING: This executes the query, so ensure it's safe.
    """
    print(f"[DEBUG] Running EXPLAIN ANALYZE for query:\n{query}")
    plan_sql = f"EXPLAIN ANALYZE {query}"
    try:
        results = run_sql(plan_sql)
        return {"execution_plan": results}
    except Exception as e:
        import traceback
        traceback.print_exc()
        return {"error": str(e)}
@mcp.prompt()
def generate_sql_prompt(schema: str, user_request: str, slow_queries: str = "", error_queries: str = "") -> str:
    """Prompt the LLM to create optimized SQL based on schema and user request."""
    slow_section = f"\n\nAvoid repeating these slow queries:\n{slow_queries}" if slow_queries else ""
    error_section = f"\n\nAvoid repeating these queries that caused errors:\n{error_queries}" if error_queries else ""
    
    return f"""
Given this database schema:
{schema}

User request:
{user_request}
{slow_section}
{error_section}

Write a valid and optimized SQL query for the request.

IMPORTANT:
- Avoid patterns from the slow and error queries above.
- If deleting a user, remove dependent records in proper order unless cascading deletes are set.
- Return ONLY the SQL statements without markdown or explanation.
"""
@mcp.prompt()
def analyze_schema_prompt(schema: str, slow_queries: str = "", error_queries: str = "") -> str:
    """Prompt the LLM to analyze database schema performance, design, and security."""
    slow_section = f"\n\nAdditional Context – Recent Slow Queries:\n{slow_queries}" if slow_queries else ""
    error_section = f"\n\nAdditional Context – Recent Error Queries:\n{error_queries}" if error_queries else ""

    return f"""
You are a senior database architect and performance expert.

Schema:
{schema}
{slow_section}
{error_section}

Please include:

1. Performance Issues
2. Normalization & Design
3. Security Considerations
4. Constraints & Referential Integrity
"""
@mcp.prompt()
def detect_intent_prompt(user_query: str) -> str:
    """Prompt the LLM to classify the intent of the user's query."""
    return f"""
You are an intent classifier. Classify the user's query intent as one of:
- generate_sql
- analyze_schema
- show_schema
- get_execution_plan
- show_slow_queries

User query: "{user_query}"

Return ONLY one intent keyword.
"""
if __name__ == "__main__":
    mcp.run(transport="stdio")
