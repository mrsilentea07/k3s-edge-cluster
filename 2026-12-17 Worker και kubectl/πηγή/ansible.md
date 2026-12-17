<div class="cover" markdown="1">
<div class="big">Νέο Raspberry Pi και Ansible</div>
<div class="sub">Τι κάναμε στις 17 Δεκεμβρίου 2026, τι είναι το Ansible και πώς μιλάνε τα μηχανήματα</div>

Ετοιμάσαμε ένα τρίτο μηχάνημα, το Raspberry Pi 3B+ `edge-ag2`, και το συνδέσαμε στο Ansible. Δεν έχει μπει ακόμα στο K3s cluster: αυτό θα γίνει με playbooks.

| Μέρος | Τι | Κατάσταση |
|---|---|---|
| Α | Λειτουργικό, όνομα, κλειδί SSH, καλώδιο | ✓ |
| Β | Το `edge-ag2` στο inventory, `ping` και στους δύο workers | ✓ |
| Γ | Playbooks για ώρα και σταθερή IP | ◌ |
| Δ | Playbook για την εγκατάσταση του K3s | ◌ |
| Ε | Label και έλεγχος με 3 κόμβους | ◌ |

<figure><img src="ansible-net.svg" style="width:100%"><figcaption>Τα μηχανήματα στο τέλος της ημέρας.</figcaption></figure>

!!! danger "Πρώτο πράγμα για αύριο: η θερμοκρασία"
    Το `edge-ag2` ήταν στους **74.1 °C χωρίς να κάνει δουλειά**. Το `edge-ag1`, που τρέχει K3s, ήταν στους 54.8 °C. Θέλει καλύτερο αερισμό ή ψύκτρα πριν βάλουμε το K3s.
</div>

# Τι είναι το Ansible

Πρόγραμμα που ρυθμίζει πολλούς υπολογιστές από έναν. Γράφεις σε ένα αρχείο τι θέλεις να γίνει, και το Ansible μπαίνει σε κάθε μηχάνημα και το κάνει.

| Με το χέρι | Με Ansible |
|---|---|
| `ssh` σε κάθε Pi και οι ίδιες εντολές ξανά | Μία εντολή για όλα |
| Εύκολα ξεχνάς ένα βήμα | Τα βήματα είναι γραμμένα στη σειρά |
| Δεν θυμάσαι τι έκανες | Το αρχείο είναι και η τεκμηρίωση |
| Νέο Pi: όλα από την αρχή | Νέο Pi: μία γραμμή στο inventory |

## Οι λέξεις

| Λέξη | Τι είναι | Στο project |
|---|---|---|
| **Control node** | Το μηχάνημα όπου τρέχει το Ansible | Το laptop |
| **Managed node** | Μηχάνημα που ρυθμίζεται | Mini PC και τα δύο Pi |
| **Inventory** | Κατάλογος μηχανημάτων, σε ομάδες | `ansible/inventory` |
| **Module** | Έτοιμο εργαλείο για μία δουλειά | `ping`, `command` |
| **Task** | Μία εργασία: ένα module με τις ρυθμίσεις του | «Βάλε την ώρα» |
| **Playbook** | Αρχείο YAML με tasks στη σειρά | `first.yml` |
| **become** | Εκτέλεση ως διαχειριστής, με `sudo` | Θα το χρειαστούμε για την ώρα |

## Ansible και Kubernetes: ποιος κάνει τι

| | Ansible | Kubernetes (K3s) |
|---|---|---|
| Ασχολείται με | Τα **μηχανήματα**: ώρα, IP, εγκαταστάσεις | Τις **εφαρμογές**: τι τρέχει και πού |
| Πότε δουλεύει | Μόνο όταν το τρέχεις | Συνέχεια |
| Μιλάει μέσω | SSH, θύρα 22 | API server, θύρα 6443 |

Πρώτα το Ansible ετοιμάζει το Pi, μετά το K3s τρέχει εφαρμογές πάνω του.

# Πώς μιλάνε μεταξύ τους

<figure><img src="ansible-flow.svg" style="width:100%"><figcaption>Τι γίνεται σε κάθε task.</figcaption></figure>

