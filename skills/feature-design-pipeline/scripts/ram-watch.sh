#!/usr/bin/env bash
# Watches free RAM while test worlds run. Appends "time,free_mb,worlds" to a CSV every interval
# and prints one line only when the state changes: ok, low or critical. Run it in the background
# under the harness's monitor, so each printed line arrives as a notification.
#
#   bash ram-watch.sh <csv-file> [interval_s=20] [low_mb=6000] [critical_mb=3000] [margin_mb=500]
#
# Hysteresis: a worse state is reported at once; a better one only once free RAM is margin_mb
# above the threshold it fell through, so a machine sitting at a line does not flap.
# "worlds" counts dd.exe processes on Windows (0 elsewhere).
# On "low", start nothing new. On "critical", stop your own worlds by PID.
# RAM_WATCH_ITERATIONS=<n> stops after n samples (for testing); the default runs until killed.

CSV=$1
INTERVAL=${2:-20}
LOW=${3:-6000}
CRITICAL=${4:-3000}
MARGIN=${5:-500}
ITERATIONS=${RAM_WATCH_ITERATIONS:-0}

[ -n "$CSV" ] || { echo "usage: $0 <csv-file> [interval_s] [low_mb] [critical_mb] [margin_mb]" >&2; exit 2; }

free_mb() {
	if command -v powershell >/dev/null 2>&1; then
		powershell -NoProfile -Command "[int]((Get-CimInstance Win32_OperatingSystem).FreePhysicalMemory/1024)" | tr -d '\r'
	elif [ -r /proc/meminfo ]; then
		awk '/^MemAvailable:/ { print int($2 / 1024) }' /proc/meminfo
	else
		echo 0
	fi
}

worlds() {
	if command -v tasklist >/dev/null 2>&1; then
		tasklist //FI "IMAGENAME eq dd.exe" //NH 2>/dev/null | grep -ci '^dd\.exe'
	else
		echo 0
	fi
}

state=""
count=0
while :; do
	f=$(free_mb)
	f=${f:-0}
	n=$(worlds)
	echo "$(date +%T),$f,${n:-0}" >> "$CSV"
	new=$state
	case "$state" in
		critical)
			if [ "$f" -ge $((LOW + MARGIN)) ]; then new=ok
			elif [ "$f" -ge $((CRITICAL + MARGIN)) ]; then new=low
			fi ;;
		low)
			if [ "$f" -lt "$CRITICAL" ]; then new=critical
			elif [ "$f" -ge $((LOW + MARGIN)) ]; then new=ok
			fi ;;
		*)
			if [ "$f" -lt "$CRITICAL" ]; then new=critical
			elif [ "$f" -lt "$LOW" ]; then new=low
			else new=ok
			fi ;;
	esac
	if [ "$new" != "$state" ]; then
		echo "RAM $new: $f MB free, ${n:-0} world(s) running"
		state=$new
	fi
	count=$((count + 1))
	if [ "$ITERATIONS" -gt 0 ] && [ "$count" -ge "$ITERATIONS" ]; then
		exit 0
	fi
	sleep "$INTERVAL"
done
