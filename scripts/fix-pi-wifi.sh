#!/bin/bash
# Τρέχει στο laptop. Βάζει το σωστό Wi-Fi στο Pi μέσω SSH.
PI=${1:-192.168.1.101}
ROUTER_WIFI="ReMeDeS"
NORMAL_WIFI="AUTh web connect"
ROOT=$(cd "$(dirname "$0")/.." && pwd)
LOG="$ROOT/nodes/edge-srv1/logs/wifi-log.txt"

# Ο κωδικός δεν εμφανίζεται στην οθόνη και δεν γράφεται στον φάκελο του project
read -rsp "Κωδικός του Wi-Fi $ROUTER_WIFI: " PASS
echo
nmcli con mod "$ROUTER_WIFI" wifi-sec.psk "$PASS" || exit 1

# Ό,τι κι αν γίνει, στο τέλος επιστροφή στο κανονικό Wi-Fi
trap 'echo "== Επιστροφή στο $NORMAL_WIFI"; nmcli con up "$NORMAL_WIFI"' EXIT

echo "== Σύνδεση του laptop στο $ROUTER_WIFI"
if ! nmcli con up "$ROUTER_WIFI" < /dev/null; then
  echo "ΑΠΕΤΥΧΕ: μάλλον λάθος κωδικός. Στο Pi δεν άλλαξε τίποτα." | tee "$LOG"
  exit 1
fi
sleep 3

echo "== Ρύθμιση του Pi"
printf '%s\n' "$PASS" | ssh -o StrictHostKeyChecking=accept-new -o ConnectTimeout=15 pi@"$PI" '
  IFS= read -r PASS
  hostname
  sudo rfkill unblock wifi
  sudo nmcli con delete router-wifi 2>/dev/null
  sudo nmcli con add type wifi ifname wlan0 con-name router-wifi ssid ReMeDeS \
    wifi-sec.key-mgmt wpa-psk wifi-sec.psk "$PASS" \
    wifi.powersave 2 connection.autoconnect-priority 10
  sudo nmcli con up router-wifi
  sleep 3
  echo "== Έλεγχοι"
  ip -br -4 addr
  uname -m
  cloud-init status
  cat /sys/fs/cgroup/cgroup.controllers
  free -h
  df -h /
  vcgencmd get_throttled
' 2>&1 | tee "$LOG"
