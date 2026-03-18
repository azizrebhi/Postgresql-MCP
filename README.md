# NLP to SQL MCP Server

A Model Context Protocol (MCP) server that provides PostgreSQL database access to AI assistants through natural language queries.

## Features

- **Schema Analysis**: Automatically introspect PostgreSQL databases
- **Query Execution**: Run SQL queries safely with error handling
- **Performance Monitoring**: Track slow queries from PostgreSQL logs
- **Error Tracking**: Parse PostgreSQL logs to identify failed queries
- **Execution Plans**: Analyze query performance with EXPLAIN ANALYZE
- **Pagination Support**: Efficient result handling for large datasets

## Installation

### Prerequisites

- Python 3.12 or higher
- PostgreSQL database
- GitHub Copilot, Claude Desktop, or another MCP-compatible client

### 1. Clone and Install Dependencies

```bash
git clone https://github.com/azizrebhi/Postgresql-MCP
cd nlp-to-sql
pip install -r requirements.txt
```

Or using uv (recommended):
```bash
uv sync
```

### 2. Environment Configuration

Create a `.env` file in the project root:

```env
# PostgreSQL Database Connection
DB_URL=postgresql://username:password@host:port/database_name

# Optional: PostgreSQL Log Directory (for analyzing slow/error queries)
LOG_DIR=logs

# Example:
# DB_URL=postgresql://postgres:mypassword@localhost:5432/ecommerce_db
```

**Important Environment Variables:**

- `DB_URL`: Your PostgreSQL connection string (required)
- `LOG_DIR`: Directory containing PostgreSQL log files (optional, defaults to `logs/`)

### 3. PostgreSQL Log Configuration (Optional but Recommended)

To enable log analysis features, configure your PostgreSQL instance to log slow queries and errors:

Add to your `postgresql.conf`:

```conf
# Log all statements for debugging (optional)
log_statement = 'all'

# Log errors
log_min_messages = error
```

After changing the configuration:

```bash
sudo systemctl reload postgresql
# or
sudo service postgresql reload
```

### 4. Directory Structure

Ensure your project has this structure:

```
nlp-to-sql/
├── .env                    # Environment variables
├── nlp_sql_server.py      # Main MCP server
├── db/
│   └── connection.py      # Database connection utilities
├── logs/                  # PostgreSQL logs (optional)
├── pyproject.toml         # Project dependencies
└── README.md              # This file
```

## IDE Configuration

### VS Code Configuration

To use this MCP server with VS Code, you need to configure it in an `mcp.json` file.

**Location of mcp.json for VS Code:**

- **Windows**: `%APPDATA%\Code\User\mcp.json`
- **macOS**: `~/Library/Application Support/Code/User/mcp.json`
- **Linux**: `~/.config/Code/User/mcp.json`

Add this to your VS Code `mcp.json`:

```json
{
  "mcp": {
    "servers": {
      "nlp-sql-server": {
        "command": "C:/path/to/your/project/.venv/Scripts/python.exe",
        "args": [
          "C:/path/to/your/project/nlp_sql_server.py"
        ]
      }
    }
  }
}
```

**Example for your specific setup:**

```json
{
  "mcp": {
    "servers": {
      "nlp-sql-server": {
        "command": "C:/Users/yourusername/nlp-to-sql/.venv/Scripts/python.exe",
        "args": [
          "C:/Users/yourusername/nlp-to-sql/nlp_sql_server.py"
        ]
      }
    }
  }
}
```

**Workspace Configuration (VS Code):**

You can also configure it per workspace by creating a `.vscode/mcp.json` file in your project root:

```json
{
  "mcp": {
    "servers": {
      "nlp-sql-server": {
        "command": "uv",
        "args": ["run", "nlp_sql_server.py"]
      }
    }
  }
}
```

**Prerequisites for VS Code:**

1. Install the MCP extension for VS Code (if available)
2. Or use GitHub Copilot with MCP support
3. Ensure your Python environment is properly configured

### IntelliJ IDEA Configuration

To use this MCP server with IntelliJ IDEA, you need to configure it through the IDE's external tools or plugin system.

**Method 1: External Tools Configuration**

1. Go to `File` → `Settings` → `Tools` → `External Tools`
2. Click the `+` button to add a new tool
3. Configure as follows:
   - **Name**: `NLP SQL Server`
   - **Program**: `python` (or full path to Python)
   - **Arguments**: `C:/path/to/your/nlp-to-sql/nlp_sql_server.py`
   - **Working directory**: `C:/path/to/your/nlp-to-sql`

**Method 2: Using UV with External Tools**

1. Go to `File` → `Settings` → `Tools` → `External Tools`
2. Click the `+` button to add a new tool
3. Configure as follows:
   - **Name**: `NLP SQL Server (UV)`
   - **Program**: `uv`
   - **Arguments**: `run nlp_sql_server.py`
   - **Working directory**: `C:/path/to/your/nlp-to-sql`

**Method 3: Run Configuration**

1. Go to `Run` → `Edit Configurations`
2. Click the `+` button and select `Python`
3. Configure as follows:
   - **Name**: `NLP SQL MCP Server`
   - **Script path**: `C:/path/to/your/nlp-to-sql/nlp_sql_server.py`
   - **Working directory**: `C:/path/to/your/nlp-to-sql`

