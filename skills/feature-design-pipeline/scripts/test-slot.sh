#!/usr/bin/env bash
# Shared gate for private test worlds, so parallel agents do not run the machine out of memory.
#
# Every agent on the machine must use the same lock folder. Set TEST_SLOT_DIR to one absolute
# path and put it in every brief. There is no default: harnesses often give each session its
# own temp folder, which would silently give every agent its own gate.
#
#   slot=$(bash test-slot.sh acquire <agent-name>)   prints a slot name and exits 0, or exits 1
#                                                    (no free slot, or free RAM too low): wait
#                                                    about a minute and try again
#   bash test-slot.sh release <slot>                 always, once your world has exited
#   bash test-slot.sh status
#
# Settings (environment):
#   TEST_SLOT_MAX          most worlds at once (default 5)
#   TEST_SLOT_MIN_FREE_MB  refuse below this much free RAM (default 5000)
#   TEST_SLOT_STALE_S      a slot older than this is taken as abandoned and reclaimed (default 3600)
# A test world uses about 1.4 GB, so size these to the machine.

LOCKS=${TEST_SLOT_DIR:-}
MAX=${TEST_SLOT_MAX:-5}
MIN_FREE_MB=${TEST_SLOT_MIN_FREE_MB:-5000}
STALE_S=${TEST_SLOT_STALE_S:-3600}

usage() {
	echo "usage: TEST_SLOT_DIR=<shared folder> $0 acquire <agent-name> | release <slot> | status" >&2
	exit 2
}

# Free physical memory in MB (Windows through PowerShell, Linux through /proc/meminfo).
free_mb() {
	if command -v powershell >/dev/null 2>&1; then
		powershell -NoProfile -Command "[int]((Get-CimInstance Win32_OperatingSystem).FreePhysicalMemory/1024)" | tr -d '\r'
	elif [ -r /proc/meminfo ]; then
		awk '/^MemAvailable:/ { print int($2 / 1024) }' /proc/meminfo
	else
		echo "cannot read free memory" >&2
		echo 0
	fi
}

[ -n "$LOCKS" ] || { echo "TEST_SLOT_DIR is not set" >&2; usage; }

case "$1" in
	acquire)
		[ -n "$2" ] || usage
		mkdir -p "$LOCKS" || exit 2
		f=$(free_mb)
		if [ "${f:-0}" -lt "$MIN_FREE_MB" ]; then
			echo "low RAM: ${f} MB free, need ${MIN_FREE_MB}" >&2
			exit 1
		fi
		now=$(date +%s)
		i=1
		while [ "$i" -le "$MAX" ]; do
			s="$LOCKS/slot-$i"
			if [ -d "$s" ]; then
				t=$(cat "$s/time" 2>/dev/null || echo "$now")
				if [ $((now - t)) -gt "$STALE_S" ]; then
					rm -rf "$s"
				fi
			fi
			# mkdir is atomic: exactly one agent gets each slot.
			if mkdir "$s" 2>/dev/null; then
				echo "$2" > "$s/owner"
				echo "$now" > "$s/time"
				echo "slot-$i"
				exit 0
			fi
			i=$((i + 1))
		done
		echo "no free slot (max $MAX)" >&2
		exit 1
		;;
	release)
		case "$2" in
			slot-[0-9]*) rm -rf "${LOCKS:?}/$2" ;;
			*) usage ;;
		esac
		exit 0
		;;
	status)
		echo "free RAM: $(free_mb) MB, need ${MIN_FREE_MB}; max ${MAX} worlds; locks in ${LOCKS}"
		now=$(date +%s)
		for s in "$LOCKS"/slot-*; do
			[ -d "$s" ] || continue
			t=$(cat "$s/time" 2>/dev/null || echo "$now")
			echo "$(basename "$s"): $(cat "$s/owner" 2>/dev/null), $(((now - t) / 60)) min"
		done
		exit 0
		;;
esac
usage