1. Το Ansible διαβάζει το **inventory** και βρίσκει διεύθυνση και χρήστη.
2. Συνδέεται με **SSH**, με το ίδιο κλειδί που χρησιμοποιούμε κι εμείς. Γι' αυτό δεν ζητά κωδικό.
3. Στέλνει ένα μικρό πρόγραμμα Python, το **module**, και το τρέχει εκεί.
4. Παίρνει πίσω το αποτέλεσμα και σβήνει το module.

**Τι σημαίνει αυτό στην πράξη:**

- Στους κόμβους **δεν εγκαθιστούμε Ansible**. Αρκούν SSH και Python 3, που υπάρχουν ήδη.
- Δεν χρειάζεται internet, μόνο το τοπικό δίκτυο.
- Ξεκινά πάντα το laptop. Οι κόμβοι **δεν** μιλάνε μεταξύ τους μέσω Ansible.
- Κάθε task τρέχει παράλληλα σε όλα τα μηχανήματα. Όταν τελειώσουν όλα, πάει στο επόμενο.

## Ποιος μιλάει με ποιον

| Από | Προς | Μέσω | Για |
|---|---|---|---|
| Laptop | Όλους τους κόμβους | SSH, 22 | `ssh`, `scp`, Ansible |
| Laptop | `edge-srv1` | HTTPS, 6443 | `kubectl` |
| `edge-ag1` | `edge-srv1` | HTTPS, 6443 | Ο worker παίρνει οδηγίες από τον master |
| Pods | Pods σε άλλο κόμβο | Flannel, 8472 UDP | Επικοινωνία εφαρμογών |

Το `edge-ag2` έχει προς το παρόν μόνο την πρώτη γραμμή.

# Μέρος Α: το νέο Raspberry Pi

Το Ansible μπαίνει με SSH, άρα το Pi χρειάζεται πρώτα λειτουργικό, δίκτυο και το κλειδί μας. Αυτό γίνεται με το χέρι, μία φορά.

## 1. Έλεγχος και εγγραφή της κάρτας

@laptop Είναι σωστό το αρχείο του λειτουργικού;

```
cd ~/Downloads
xz -t 2026-12-15-raspios-trixie-arm64-lite.img.xz && echo XZ_OK
sha256sum 2026-12-15-raspios-trixie-arm64-lite.img.xz
```

@laptop Ποια συσκευή είναι η κάρτα; Ήταν η `/dev/sda`, 58.2G, `INTENSO`:

```
lsblk -o NAME,SIZE,TYPE,TRAN,MODEL,LABEL,MOUNTPOINTS
```

@laptop Αποσύνδεση και εγγραφή:

```
udisksctl unmount -b /dev/sda1
set -o pipefail
xz -dc ~/Downloads/2026-12-15-raspios-trixie-arm64-lite.img.xz | sudo dd of=/dev/sda bs=4M iflag=fullblock conv=fsync status=progress && echo FLASH_OK
```

!!! danger "Το dd σβήνει χωρίς να ρωτήσει"
    Γράφει στη συσκευή που λέει το `of=`. Πάντα `lsblk` πριν, γιατί το `sda` μπορεί άλλη φορά να είναι άλλος δίσκος.

Η κάρτα απέκτησε δύο partitions: το `bootfs` με τις ρυθμίσεις και το `rootfs` με το Linux. Για να ανοίξουμε το πρώτο:

@laptop

```
udisksctl mount -b /dev/sda1
```

## 2. Τα τρία αρχεία ρυθμίσεων

Βρίσκονται στο `/media/mrsilentea/bootfs/`. Τα `user-data` και `network-config` είχαν αρχικά μόνο σχόλια, οπότε τα αντικαταστήσαμε ολόκληρα.

**`user-data`**: όνομα, χρήστης και κλειδί.

```
#cloud-config
hostname: edge-ag2
manage_etc_hosts: true
timezone: Europe/Athens
users:
  - name: pi
    groups: [sudo, adm, video, plugdev, netdev]
    shell: /bin/bash
    sudo: ALL=(ALL) NOPASSWD:ALL
    lock_passwd: true
    ssh_authorized_keys:
      - ssh-ed25519 AAAA... (το δημόσιο κλειδί του laptop)
ssh_pwauth: false
runcmd:
  - [systemctl, enable, --now, ssh]
```

