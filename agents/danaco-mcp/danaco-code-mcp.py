#!/usr/bin/env python3
# Danaco Agent [danaco-agent-5-0] · Danaco Code CLI by Danaco Official
"""Serwer MCP Danaco (monorepo danaco-code-mcp) uruchamiany przez launcher z katalogu serwerów MCP."""
import runpy

runpy.run_path("/danaco-nexus/danaco-programs/agents/danaco-code-mcp/services/server/src/mcp_server.py", run_name="__main__")
