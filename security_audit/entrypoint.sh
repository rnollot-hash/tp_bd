#!/bin/bash
set -e

echo
echo "=== APPLICATION / DATABASE AUDIT ==="
python main.py

echo "=== HOST / SYSTEM SECURITY AUDIT ==="
bash /audit/host_security_audit.sh