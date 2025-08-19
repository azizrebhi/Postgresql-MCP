import psycopg2
from dotenv import load_dotenv
from psycopg2.extras import RealDictCursor
import os 
import json 
load_dotenv()

DB_URL = os.getenv("DB_URL")

def get_connection(cursor_factory=None):
    if cursor_factory:
        return psycopg2.connect(DB_URL, cursor_factory=cursor_factory)
    else:
        return psycopg2.connect(DB_URL)

def get_schema():
    conn = get_connection()
    cur = conn.cursor()

    # Get columns with data type, nullable, and unique
    cur.execute("""
        SELECT
            c.table_name,
            c.column_name,
            c.data_type,
            c.is_nullable,
            EXISTS (
                SELECT 1 
                FROM information_schema.table_constraints tc 
                JOIN information_schema.constraint_column_usage AS ccu 
                    ON ccu.constraint_name = tc.constraint_name 
                WHERE tc.table_name = c.table_name 
                  AND tc.constraint_type = 'UNIQUE' 
                  AND ccu.column_name = c.column_name
            ) AS is_unique
        FROM information_schema.columns c
        WHERE c.table_schema = 'public'
        ORDER BY c.table_name, c.ordinal_position;
    """)
    columns = cur.fetchall()

    # Get primary keys
    cur.execute("""
        SELECT
            kcu.table_name,
            kcu.column_name
        FROM information_schema.table_constraints tc
        JOIN information_schema.key_column_usage kcu
          ON tc.constraint_name = kcu.constraint_name
        WHERE tc.constraint_type = 'PRIMARY KEY' 
          AND kcu.table_schema = 'public';
    """)
    pks = cur.fetchall()
    pk_map = {}
    for table, column in pks:
        pk_map.setdefault(table, set()).add(column)

    # Get foreign keys
    cur.execute("""
        SELECT
            tc.table_name,
            kcu.column_name,
            ccu.table_name AS foreign_table_name,
            ccu.column_name AS foreign_column_name
        FROM information_schema.table_constraints AS tc 
        JOIN information_schema.key_column_usage AS kcu
          ON tc.constraint_name = kcu.constraint_name
        JOIN information_schema.constraint_column_usage AS ccu
          ON ccu.constraint_name = tc.constraint_name
        WHERE constraint_type = 'FOREIGN KEY' AND tc.table_schema = 'public';
    """)
    fks = cur.fetchall()

    # Organize schema data
    schema = {}

    for table, column, dtype, nullable, is_unique in columns:
        if table not in schema:
            schema[table] = {
                "columns": {},
                "primary_keys": [],
                "foreign_keys": []
            }
        schema[table]["columns"][column] = {
            "type": dtype,
            "nullable": nullable == "YES",
            "unique": is_unique,
            "primary_key": column in pk_map.get(table, set())
        }

    for table, column, f_table, f_column in fks:
        if table not in schema:
            schema[table] = {
                "columns": {},
                "primary_keys": [],
                "foreign_keys": []
            }
        schema[table]["foreign_keys"].append({
            "column": column,
            "references_table": f_table,
            "references_column": f_column
        })

    conn.close()

    return json.dumps(schema, indent=2)

def run_sql(sql: str):
    conn = get_connection(cursor_factory=RealDictCursor)  # pass dict cursor
    cur = conn.cursor()
    try:
        cur.execute(sql)
        try:
            results = cur.fetchall()  # list of dicts
            print("[DEBUG] Query results:", results)
        except psycopg2.ProgrammingError:
            results = "Query executed successfully."
        conn.commit()
        return results
    finally:
        cur.close()
        conn.close()
