#!/usr/bin/env python3
"""Minimal MCP server for testing"""

import sys
import json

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
                                "name": "test-mcp-server",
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
                            "tools": [
                                {
                                    "name": "test_tool",
                                    "description": "A test tool"
                                }
                            ]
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