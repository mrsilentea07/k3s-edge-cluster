#!/bin/bash
# Στήνει το mini PC ως K3s master, χωρίς internet. Τρέχει στο mini PC με sudo.
set -euo pipefail
SRC=http://192.168.1.100:8000/master
IMAGES=/var/lib/rancher/k3s/agent/images
PUBKEY='ssh-ed25519 AAAAC3NzaC1lZDI1NTE5AAAAIFMV01NqbuPJTLY8jryTMY8ur0+e4n/0n7Ki8ObrKQFr mrsilentea@mrsilentea-ROG-Strix-G513RC-G513RC'
stop() { echo "ΣΤΑΜΑΤΗΣΕ: $1"; exit 1; }
trap 'echo "ΑΠΕΤΥΧΕ στη γραμμή $LINENO. Στείλε φωτογραφία."' ERR

echo "== 1. Έλεγχοι"
[ "$(id -u)" = 0 ] || stop "τρέξε το με sudo"
[ "$(hostname)" = edge-srv1 ] || stop "το όνομα δεν είναι edge-srv1"
ip -4 addr show eno1 | grep -q '192.168.1.11/' || stop "η IP δεν είναι 192.168.1.11"
[ ! -e /etc/systemd/system/k3s.service ] || stop "το k3s είναι ήδη εγκατεστημένο"
USR=${SUDO_USER:?}; HOMEDIR=$(getent passwd "$USR" | cut -d: -f6)
date

echo "== 2. Λήψη αρχείων από το laptop"
TMP=$(mktemp -d); trap 'rm -rf "$TMP"' EXIT; cd "$TMP"
for f in k3s install.sh k3s-airgap-images-amd64.tar.zst \
         ssh/libwrap0.deb ssh/openssh-client.deb ssh/openssh-server.deb ssh/openssh-sftp-server.deb; do
  wget -q "$SRC/$f"
done
sha256sum -c <<'SUMS'
4fb5ac92de0e3a374e84120d2b4b593aa70e2b48a15a5f75fe5b609bf056122f  k3s
c2a2643dd7c259121a876d16538844c60928de3d38ae98f22f7b95a7ffcfab9d  install.sh
c7b8304be598b57acfe2a992b84e0e51c683ce17f0a609d694405d202689d4a0  k3s-airgap-images-amd64.tar.zst
36118b862539868408ee056411d6e470068d14c46e5296b29bfb744770f5d2ce  libwrap0.deb
5fb4429e9eff60a5b4ddb68ccf0c46ee67066b445794ede5fe181e64c4a8b795  openssh-client.deb
5d0d5eb672ddc27601e2da4e8465c5736dc73375a21bc1cd1834fcb08fb155bf  openssh-server.deb
111fb22cab9abf220b681f97eefa195ccfacef7d85561772ecef22e88db2d7bb  openssh-sftp-server.deb
SUMS

echo "== 3. SSH, μόνο με το κλειδί του laptop"
mkdir -p /etc/ssh/sshd_config.d
echo 'PasswordAuthentication no' > /etc/ssh/sshd_config.d/10-key-only.conf
DEBIAN_FRONTEND=noninteractive dpkg -i --force-confold ./*.deb
install -d -m 700 -o "$USR" -g "$USR" "$HOMEDIR/.ssh"
touch "$HOMEDIR/.ssh/authorized_keys"
grep -qxF "$PUBKEY" "$HOMEDIR/.ssh/authorized_keys" || echo "$PUBKEY" >> "$HOMEDIR/.ssh/authorized_keys"
chown "$USR:$USR" "$HOMEDIR/.ssh/authorized_keys"; chmod 600 "$HOMEDIR/.ssh/authorized_keys"
systemctl enable --now ssh

echo "== 4. K3s master"
install -m 755 k3s /usr/local/bin/k3s
mkdir -p "$IMAGES"; cp k3s-airgap-images-amd64.tar.zst "$IMAGES/"
INSTALL_K3S_SKIP_DOWNLOAD=true sh install.sh server \
  --node-ip 192.168.1.11 --flannel-iface eno1 \
  --tls-san 192.168.1.11 --tls-san 192.168.1.10 \
  --write-kubeconfig-mode 644 --disable traefik

echo "== 5. Token για τον worker (το διαβάζει μόνο ο $USR)"
for i in $(seq 60); do [ -s /var/lib/rancher/k3s/server/node-token ] && break; sleep 2; done
install -m 600 -o "$USR" -g "$USR" /var/lib/rancher/k3s/server/node-token "$HOMEDIR/.k3s-join-token"

echo "== Κλειδί αυτού του μηχανήματος:"
ssh-keygen -lf /etc/ssh/ssh_host_ed25519_key.pub
echo "== ΤΕΛΟΣ, ΟΛΑ ΚΑΛΑ"
