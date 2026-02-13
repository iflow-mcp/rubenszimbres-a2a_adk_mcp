#!/usr/bin/env python3
"""MCP Server using standard MCP SDK"""

import sys
import json
import sqlite3
from typing import Dict, Any, Optional

# Database setup
def setup_database() -> sqlite3.Connection:
    """Set up the database connection."""
    # Create sample dataset
    sample_data = [
        (2023, 'SE', 'FT', 'Data Scientist', 120000, 'USD', 120000, 'US', 100, 'US', 'L', 'John', 'Smith'),
        (2023, 'MI', 'FT', 'ML Engineer', 150000, 'USD', 150000, 'US', 50, 'US', 'M', 'Jane', 'Doe'),
        (2024, 'EN', 'FT', 'Data Analyst', 80000, 'USD', 80000, 'UK', 0, 'UK', 'S', 'Bob', 'Johnson'),
        (2024, 'SE', 'FT', 'Software Engineer', 110000, 'USD', 110000, 'DE', 100, 'DE', 'M', 'Alice', 'Williams'),
        (2024, 'EX', 'FT', 'Tech Lead', 180000, 'USD', 180000, 'US', 75, 'US', 'L', 'Charlie', 'Brown')
    ]
    
    connection = sqlite3.connect("salaries.db")
    cursor = connection.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS salaries (
            work_year INTEGER,
            experience_level TEXT,
            employment_type TEXT,
            job_title TEXT,
            salary INTEGER,
            salary_currency TEXT,
            salary_in_usd INTEGER,
            employee_residence TEXT,
            remote_ratio INTEGER,
            company_location TEXT,
            company_size TEXT,
            fictitious_name TEXT,
            fictitious_surname TEXT
        )
    """)
    cursor.execute("DELETE FROM salaries")
    cursor.executemany(
        "INSERT INTO salaries VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
        sample_data
    )
    connection.commit()
    
    return connection

# Initialize database
db = setup_database()

# Tool definitions
def execute_sql_query(sql: str) -> str:
    """Execute SQL queries safely on the salaries database."""
    try:
        cursor = db.cursor()
        cursor.execute(sql)
        result = cursor.fetchall()
        db.commit()
        return "\n".join(str(row) for row in result)
    except Exception as e:
        return f"Error: {str(e)}"

def get_table_info(tables: str = "") -> str:
    """Get schema for specified tables. If empty, shows all tables."""
    try:
        cursor = db.cursor()
        if tables:
            table_list = [t.strip() for t in tables.split(',')]
        else:
            cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
            table_list = [row[0] for row in cursor.fetchall()]

        result = []
        for table in table_list:
            cursor.execute(f"PRAGMA table_info({table})")
            columns = cursor.fetchall()
            result.append(f"Table: {table}")
            for col in columns:
                result.append(f"  {col[1]} ({col[2]})")
            result.append("")
        return "\n".join(result)
    except Exception as e:
        return f"Error: {str(e)}"

def list_database_tables() -> str:
    """List all tables in the database."""
    try:
        cursor = db.cursor()
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
        tables = cursor.fetchall()
        return "\n".join(table[0] for table in tables)
    except Exception as e:
        return f"Error: {str(e)}"

def query_data(sql: str) -> str:
    """Execute SQL queries safely on the salaries database."""
    try:
        cursor = db.cursor()
        cursor.execute(sql)
        result = cursor.fetchall()
        db.commit()
        return "\n".join(str(row) for row in result)
    except Exception as e:
        return f"Error: {str(e)}"

# Tool schemas
TOOLS = [
    {
        "name": "execute_sql_query",
        "description": "Execute SQL queries safely on the salaries database",
        "inputSchema": {
            "type": "object",
            "properties": {
                "sql": {
                    "type": "string",
                    "description": "SQL query to execute"
                }
            },
            "required": ["sql"]
        }
    },
    {
        "name": "get_table_info",
        "description": "Get schema for specified tables. If empty, shows all tables",
        "inputSchema": {
            "type": "object",
            "properties": {
                "tables": {
                    "type": "string",
                    "description": "Comma-separated table names (optional)"
                }
            }
        }
    },
    {
        "name": "list_database_tables",
        "description": "List all tables in the database",
        "inputSchema": {
            "type": "object",
            "properties": {}
        }
    },
    {
        "name": "query_data",
        "description": "Execute SQL queries safely on the salaries database",
        "inputSchema": {
            "type": "object",
            "properties": {
                "sql": {
                    "type": "string",
                    "description": "SQL query to execute"
                }
            },
            "required": ["sql"]
        }
    }
]

# Tool handlers
TOOL_HANDLERS = {
    "execute_sql_query": execute_sql_query,
    "get_table_info": get_table_info,
    "list_database_tables": list_database_tables,
    "query_data": query_data
}

def main():
    """Main loop for MCP server"""
    while True:
        try:
            # Read a line from stdin
            line = sys.stdin.readline()
            if not line:
                break
                
            # Parse JSON-RPC request
            try:
                request = json.loads(line.strip())
                method = request.get('method')
                req_id = request.get('id')
                
                # Handle different methods
                if method == 'initialize':
                    response = {
                        "jsonrpc": "2.0",
                        "id": req_id,
                        "result": {
                            "protocolVersion": "2024-11-05",
                            "serverInfo": {
                                "name": "security-hub",
                                "version": "0.1.0"
                            },
                            "capabilities": {
                                "tools": {}
                            }
                        }
                    }
                elif method == 'tools/list':
                    response = {
                        "jsonrpc": "2.0",
                        "id": req_id,
                        "result": {
                            "tools": TOOLS
                        }
                    }
                elif method == 'tools/call':
                    params = request.get('params', {})
                    tool_name = params.get('name')
                    arguments = params.get('arguments', {})
                    
                    if tool_name in TOOL_HANDLERS:
                        try:
                            result = TOOL_HANDLERS[tool_name](**arguments)
                            response = {
                                "jsonrpc": "2.0",
                                "id": req_id,
                                "result": {
                                    "content": [
                                        {
                                            "type": "text",
                                            "text": result
                                        }
                                    ]
                                }
                            }
                        except Exception as e:
                            response = {
                                "jsonrpc": "2.0",
                                "id": req_id,
                                "error": {
                                    "code": -32603,
                                    "message": str(e)
                                }
                            }
                    else:
                        response = {
                            "jsonrpc": "2.0",
                            "id": req_id,
                            "error": {
                                "code": -32601,
                                "message": f"Tool not found: {tool_name}"
                            }
                        }
                else:
                    response = {
                        "jsonrpc": "2.0",
                        "id": req_id,
                        "result": {}
                    }
                
                # Send response
                sys.stdout.write(json.dumps(response) + '\n')
                sys.stdout.flush()
                
            except json.JSONDecodeError:
                continue
                
        except KeyboardInterrupt:
            break
        except Exception as e:
            sys.stderr.write(f"Error: {e}\n")
            sys.stderr.flush()

if __name__ == "__main__":
    main()