**Method 4: Plugin Configuration (if MCP plugin available)**

Create an `mcp.json` file in your project root or IntelliJ configuration directory:

```json
{
  "mcp": {
    "servers": {
      "nlp-sql-server": {
        "command": "C:/path/to/your/project/.venv/Scripts/python.exe",
        "args": [
          "C:/path/to/your/project/nlp_sql_server.py"
        ]
      }
    }
  }
}
```

**Prerequisites for IntelliJ IDEA:**

1. Python plugin installed
2. MCP plugin (if available)
3. Properly configured Python interpreter
4. Environment variables set up correctly

### Claude Desktop Configuration

Add to `claude_desktop_config.json`:

```json
{
  "mcpServers": {
    "database": {
      "command": "uv",
      "args": ["run", "python", "/path/to/nlp-to-sql/nlp_sql_server.py"],
      "env": {
        "DB_URL": "postgresql://user:password@localhost:5432/dbname"
      }
    }
  }
}
```

## Usage

### Run the Server

```bash
# With uv
uv run python nlp_sql_server.py

# Or with python directly
python nlp_sql_server.py
```

## Usage Examples

Once configured in VS Code, IntelliJ IDEA, or Claude Desktop, you can use natural language to interact with your database through the MCP server:

### Basic Queries

```
"Show me all users"
"How many orders were placed last month?"
"Find the top 10 customers by total spending"
```

### Schema Analysis

```
"Analyze the database schema"
"What tables do we have?"
"Show me the structure of the users table"
```

### Performance Analysis

```
"Show me slow queries from the logs"
"What are the recent database errors?"
"Analyze the execution plan for SELECT * FROM orders WHERE status = 'pending'"
```

### Data Operations

```
"Update user John Doe's email to john.new@email.com"
"Delete all orders older than 2 years"
"Create a report of monthly sales"
```

## Available MCP Tools

The server provides these tools to the MCP client:

| Tool | Description |
|------|-------------|
| `get_schema_tool` | Returns the complete database schema including tables, columns, relationships, and constraints |
| `run_query` | Executes SQL queries safely with results. Automatically adds LIMIT to SELECT queries to prevent token overflow |
| `get_execution_plan` | Runs EXPLAIN ANALYZE for query optimization and performance metrics |
| `get_slow_queries_from_plain_logs` | Extracts slow queries from PostgreSQL logs. Supports pagination (limit, offset) and duration filtering |
| `get_error_queries_from_plain_logs` | Extracts error queries from PostgreSQL logs. Supports pagination (limit, offset) |

## Testing

Create a test database:

```sql
CREATE DATABASE testdb;

CREATE TABLE users (
    id SERIAL PRIMARY KEY,
    username VARCHAR(50) NOT NULL,
    email VARCHAR(100) NOT NULL
);

INSERT INTO users (username, email) VALUES 
    ('alice', 'alice@example.com'),
    ('bob', 'bob@example.com');
```

Then test the MCP server with MCP Inspector:
Troubleshooting

### Common Issues

**1. Connection Error**

```
Error: could not connect to server
```

**Solution:** Check your `DB_URL` in the `.env` file and ensure PostgreSQL is running.

**2. Module Not Found**

```
ModuleNotFoundError: No module named 'psycopg2'
```Development

### Project Structure

```
nlp-to-sql/
├── nlp_sql_server.py      # Main MCP server with FastMCP
├── db/
│   └── connection.py      # PostgreSQL connection and schema utilities
├── logs/                  # Log files directory
├── .env                   # Environment configuration
├── pyproject.toml         # Dependencies and project config
└── requirements.txt       # Pip requirements
```

### Key Dependencies

- **mcp**: Model Context Protocol framework
- **psycopg2-binary**: PostgreSQL adapter for Python
- **python-dotenv**: Environment variable management
- **tabulate**: Pretty table formatting

### Adding New Features

- **New Tools**: Add functions decorated with `@mcp.tool()` and `@safe_tool`
- **Database Operations**: Extend `db/connection.py` with new utilities
- **Log Parsing**: Add new regex patterns for different log formats

## Features Implemented

- ✅ MCP protocol over stdio transport
- ✅ Database schema introspection
- ✅ Query execution with safety checks
- ✅ PostgreSQL log parsing (slow/failed queries)
- ✅ Pagination support for large result sets (limit/offset)
- ✅ Automatic LIMIT clause injection for SELECT queries
- ✅ Execution plan analysis with EXPLAIN ANALYZE
- ✅ Error handling and logging
- ✅ Token efficiency optimizations

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests if applicable
5. Submit a pull request

## License

MIT License

## Author

Built during internship at Sofrecom Tunisie (Jul-Aug 2025).

---

Happy querying! 🎉
├── db/
│   └── connection.py      # Database connection helpers
├── pyproject.toml         # Project configuration
├── requirements.txt       # Python dependencies
└── README.md             # This file
```

## Features Implemented

- ✅ MCP protocol over stdio transport
- ✅ Database schema introspection
- ✅ Query execution with safety checks
- ✅ PostgreSQL log parsing (slow/failed queries)
- ✅ Pagination support for large result sets
- ✅ Automatic LIMIT clause injection
- ✅ Execution plan analysis
- ✅ Error handling and logging

## License

MIT License

## Author

Built during internship at Sofrecom Tunisie (Jul-Aug 2025).
