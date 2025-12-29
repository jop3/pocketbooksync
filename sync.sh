#!/data/data/com.termux/files/usr/bin/bash
# Quick sync script for Termux
# Usage: ./sync.sh

cd "$(dirname "$0")"
python sync_epubs.py
