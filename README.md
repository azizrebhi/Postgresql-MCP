# NLP to SQL MCP Server

A powerful Model Context Protocol (MCP) server that provides intelligent natural language to SQL translation capabilities with PostgreSQL database analysis, performance monitoring, and error tracking.

## 🚀 What is this?

This MCP server enables AI assistants (like Claude) to interact with PostgreSQL databases through natural language queries. It provides:

- **Schema Analysis**: Automatically analyze your database structure
- **SQL Query Generation**: Convert natural language to optimized SQL
- **Performance Monitoring**: Track slow queries and analyze execution plans
- **Error Tracking**: Parse PostgreSQL logs to identify problematic queries
- **Database Operations**: Execute queries safely with error handling

## ✨ Features

- 🗄️ **Dynamic Schema Discovery**: Automatically introspect PostgreSQL databases
- 🔍 **Query Optimization**: Generate efficient SQL with performance considerations
- 📊 **Execution Plan Analysis**: Get detailed query execution plans with EXPLAIN ANALYZE
- 📋 **Log Analysis**: Parse PostgreSQL logs to extract slow and error queries
- 🛡️ **Safe Execution**: Built-in error handling and logging
- 📈 **Performance Insights**: Track query performance and identify bottlenecks

## 🛠️ Installation & Setup

### Prerequisites

- Python 3.12 or higher
- PostgreSQL database

- github copilot , Claude Desktop or another MCP-compatible client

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

## 🔧 IDE Configuration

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
```
**Prerequisites for IntelliJ IDEA:**
1. Python plugin installed
2. MCP plugin (if available)
3. Properly configured Python interpreter
4. Environment variables set up correctly

### Environment Variables Setup

Create a `.env` file in your project root directory:

```bash
# .env file
DB_URL=postgresql://username:password@host:port/database_name
LOG_DIR=logs

# Example:
DB_URL=postgresql://postgres:mypassword@localhost:5432/ecommerce_db
LOG_DIR=logs
```

The MCP server will automatically load these environment variables when it starts.

## 🎯 Usage Examples

Once configured in VS Code or IntelliJ IDEA, you can use natural language to interact with your database through the MCP server:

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

## 🛡️ Available MCP Tools

The server provides these tools to the MCP client:

| Tool | Description |
|------|-------------|
| `get_schema_tool` | Returns the complete database schema |
| `run_query` | Executes SQL queries safely with results |
| `get_execution_plan` | Runs EXPLAIN ANALYZE for query optimization |
| `get_slow_queries_from_plain_logs` | Extracts slow queries from PostgreSQL logs |
| `get_error_queries_from_plain_logs` | Extracts error queries from PostgreSQL logs |
| `generate_sql_prompt` | Generates optimized SQL from natural language |
| `analyze_schema_prompt` | Provides schema analysis and recommendations |



## 🔧 Troubleshooting

### Common Issues

**1. Connection Error**
```
Error: could not connect to server
```
**Solution**: Check your `DB_URL` in the `.env` file and ensure PostgreSQL is running.

**2. Module Not Found**
```
ModuleNotFoundError: No module named 'psycopg2'
```
**Solution**: Install dependencies with `pip install -r requirements.txt` or `uv sync`.

**3. Log Files Not Found**
```
No log files found in logs/
```
**Solution**: Either configure PostgreSQL logging or create empty log files for testing.

**4. MCP Server Not Starting**
```
Failed to start MCP server
```
**Solution**: Check the file paths in your `mcp.json` configuration and ensure Python can find the script.

## 🚀 Development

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

- `mcp`: Model Context Protocol framework
- `psycopg2-binary`: PostgreSQL adapter for Python
- `python-dotenv`: Environment variable management
- `tabulate`: Pretty table formatting

### Adding New Features

1. **New Tools**: Add functions decorated with `@mcp.tool()` and `@safe_tool`
2. **Database Operations**: Extend `db/connection.py` with new utilities
3. **Log Parsing**: Add new regex patterns for different log formats

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests if applicable
5. Submit a pull request

**Happy querying! 🎉**
