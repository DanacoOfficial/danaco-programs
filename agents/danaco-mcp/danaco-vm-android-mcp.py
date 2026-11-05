#!/usr/bin/python3
# Danaco Agent [danaco-agent-5-0] · Danaco Code CLI by Danaco Official
"""Uruchamia serwer MCP maszyn wirtualnych dla puli android (plik /danaco-nexus/danaco-config/danaco-mcp-programs-config/servers.tsv nie przenosi argumentów)."""
import os
import runpy
import sys

sys.dont_write_bytecode = True
sys.argv = [os.path.realpath(__file__), "android"]
runpy.run_path(os.path.join(os.path.dirname(os.path.realpath(__file__)), "danaco-vm-mcp.py"), run_name="__main__")
