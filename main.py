#!/usr/bin/env python3
"""
Main entry point for the LAN Security System.

This script provides the primary command-line interface for running the
LAN Security System in various modes (daemon, interactive, status check).
"""

from lan_security_system.core.system_manager import main

if __name__ == "__main__":
    exit(main())