Δύο γραμμές το κάνουν έτοιμο για Ansible: το `ssh_authorized_keys` το αφήνει να μπει, και το `NOPASSWD` του επιτρέπει `sudo` χωρίς κωδικό.

**`network-config`**: μόνο καλώδιο, άρα δεν χρειάστηκε κωδικός Wi-Fi.

```
network:
  version: 2
  ethernets:
    eth0:
      dhcp4: true
      optional: true
```

**`cmdline.txt`**: οδηγίες για τον πυρήνα, σε **μία** γραμμή. Προσθέσαμε στο τέλος τα cgroups μνήμης, που χρειάζεται το K3s:

```
console=serial0,115200 console=tty1 root=PARTUUID=7e8b7281-02 rootfstype=ext4 fsck.repair=yes rootwait resize cgroup_memory=1 cgroup_enable=memory
```

@laptop Ασφαλής αφαίρεση της κάρτας:

```
sync
udisksctl unmount -b /dev/sda1
```

## 3. Πρώτο boot και έλεγχος

Κάρτα στο Pi, καλώδιο σε θύρα LAN του router, και ρεύμα τελευταίο.

@laptop Το `.local` βρίσκει το Pi με το όνομά του, όταν δεν ξέρουμε την IP:

```
ping -c 3 edge-ag2.local
ssh pi@edge-ag2.local
```

@rpi

```
cloud-init status
cat /sys/fs/cgroup/cgroup.controllers
df -h /
vcgencmd get_throttled
vcgencmd measure_temp
date
```

| Έλεγχος | Αποτέλεσμα | |
|---|---|---|
| Πλακέτα | Raspberry Pi 3 Model B Plus Rev 1.3 | Σωστό |
| `cloud-init status` | `done` | Οι ρυθμίσεις εφαρμόστηκαν |
| cgroups | `cpuset cpu io memory pids` | Υπάρχει το `memory` |
| Δίσκος | 57 GB, 52 ελεύθερα | Μεγάλωσε σε όλη την κάρτα |
| IP | `192.168.1.101` | Προσωρινή, θα γίνει `.13` |
| Ώρα | 15 Δεκεμβρίου | **Λάθος**, θα τη βάλει το Ansible |
| `get_throttled` | `0x80008` | **Πάνω από το όριο των 60 °C**. Δεν είναι πρόβλημα ρεύματος |

# Μέρος Β: το Pi στο Ansible

Το Ansible είχε εγκατασταθεί στο laptop στις 16/12, με `pipx install --include-deps ansible`. Έκδοση: core 2.21.7. Όλες οι εντολές τρέχουν μέσα στον φάκελο `ansible/`.

## Το inventory

@laptop

```
cd ~/Desktop/cluster_auth/ansible
nano inventory
```

```
[practice]
laptop ansible_connection=local

[master]
edge-srv1 ansible_host=192.168.1.11 ansible_user=issel

[workers]
edge-ag1 ansible_host=192.168.1.12  ansible_user=pi
edge-ag2 ansible_host=edge-ag2.local ansible_user=pi
```

| Κομμάτι | Σημαίνει |
|---|---|
| `[workers]` | Όνομα ομάδας. Μια εντολή στο `workers` πάει και στα δύο Pi |
| `edge-ag2` | Πώς το λέμε στο Ansible |
| `ansible_host` | Πού θα το βρει. Προσωρινά με όνομα, γιατί θα αλλάξει η IP |
| `ansible_user` | Με ποιον χρήστη μπαίνει |
| `ansible_connection=local` | Χωρίς SSH, για δοκιμές στο ίδιο το laptop |

## Η πρώτη δοκιμή

@laptop

```
ansible -i inventory workers -m ping
```
```out
edge-ag2 | SUCCESS => {
    "changed": false,
    "ping": "pong"
}
edge-ag1 | SUCCESS => {
    "changed": false,
    "ping": "pong"
}
```

Το `-i` λέει ποιον κατάλογο να διαβάσει, το `workers` σε ποια ομάδα, και το `-m` ποιο module.

Αυτό το `ping` **δεν** είναι του δικτύου. Ελέγχει ότι το Ansible μπαίνει με SSH και βρίσκει Python. Το `[WARNING]` για τον Python interpreter δεν μας πειράζει.

@laptop Μια σκέτη εντολή σε όλους, χωρίς playbook:

