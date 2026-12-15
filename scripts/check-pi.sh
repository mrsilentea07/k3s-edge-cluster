#!/bin/bash
# Τρέχει στο laptop. Ελέγχει το edge-srv1 και γράφει τα αποτελέσματα σε αρχείο.
PI=${1:-edge-srv1.local}
ROOT=$(cd "$(dirname "$0")/.." && pwd)
OUT="$ROOT/nodes/edge-srv1/logs/check.txt"

{
  echo "== laptop"
  date
  ip route | grep default
  echo "== pi ($PI)"
  ssh -o ConnectTimeout=10 pi@"$PI" '
    hostname
    uname -m
    cloud-init status
    ip -4 addr show wlan0
    ip link show wlan0
    ip route
    cat /sys/fs/cgroup/cgroup.controllers
    free -h
    df -h /
    vcgencmd get_throttled
    timedatectl
    ping -c 2 -W 3 1.1.1.1'
} 2>&1 | tee "$OUT"
