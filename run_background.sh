#!/usr/bin/env bash
# Run flight_monitor.py in the background, logging all output to flight_log.txt
# Usage: bash run_background.sh

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
LOG_FILE="$SCRIPT_DIR/flight_log.txt"
PID_FILE="$SCRIPT_DIR/flight_monitor.pid"

if [ -f "$PID_FILE" ]; then
    OLD_PID=$(cat "$PID_FILE")
    if kill -0 "$OLD_PID" 2>/dev/null; then
        echo "Monitor already running (PID $OLD_PID). Stop it first with: kill $OLD_PID"
        exit 1
    fi
fi

nohup python3 "$SCRIPT_DIR/flight_monitor.py" >> "$LOG_FILE" 2>&1 &
echo $! > "$PID_FILE"
echo "Flight monitor started (PID $(cat "$PID_FILE"))"
echo "Logs -> $LOG_FILE"
echo "Stop -> kill $(cat "$PID_FILE")"