```
ansible -i inventory workers -a "vcgencmd measure_temp"
```
```out
edge-ag2 | CHANGED | rc=0 >>
temp=74.1'C
edge-ag1 | CHANGED | rc=0 >>
temp=54.8'C
```

## Πώς διαβάζεται ένα playbook

Το `first.yml`, που γράφτηκε στις 16/12:

```
- name: first playbook
  hosts: practice
  tasks:
     - name: check connection
       ansible.builtin.ping:
```

Διαβάζεται: «στην ομάδα `practice` κάνε μία εργασία, το `ping`».

@laptop

```
ansible-playbook -i inventory first.yml
```
```out
TASK [Gathering Facts] *****************
ok: [laptop]

TASK [check connection] ****************
ok: [laptop]

PLAY RECAP *****************************
laptop : ok=2  changed=0  unreachable=0  failed=0
```

Το `Gathering Facts` γίνεται αυτόματα στην αρχή: το Ansible μαζεύει πληροφορίες για κάθε μηχάνημα.

| Στο RECAP | Σημαίνει |
|---|---|
| `ok` | Εργασίες που πέτυχαν |
| `changed` | Πόσες από αυτές άλλαξαν κάτι |
| `unreachable` | Δεν συνδέθηκε με SSH |
| `failed` | Η εργασία απέτυχε |

Τα περισσότερα modules αλλάζουν κάτι μόνο αν χρειάζεται, οπότε ένα playbook μπορεί να ξανατρέξει χωρίς ζημιά. Αυτό λέγεται **idempotency**. Το `command` είναι εξαίρεση: τρέχει την εντολή κάθε φορά.

# Αύριο

## Άνοιγμα

1. Router, μετά mini PC, μετά τα δύο Pi. Αναμονή 2 με 3 λεπτά.
2. Έλεγχος ότι απαντούν, και πόσο ζεστά είναι:

@laptop

```
cd ~/Desktop/cluster_auth/ansible
ansible -i inventory workers -m ping
ansible -i inventory workers -a "vcgencmd measure_temp"
```

## Το πρώτο βήμα: time.yml

!!! note "Δεν έχει γραφτεί ακόμα"
    Κανένα από τα δύο Pi δεν κρατά την ώρα όταν σβήνει. Αυτό το playbook θα τρέχει μετά από κάθε άνοιγμα.

```
- name: Set the clock on the workers
  hosts: workers
  become: true
  tasks:
    - name: Copy the laptop's time
      ansible.builtin.command: date -s @{{ lookup('pipe', 'date +%s') }}
```

Το `lookup('pipe', ...)` τρέχει το `date +%s` **στο laptop** και στέλνει το αποτέλεσμα στα Pi.

@laptop

```
ansible-playbook -i inventory time.yml --syntax-check
ansible-playbook -i inventory time.yml
ansible -i inventory workers -a date
```

## Η συνέχεια

| Σειρά | Τι | Σημείωση |
|---|---|---|
| 1 | Ώρα | `time.yml` |
| 2 | Σταθερή IP `192.168.1.13` στο `edge-ag2` | Μετά αλλάζει και το `ansible_host` στο inventory |
| 3 | `gpu_mem=16` και κλειστό Bluetooth | Όπως στο `edge-ag1`, για λιγότερη μνήμη |
| 4 | Αντιγραφή των αρχείων K3s (arm64) | Υπάρχουν στο `~/Desktop/k3s-offline/worker` |
| 5 | Εγκατάσταση του agent | Με `--flannel-iface eth0`. Στο `edge-ag1` είναι `wlan0` |
| 6 | Label και `kubectl get nodes` | Θέλουμε 3 κόμβους `Ready`. Μετά, τα πρώτα pods |

Η διαφορά `eth0` και `wlan0` θα γίνει μεταβλητή στο inventory, ώστε ένα playbook να κάνει για όλους τους workers. Το token του K3s δεν γράφεται ποτέ σε playbook ή inventory.

## Κλείσιμο για σήμερα

Πάντα με εντολή, και το ρεύμα βγαίνει αφού σταματήσει το πράσινο LED.

@laptop

```
ssh pi@edge-ag2.local sudo shutdown -h now
ssh pi@192.168.1.12 sudo shutdown -h now
ssh -t issel@192.168.1.11 sudo shutdown -h now
```
