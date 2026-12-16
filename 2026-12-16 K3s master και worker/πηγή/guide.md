<div class="cover" markdown="1">
<div class="big">Από το μηδέν σε K3s cluster</div>
<div class="sub">Ένα mini PC, ένα Raspberry Pi και κάθε εντολή που γράψαμε, εξηγημένη για κάποιον που ξεκινά τώρα</div>

Στόχος είναι να συνεργάζονται δύο μικροί υπολογιστές σαν ένα σύστημα: ο ένας δίνει οδηγίες (**master**) και ο άλλος τις εκτελεί (**worker**). Αυτός ο οδηγός δείχνει πώς το στήσαμε, τι σημαίνει κάθε εντολή, τι πήγε στραβά και πώς το λύσαμε.

**Κατάσταση στις 16 Δεκεμβρίου 2026, 15:25**

| Κομμάτι | Κατάσταση |
|---|---|
| Τοπικό δίκτυο: laptop, router, mini PC, RPi | ✓ |
| Mini PC (`edge-srv1`): K3s master σε κατάσταση `Ready` | ✓ |
| RPi 3B (`edge-ag1`): λειτουργικό, αρχεία, ώρα, token | ✓ |
| RPi 3B: εγκατάσταση του K3s ως worker (κεφάλαιο 14) | ◌ |

Εργαστήριο ΑΠΘ · 15 και 16 Δεκεμβρίου 2026 · K3s v1.36.7+k3s1
</div>

<h1 class="nt">Περιεχόμενα</h1>

[TOC2]

# 1. Τι φτιάχνουμε

## Η ιδέα με ένα παράδειγμα

Σκέψου μια κουζίνα εστιατορίου. Ο **σεφ** δεν μαγειρεύει τα πάντα μόνος του: κρατάει τις παραγγελίες, αποφασίζει ποιος κάνει τι και, αν ένας μάγειρας φύγει, δίνει τη δουλειά του σε άλλον. Οι **μάγειρες** εκτελούν.

| Στην κουζίνα | Στο σύστημά μας |
|---|---|
| Ο σεφ | **Master**: το mini PC |
| Ο μάγειρας | **Worker**: το Raspberry Pi |
| Όλη η κουζίνα | **Cluster**: όλα τα μηχανήματα μαζί |
| Το πιάτο που ετοιμάζεται | **Pod**: μια εφαρμογή που τρέχει |
| Ο τρόπος οργάνωσης | **K3s**: το λογισμικό που τα συντονίζει |

## Γιατί το κάνουμε

Αντί να μπαίνουμε σε κάθε υπολογιστή και να ξεκινάμε προγράμματα με το χέρι, λέμε στον master «θέλω αυτή την εφαρμογή να τρέχει» και εκείνος αποφασίζει πού. Αν ένα μηχάνημα χαλάσει, η δουλειά μεταφέρεται σε άλλο.

Το **edge** στο «edge cluster» σημαίνει ότι οι υπολογιστές είναι μικροί και βρίσκονται κοντά εκεί που παράγονται τα δεδομένα, όχι σε ένα μακρινό data center. Ο τελικός στόχος του project είναι να ελέγχουμε δυναμικά ποια εφαρμογή τρέχει σε ποιο μηχάνημα και να τη μετακινούμε.

## Ολόκληρη η διαδρομή

| Στάδιο | Τι κάναμε | Πού | |
|---|---|---|---|
| Κεφ. 5 | Λειτουργικό στο Raspberry Pi | laptop, RPi | ✓ |
| Κεφ. 6 | Το RPi αλλάζει ρόλο: από master σε worker | RPi | ✓ |
| Κεφ. 7 | Πρόσβαση στο mini PC και έλεγχος αντοχής | mini PC | ✓ |
| Κεφ. 8 | Δίκτυο, σταθερή IP και όνομα στο mini PC | mini PC | ✓ |
| Κεφ. 9 | Λήψη του K3s και μεταφορά χωρίς internet | laptop | ✓ |
| Κεφ. 10 | Σωστή ώρα παντού | mini PC, RPi | ✓ |
| Κεφ. 11 | Εγκατάσταση του master | mini PC | ✓ |
| Κεφ. 12 | Προετοιμασία του worker | RPi | ✓ |
| Κεφ. 13 | Μεταφορά του token | laptop | ✓ |
| Κεφ. 14 | Εγκατάσταση του worker | RPi | ◌ |
| Κεφ. 15 | Η πρώτη εφαρμογή | mini PC | ◌ |

# 2. Οι λέξεις που πρέπει να ξέρεις

Διάβασέ τες μία φορά χωρίς να τις μάθεις απ' έξω, και γύρνα εδώ όταν συναντάς κάποια.

## Υπολογιστές και Linux

| Λέξη | Τι σημαίνει |
|---|---|
| **Linux** | Λειτουργικό σύστημα, όπως τα Windows. Το mini PC έχει Ubuntu και το RPi Raspberry Pi OS (Debian) |
| **Terminal** | Παράθυρο όπου δίνουμε εντολές γράφοντας, αντί να πατάμε κουμπιά |
| **root** | Ο παντοδύναμος χρήστης του Linux |
| **sudo** | «Κάνε αυτή την εντολή ως root». Ζητάει τον δικό σου κωδικό |
| **Πακέτο** (`.deb`) | Ένα πρόγραμμα έτοιμο για εγκατάσταση σε Ubuntu και Debian |
| **Script** (`.sh`) | Αρχείο με πολλές εντολές που τρέχουν στη σειρά |
| **Υπηρεσία** (service) | Πρόγραμμα που τρέχει στο παρασκήνιο και ξεκινά μόνο του όταν ανοίγει ο υπολογιστής |
| **systemd** | Το κομμάτι του Linux που ξεκινά και επιβλέπει τις υπηρεσίες |
| **amd64 και arm64** | Δύο οικογένειες επεξεργαστών. Το mini PC (Intel) είναι amd64, το RPi είναι arm64. Ένα πρόγραμμα για τη μία δεν τρέχει στην άλλη |
| **cgroups** | Μηχανισμός του Linux που μετρά και περιορίζει μνήμη και επεξεργαστή. Το K3s τον χρειάζεται |

## Δίκτυο

| Λέξη | Τι σημαίνει |
|---|---|
| **IP** | Η διεύθυνση ενός μηχανήματος στο δίκτυο, π.χ. `192.168.1.11` |
| **Σταθερή IP** | Διεύθυνση που δεν αλλάζει. Χωρίς αυτήν ο worker θα έχανε τον master |
| **Router** | Η συσκευή που ενώνει τα μηχανήματα μεταξύ τους |
| **LAN και WAN** | LAN είναι το δικό μας τοπικό δίκτυο. WAN είναι η πλευρά του router προς το internet |
| **hostname** | Το όνομα ενός υπολογιστή, π.χ. `edge-srv1` |
| **Θύρα** (port) | Αριθμημένη «πόρτα» ενός υπολογιστή. Κάθε υπηρεσία ακούει στη δική της: SSH στην 22, K3s στην 6443 |
| **ping** | Μικρό μήνυμα «είσαι εκεί;» προς άλλο μηχάνημα |
| **SSH** | Terminal από απόσταση: γράφεις στο laptop και οι εντολές τρέχουν στο άλλο μηχάνημα |

## Containers και K3s

| Λέξη | Τι σημαίνει |
|---|---|
| **Image** | Πακέτο με μια εφαρμογή και όλα όσα χρειάζεται για να τρέξει. Σαν συνταγή μαζί με τα υλικά |
| **Container** | Ένα image που τρέχει, απομονωμένο από τα υπόλοιπα |
| **Pod** | Η μικρότερη μονάδα που χειρίζεται το Kubernetes. Συνήθως περιέχει ένα container |
| **Kubernetes** | Σύστημα που τρέχει και επιβλέπει containers σε πολλούς υπολογιστές |
| **K3s** | Μια ελαφριά έκδοση του Kubernetes για μικρά μηχανήματα |
| **Node** | Ένας υπολογιστής που ανήκει στο cluster |
| **Master** | Το node που αποφασίζει. Το K3s το λέει `server` και το Kubernetes `control-plane` |
| **Worker** | Το node που εκτελεί. Το K3s το λέει `agent` |
| **kubectl** | Η εντολή με την οποία μιλάμε στο cluster |
| **Token** | Μυστικός κωδικός που χρειάζεται ένα μηχάνημα για να μπει στο cluster |
| **Air-gapped** | Εγκατάσταση σε μηχανήματα χωρίς internet, όπως η δική μας |

# 3. Η αρχιτεκτονική

## Τα μηχανήματα

| | Laptop | Mini PC | Raspberry Pi |
|---|---|---|---|
| Ρόλος | Χειριστήριο | **Master** | **Worker** |
| Μοντέλο | Φορητός με Linux | Intel NUC7i5BNH | Raspberry Pi 3 Model B Rev 1.2 |
| Όνομα | | `edge-srv1` | `edge-ag1` |
| Χρήστης | `mrsilentea` | `issel` | `pi` |
| IP | `192.168.1.100` | `192.168.1.11` | `192.168.1.12` |
| Σύνδεση με το router | Καλώδιο (`enp4s0`) | Καλώδιο (`eno1`) | Wi-Fi (`wlan0`) |
| Επεξεργαστής | amd64 | amd64, 4 threads | arm64, 4 πυρήνες |
| Μνήμη | | 7.6 GB | 954 MB |
| Δίσκος | | SSD 120 GB | microSD 16 GB |
| Λειτουργικό | Ubuntu | Ubuntu 24.04.2 LTS | Raspberry Pi OS Lite (Debian 13) |

Το laptop **δεν ανήκει** στο cluster. Το χρησιμοποιούμε για να δίνουμε εντολές και να μεταφέρουμε αρχεία. Αν κλείσει, το cluster συνεχίζει κανονικά.

## Πώς συνδέονται

%%network Το δίκτυο του εργαστηρίου. Μόνο το laptop έχει internet, από ξεχωριστό Wi-Fi.

Το router δεν είναι συνδεδεμένο στο internet, γιατί η σύνδεσή του στο δίκτυο του εργαστηρίου θέλει έγκριση. Αυτό επηρέασε όλη την εγκατάσταση:

- Τα μηχανήματα δεν μπορούν να κατεβάσουν το K3s. Το κατεβάζει το laptop και τους το δίνει.
- Δεν μπορούν να ρωτήσουν το internet τι ώρα είναι. Τη βάζουμε εμείς.

## Γιατί άλλαξε το σχέδιο

%%roles Ο ρόλος του master πέρασε από το Raspberry Pi στο mini PC.

## Τι τρέχει μέσα σε κάθε μηχάνημα

%%k3s Τα κομμάτια του K3s. Η δεξιά πλευρά θα ξεκινήσει με το κεφάλαιο 14.

| Κομμάτι | Δουλειά |
|---|---|
| **API server** | Δέχεται όλες τις εντολές. Όλοι μιλάνε μέσω αυτού |
| **Scheduler** | Διαλέγει σε ποιο node θα τρέξει κάθε νέο pod |
| **Controllers** | Συγκρίνουν συνεχώς το «τι ζητήθηκε» με το «τι ισχύει» και διορθώνουν τη διαφορά |
| **SQLite** | Μικρή βάση δεδομένων με όλη την κατάσταση του cluster |
| **kubelet** | Υπάρχει σε κάθε node. Παίρνει οδηγίες και φροντίζει να τρέχουν τα pods |
| **containerd** | Το πρόγραμμα που ανοίγει και κλείνει τα containers |
| **flannel** | Το εσωτερικό δίκτυο που ενώνει pods σε διαφορετικά μηχανήματα |

Στο K3s όλα αυτά είναι μέσα σε **ένα μόνο αρχείο**, το `k3s`. Η λέξη `server` ή `agent` στην εγκατάσταση αποφασίζει ποια θα ξεκινήσουν.

## Οι θύρες που χρησιμοποιούνται

| Θύρα | Χρήση |
|---|---|
| 22 TCP | SSH, για να δίνουμε εντολές από απόσταση |
| 6443 TCP | Ο API server. Εδώ συνδέονται ο worker και το `kubectl` |
| 8472 UDP | flannel, η επικοινωνία των pods μεταξύ μηχανημάτων |
| 10250 TCP | kubelet, για μετρήσεις και logs |
| 8000 TCP | Προσωρινά στο laptop, για να μοιράσουμε τα αρχεία |

# 4. Πώς διαβάζεις μια εντολή

## Σε ποιο μηχάνημα είμαι;

Αυτό είναι το πιο συχνό μπέρδεμα. Η γραμμή πριν από τον δρομέα (το **prompt**) το λέει πάντα:

| Prompt | Είσαι στο |
|---|---|
| `mrsilentea@...:~$` | laptop |
| `issel@edge-srv1:~$` | mini PC |
| `pi@edge-ag1:~ $` | Raspberry Pi |

Σε αυτόν τον οδηγό κάθε εντολή έχει ετικέτα με το μηχάνημα όπου τη γράφεις:

@laptop
@minipc
@rpi

Τα γκρι πλαίσια είναι εντολές που γράφεις. Τα σκούρα είναι αυτό που απαντά ο υπολογιστής:

```
hostname
```
```out
edge-srv1
```

## Ανατομία μιας εντολής

```
ping -c 3 192.168.1.12
```

| Κομμάτι | Τι είναι |
|---|---|
| `ping` | Η εντολή: στείλε μηνύματα «είσαι εκεί;» |
| `-c 3` | Επιλογή: πόσα (count). Το `3` είναι η τιμή της και δεν παραλείπεται |
| `192.168.1.12` | Σε ποιον |

## Τα σύμβολα που θα δεις

| Σύμβολο | Σημασία |
|---|---|
| `~` | Ο προσωπικός σου φάκελος, π.χ. `/home/pi` |
| `sudo` | Εκτέλεση ως διαχειριστής |
| `\` στο τέλος γραμμής | Η εντολή συνεχίζεται στην επόμενη γραμμή |
| `#` | Σχόλιο. Ό,τι ακολουθεί αγνοείται |
| <code>&#124;</code> | Δώσε το αποτέλεσμα της αριστερής εντολής στη δεξιά |
| `&&` | Τρέξε τη δεύτερη μόνο αν πέτυχε η πρώτη |
| `>` | Γράψε το αποτέλεσμα σε αρχείο αντί για την οθόνη |
| `$(εντολή)` | Βάλε εδώ το αποτέλεσμα αυτής της εντολής |
| `ΟΝΟΜΑ=τιμή` και `"$ΟΝΟΜΑ"` | Αποθήκευση μιας τιμής και χρήση της |

## Χρήσιμες συνήθειες

- **`Tab`**: συμπληρώνει μόνο του ονόματα αρχείων. Αν δεν συμπληρώσει, το αρχείο δεν είναι εκεί.
- **Βελάκι πάνω**: φέρνει την προηγούμενη εντολή.
- **`Ctrl+C`**: σταματάει μια εντολή που τρέχει.
- **Κωδικός στο `sudo`**: όσο τον γράφεις δεν εμφανίζεται τίποτα, ούτε αστεράκια. Είναι φυσιολογικό.
- **Καμία απάντηση συνήθως σημαίνει επιτυχία**. Εντολές όπως `cp` και `mkdir` μιλάνε μόνο όταν αποτύχουν.

# 5. Το λειτουργικό του Raspberry Pi

Έγινε στις 15 Δεκεμβρίου και καταγράφεται αναλυτικά στα τρία PDF εκείνης της ημέρας. Εδώ είναι τα βασικά, για να στέκει μόνος του ο οδηγός.

## Εγγραφή στην κάρτα

Το RPi δεν έχει δίσκο: ξεκινά από μια κάρτα microSD. Γράψαμε πάνω της ολόκληρο το Raspberry Pi OS Lite 64-bit. Το «Lite» δεν έχει γραφικό περιβάλλον, άρα αφήνει περισσότερη μνήμη.

@laptop Πρώτα βρίσκουμε ποια συσκευή είναι η κάρτα:

```
lsblk -o NAME,SIZE,TRAN,MODEL,MOUNTPOINTS
```

@laptop Μετά αποσυνδέουμε τα partitions της και γράφουμε:

```
udisksctl unmount -b /dev/sda1
udisksctl unmount -b /dev/sda2
set -o pipefail
xz -dc ~/Downloads/2026-12-15-raspios-trixie-arm64-lite.img.xz | sudo dd of=/dev/sda bs=4M iflag=fullblock conv=fsync status=progress && echo FLASH_OK
```

!!! danger "Προσοχή"
    Το `dd` σβήνει ολόκληρη τη συσκευή χωρίς να ρωτήσει. Το `/dev/sda` ήταν η κάρτα **τότε**. Σε άλλη στιγμή ή σε άλλον υπολογιστή μπορεί να είναι ο δίσκος σου, γι' αυτό ελέγχεις πάντα πρώτα με `lsblk`.

## Οι ρυθμίσεις της πρώτης εκκίνησης

Στην κάρτα υπάρχουν αρχεία που διαβάζει το RPi όταν ξεκινά:

| Αρχείο | Τι ορίσαμε |
|---|---|
| `user-data` | Όνομα υπολογιστή, χρήστης `pi`, δημόσιο κλειδί SSH, ζώνη ώρας |
| `network-config` | Όνομα και κωδικός του Wi-Fi |
| `cmdline.txt` | `cgroup_memory=1 cgroup_enable=memory`, που χρειάζεται το K3s |
| `config.txt` | `gpu_mem=16` για λιγότερη μνήμη στα γραφικά και `dtoverlay=disable-bt` για κλειστό Bluetooth |

Το πρόγραμμα **cloud-init** εφαρμόζει το `user-data` και το `network-config` στην πρώτη εκκίνηση.

## Σύνδεση με κλειδί SSH

%%keys Πώς δουλεύει η είσοδος χωρίς κωδικό.

@laptop Δημιουργία του ζευγαριού κλειδιών, μία φορά:

```
ssh-keygen -t ed25519
```

@laptop Σύνδεση στο RPi. Από εδώ και πέρα ό,τι γράφεις τρέχει εκεί. Βγαίνεις με `exit`:

```
ssh pi@192.168.1.12
```

Στις 15/12 η διεύθυνση ήταν ακόμα `192.168.1.11`. Το επόμενο κεφάλαιο εξηγεί γιατί άλλαξε.

# 6. Το RPi αλλάζει ρόλο

Η κάρτα είχε στηθεί ως **master**, με όνομα `edge-srv1` και IP `.11`. Αφού master έγινε το mini PC, το RPi έπρεπε να γίνει worker.

!!! idea "Το βασικό που μάθαμε"
    Ο ρόλος **δεν** ρυθμίζεται στο λειτουργικό. Τον αποφασίζει η εντολή εγκατάστασης του K3s. Στο RPi αλλάξαμε μόνο όνομα και IP, για να είναι μοναδικά και να μη μας μπερδεύουν.

## Οι αλλαγές

@rpi Σταματάμε το cloud-init, που θα μπορούσε να ξαναγράψει το παλιό όνομα:

```
sudo touch /etc/cloud/cloud-init.disabled
```

Το `touch` φτιάχνει ένα άδειο αρχείο. Και μόνο που υπάρχει, το cloud-init δεν ξεκινά ξανά.

@rpi Νέο όνομα:

```
sudo hostnamectl set-hostname edge-ag1
sudo sed -i 's/edge-srv1/edge-ag1/g' /etc/hosts
```

- `hostnamectl set-hostname`: αλλάζει το όνομα του υπολογιστή.
- `sed -i 's/παλιό/νέο/g' αρχείο`: βρίσκει και αντικαθιστά κείμενο μέσα σε αρχείο. Το `/etc/hosts` είναι ένας μικρός κατάλογος με ονόματα και διευθύνσεις.

@rpi Νέα σταθερή IP και επανεκκίνηση:

```
sudo nmcli connection modify router-wifi ipv4.addresses 192.168.1.12/24
sudo reboot
```

- `nmcli`: η εντολή που ρυθμίζει το δίκτυο.
- `router-wifi`: το όνομα της σύνδεσης Wi-Fi που είχαμε φτιάξει.
- `/24`: όλα τα μηχανήματα `192.168.1.x` είναι στο ίδιο δίκτυο.

## Γιατί άλλαξε και η IP

Δεν ήταν υποχρεωτικό. Κάθε μηχάνημα χρειάζεται απλώς δική του IP που να μην αλλάζει. Κρατήσαμε όμως το αρχικό σχέδιο, όπου `.11` είναι ο master και `.12` ο πρώτος worker.

## Ο έλεγχος μετά την επανεκκίνηση

@rpi

```
hostname
ip -br -4 addr
uname -m
cat /sys/fs/cgroup/cgroup.controllers
free -h
df -h /
vcgencmd get_throttled
```

| Εντολή | Τι δείχνει | Αποτέλεσμα |
|---|---|---|
| `hostname` | Όνομα | `edge-ag1` |
| `ip -br -4 addr` | Διευθύνσεις IP | `wlan0 UP 192.168.1.12/24` |
| `uname -m` | Αρχιτεκτονική | `aarch64`, δηλαδή arm64 |
| `cat .../cgroup.controllers` | Διαθέσιμα cgroups | `cpuset cpu io memory pids` |
| `free -h` | Μνήμη | 817 MB διαθέσιμα από 954 |
| `df -h /` | Χώρος στην κάρτα | 11 GB ελεύθερα |
| `vcgencmd get_throttled` | Προβλήματα τροφοδοσίας | `throttled=0x0`, κανένα |

Την προηγούμενη μέρα το τελευταίο είχε δείξει `0x50000`, δηλαδή πτώσεις τάσης. Αν εμφανιστεί ξανά, χρειάζεται καλύτερο τροφοδοτικό ή καλώδιο.

!!! problem "Ο έλεγχος έδειξε δύο προβλήματα"
    Δεν υπήρχε internet μέσω του router και η ώρα του RPi ήταν περίπου 29 ώρες πίσω. Λύθηκαν στα κεφάλαια 9 και 10.

# 7. Πρόσβαση στο mini PC

Το mini PC είχε ήδη Ubuntu 24.04.2 και έμπαινε στην επιφάνεια εργασίας χωρίς να ρωτά κωδικό. Για το `sudo` όμως τον χρειαζόμασταν, και δεν τον ξέραμε.

## Νέος κωδικός από το recovery mode

Το **recovery mode** είναι μια ειδική εκκίνηση του Ubuntu για επισκευές. Εκεί είσαι ήδη root, οπότε μπορείς να ορίσεις νέο κωδικό χωρίς να χαθούν αρχεία.

!!! danger "Μόνο με άδεια"
    Αυτό γίνεται σε δικό σου μηχάνημα ή με την έγκριση του υπευθύνου. Όποιος χρησιμοποιεί τον ίδιο λογαριασμό πρέπει να μάθει ότι άλλαξε ο κωδικός.

Για να φτάσεις εκεί χρειάζεσαι το μενού εκκίνησης **GRUB**. Υπάρχουν τρεις τρόποι:

1. `Esc` μία φορά το δευτερόλεπτο, μόλις φύγει το λογότυπο του κατασκευαστή.
2. `Shift` πατημένο συνεχώς κατά την εκκίνηση.
3. Αν δεν πιάσει κανένα: σβήσιμο από το κουμπί όσο φορτώνει το Ubuntu. Στην επόμενη εκκίνηση το μενού συνήθως βγαίνει μόνο του. Έχει μικρό κίνδυνο για τα αρχεία, οπότε το αφήνεις για το τέλος.

Σε εμάς το `Esc` δεν έπιασε με την πρώτη, αλλά τελικά μπήκαμε.

Στο μενού: **Advanced options for Ubuntu** → γραμμή με **(recovery mode)** → **root**. Το `root` είναι επιλογή του μενού, δεν το γράφεις ως εντολή.

@recovery Όταν η γραμμή τελειώνει σε `#`:

```
mount -o remount,rw /
ls /home
passwd issel
groups issel
sync
reboot -f
```

| Εντολή | Τι κάνει |
|---|---|
| `mount -o remount,rw /` | Επιτρέπει την εγγραφή στον δίσκο (`rw` = read, write) |
| `ls /home` | Δείχνει τους φακέλους των χρηστών, άρα και το όνομά τους: `issel` |
| `passwd issel` | Ορίζει νέο κωδικό σε χρήστη που **υπάρχει ήδη**. Δεν φτιάχνει νέο χρήστη |
| `groups issel` | Δείχνει τις ομάδες του. Υπήρχε η `sudo`, άρα έχει δικαιώματα διαχειριστή |
| `sync` | Γράφει στον δίσκο ό,τι εκκρεμεί |
| `reboot -f` | Άμεση επανεκκίνηση |

## Κάνει το mini PC για master;

@minipc

```
sudo whoami
cat /sys/class/dmi/id/product_name; uname -m; nproc
free -h
df -h /
lsblk -e7 -o NAME,SIZE,TYPE,FSTYPE,MOUNTPOINTS,MODEL
ip -br addr
```

<figure><img src="nuc-hw.jpg"><figcaption>Η πραγματική οθόνη του mini PC. Το sudo δουλεύει, και το δίκτυο είναι ακόμα DOWN.</figcaption></figure>

| Χρειάζεται | Έχει | |
|---|---|---|
| 2 πυρήνες ή περισσότερους | 4 threads | Επαρκεί |
| 2 GB μνήμη ή περισσότερη | 7.6 GB, 6.5 διαθέσιμα | Επαρκεί |
| Περίπου 20 GB ελεύθερα | 94 GB σε SSD | Επαρκεί |

Το `sudo vgs` που φαίνεται στην εικόνα ψάχνει για LVM, έναν τρόπο οργάνωσης δίσκων. Το `command not found` σημαίνει απλώς ότι δεν χρησιμοποιείται.

# 8. Το mini PC μπαίνει στο δίκτυο

## Καλώδιο

Συνδέσαμε ένα καλώδιο από το mini PC σε θύρα **LAN** του router. Για τον master προτιμάμε καλώδιο από Wi-Fi, γιατί είναι πιο σταθερό.

@minipc

```
ip -br addr show eno1
ping -c 3 192.168.1.12
```

Το `eno1` είναι η θύρα Ethernet. Πήρε αυτόματα την `192.168.1.101`, και το RPi απάντησε.

!!! problem "Το ping που δεν δούλευε"
    Είχε γραφτεί `ping -c 192.168.1.12`, χωρίς το `3`. Η επιλογή `-c` θέλει αριθμό, οπότε το ping πήρε τη διεύθυνση ως πλήθος. Το δίκτυο ήταν εντάξει.

## Σταθερή IP και όνομα

Η `.101` δόθηκε αυτόματα και θα μπορούσε να αλλάξει. Ο master πρέπει να έχει πάντα την ίδια.

@minipc

```
CON=$(nmcli -g GENERAL.CONNECTION device show eno1)
echo "$CON"
sudo nmcli connection modify "$CON" ipv4.method manual ipv4.addresses 192.168.1.11/24 ipv4.gateway 192.168.1.1 ipv4.dns 192.168.1.1
sudo hostnamectl set-hostname edge-srv1
sudo sed -i 's/issel-NUC7i5BNH/edge-srv1/g' /etc/hosts
sudo reboot
```

| Κομμάτι | Τι κάνει |
|---|---|
| `CON=$(...)` | Βρίσκει πώς λέγεται η σύνδεση του καλωδίου και το κρατά στη μεταβλητή `CON` |
| `ipv4.method manual` | Σταθερές ρυθμίσεις, όχι αυτόματες από το router |
| `ipv4.addresses` | Η νέα διεύθυνση |
| `ipv4.gateway` | Το router, η έξοδος προς άλλα δίκτυα |
| `ipv4.dns` | Ποιον ρωτά για να μεταφράζει ονόματα σε διευθύνσεις |

## Μιλάνε όλοι μεταξύ τους;

Ναι: router, mini PC και RPi απάντησαν `3 received, 0% packet loss`. Το RPi έβλεπε κι αυτό το mini PC.

@laptop

```
ping -c 3 192.168.1.1
ping -c 3 192.168.1.11
ping -c 3 192.168.1.12
```

# 9. Τα αρχεία του K3s χωρίς internet

Κανονικά το K3s μπαίνει με μία γραμμή που τα κατεβάζει όλα:

```
curl -sfL https://get.k3s.io | sh -
```

Εμείς δεν μπορούσαμε, γιατί τα μηχανήματα δεν έχουν internet. Κάναμε **air-gapped** εγκατάσταση: το laptop κατέβασε τα αρχεία και τα έδωσε στα άλλα δύο.

%%files Η διαδρομή των αρχείων.

## Τι κατεβάσαμε

| Αρχείο | Μέγεθος | Τι είναι |
|---|---|---|
| `k3s` | 76 MB | Το πρόγραμμα για amd64 (mini PC) |
| `k3s-arm64` | 69 MB | Το ίδιο πρόγραμμα για arm64 (RPi) |
| `k3s-airgap-images-amd64.tar.zst` | 174 MB | Τα βασικά images, για το mini PC |
| `k3s-airgap-images-arm64.tar.zst` | 160 MB | Τα ίδια images, για το RPi |
| `install.sh` | 38 KB | Το επίσημο script εγκατάστασης, ίδιο παντού |
| `sha256sum-….txt` | | Οι επίσημοι κωδικοί ελέγχου |

Οι φάκελοι `master` και `worker` διαφέρουν λόγω **επεξεργαστή**, όχι λόγω ρόλου. Αν ο worker ήταν Intel, θα έπαιρνε τα ίδια αρχεία με τον master.

## Η λήψη

@laptop

```
mkdir -p ~/Desktop/k3s-offline/master ~/Desktop/k3s-offline/worker
cd ~/Desktop/k3s-offline
B='https://github.com/k3s-io/k3s/releases/download/v1.36.7%2Bk3s1'

curl -fL -o master/k3s $B/k3s
curl -fL -o master/k3s-airgap-images-amd64.tar.zst $B/k3s-airgap-images-amd64.tar.zst
curl -fL -o master/sha256sum-amd64.txt $B/sha256sum-amd64.txt

curl -fL -o worker/k3s-arm64 $B/k3s-arm64
curl -fL -o worker/k3s-airgap-images-arm64.tar.zst $B/k3s-airgap-images-arm64.tar.zst
curl -fL -o worker/sha256sum-arm64.txt $B/sha256sum-arm64.txt

curl -fL -o install.sh https://get.k3s.io
cp install.sh master/
cp install.sh worker/
```

- `curl -o αρχείο διεύθυνση`: κατεβάζει και αποθηκεύει με αυτό το όνομα.
- `-f`: αν ο server απαντήσει με λάθος, απότυχε αντί να σώσεις τη σελίδα λάθους.
- `-L`: ακολούθησε ανακατευθύνσεις.
- `%2B`: έτσι γράφεται το `+` μέσα σε διεύθυνση.

Και στα δύο μηχανήματα μπαίνει η **ίδια έκδοση**, `v1.36.7+k3s1`.

## Ο έλεγχος SHA-256

Το SHA-256 είναι το «δακτυλικό αποτύπωμα» ενός αρχείου. Αν αλλάξει έστω κι ένα bit, βγαίνει εντελώς διαφορετικό. Έτσι ξέρουμε ότι τα αρχεία ήρθαν ολόκληρα και είναι τα επίσημα.

@laptop

```
cd ~/Desktop/k3s-offline/master && sha256sum -c --ignore-missing sha256sum-amd64.txt
cd ~/Desktop/k3s-offline/worker && sha256sum -c --ignore-missing sha256sum-arm64.txt
```
```out
k3s-airgap-images-amd64.tar.zst: OK
k3s: OK
k3s-airgap-images-arm64.tar.zst: OK
k3s-arm64: OK
```

## Προς το mini PC: HTTP

Το mini PC δεν είχε ακόμα SSH, οπότε το laptop έγινε για λίγο μια μικρή ιστοσελίδα με αρχεία.

@laptop Άφησέ το ανοιχτό όσο κατεβάζει το άλλο μηχάνημα, και κλείσ' το με `Ctrl+C`:

```
cd ~/Desktop/k3s-offline
python3 -m http.server 8000 --bind 192.168.1.100
```

Το `--bind` το κάνει διαθέσιμο μόνο στο δίκτυο του router και όχι στο Wi-Fi του πανεπιστημίου.

@minipc

```
mkdir -p ~/k3s
cd ~/k3s
wget http://192.168.1.100:8000/master/k3s
wget http://192.168.1.100:8000/master/k3s-airgap-images-amd64.tar.zst
wget http://192.168.1.100:8000/master/install.sh
wget http://192.168.1.100:8000/master/sha256sum-amd64.txt
sha256sum -c --ignore-missing sha256sum-amd64.txt
```

## Προς το RPi: scp

Το RPi έχει SSH, άρα χρησιμοποιήσαμε το `scp`, που αντιγράφει αρχεία μέσω SSH.

@laptop

```
ssh pi@192.168.1.12 'mkdir -p ~/k3s'
cd ~/Desktop/k3s-offline/worker
scp k3s-arm64 k3s-airgap-images-arm64.tar.zst install.sh sha256sum-arm64.txt pi@192.168.1.12:k3s/
ssh pi@192.168.1.12 'cd ~/k3s && sha256sum -c --ignore-missing sha256sum-arm64.txt'
```

Όταν γράφεις `ssh χρήστης@IP 'εντολή'`, η εντολή τρέχει εκεί και επιστρέφεις αμέσως στο laptop.

# 10. Η ώρα

## Γιατί έχει σημασία

Ο master και ο worker μιλάνε κρυπτογραφημένα, με **πιστοποιητικά**. Κάθε πιστοποιητικό γράφει από πότε ισχύει. Αν ο worker νομίζει ότι είναι ακόμα χθες, το πιστοποιητικό του φαίνεται «όχι ακόμα έγκυρο» και αρνείται τη σύνδεση.

| Μηχάνημα | Πρόβλημα | Αιτία |
|---|---|---|
| RPi | Περίπου 29 ώρες πίσω | Δεν έχει ρολόι με μπαταρία. Παίρνει ώρα μόνο από το internet |
| Mini PC | Περίπου 3 ώρες μπροστά | Λάθος ρολόι και κανένα internet για να διορθωθεί |

## Διόρθωση στο mini PC

@minipc Βάλε την ώρα που δείχνει εκείνη τη στιγμή το laptop:

```
sudo timedatectl set-timezone Europe/Athens
sudo timedatectl set-ntp false
sudo timedatectl set-time "2026-12-16 14:25:00"
timedatectl
```

Το `set-ntp false` κλείνει τον αυτόματο συγχρονισμό, αλλιώς δεν σε αφήνει να βάλεις ώρα με το χέρι.

## Διόρθωση στο RPi

@laptop

```
ssh pi@192.168.1.12 "sudo date -s @$(date +%s)"
date; ssh pi@192.168.1.12 date
```

Το `$(date +%s)` είναι η τωρινή ώρα του laptop, μετρημένη σε δευτερόλεπτα από το 1970. Μπαίνει στην εντολή πριν αυτή σταλεί, άρα το RPi παίρνει την ώρα του laptop.

Οι δύο ώρες εμφανίζονταν ως `14:30` και `02:30 PM`. Είναι η ίδια ώρα, σε 24ωρη και 12ωρη μορφή.

!!! problem "Θα χρειαστεί ξανά"
    Όσο δεν υπάρχει internet, το RPi μένει πίσω κάθε φορά που κλείνει. Η πρώτη από τις δύο εντολές τρέχει **μετά από κάθε άνοιγμά του**.

# 11. Η εγκατάσταση του master

Ξεκινήσαμε με το χέρι και την ολοκληρώσαμε με ένα script, το `setup.sh`. Εδώ είναι πρώτα τα βήματα ένα ένα, για να φαίνεται τι γίνεται πραγματικά.

## Βήμα 1: τα αρχεία στη θέση τους

@minipc

```
cd ~/k3s
sudo install -m 755 k3s /usr/local/bin/k3s
sudo mkdir -p /var/lib/rancher/k3s/agent/images
sudo cp k3s-airgap-images-amd64.tar.zst /var/lib/rancher/k3s/agent/images/
```

| Εντολή | Τι κάνει |
|---|---|
| `install -m 755` | Αντιγράφει το πρόγραμμα και του δίνει δικαίωμα εκτέλεσης. Παρά το όνομά της, δεν «εγκαθιστά» κάτι |
| `/usr/local/bin` | Εκεί ψάχνει το Linux για εντολές, οπότε το `k3s` δουλεύει από παντού |
| `mkdir -p` | Φτιάχνει τον φάκελο, μαζί με όσους λείπουν πριν από αυτόν |
| `.../agent/images/` | Εδώ το K3s ψάχνει για έτοιμα images πριν ζητήσει κάτι από το internet |

<figure><img src="nuc-cp.jpg"><figcaption>Το cp δεν βρήκε το αρχείο, γιατί δεν ήταν στον φάκελο ~/k3s.</figcaption></figure>

!!! problem "No such file or directory"
    Το αρχείο είχε κατέβει σε άλλο σημείο από αυτό όπου το έψαχνε η εντολή. Το μήνυμα σημαίνει σχεδόν πάντα λάθος φάκελο ή λάθος όνομα. Με `pwd` βλέπεις πού είσαι και με `ls` τι υπάρχει εκεί. Σε αυτό το σημείο περάσαμε στο script, που ξαναπήρε όλα τα αρχεία από την αρχή.

## Βήμα 2: η εντολή που το κάνει master

@minipc

```
sudo INSTALL_K3S_SKIP_DOWNLOAD=true sh install.sh server \
  --node-ip 192.168.1.11 \
  --flannel-iface eno1 \
  --tls-san 192.168.1.11 \
  --tls-san 192.168.1.10 \
  --write-kubeconfig-mode 644 \
  --disable traefik
```

| Κομμάτι | Σημαίνει |
|---|---|
| `INSTALL_K3S_SKIP_DOWNLOAD=true` | Μην κατεβάσεις τίποτα, τα έχουμε |
| **`server`** | **Γίνε master** |
| `--node-ip` | Η IP αυτού του μηχανήματος |
| `--flannel-iface eno1` | Η επικοινωνία του cluster περνά από το καλώδιο |
| `--tls-san` | Διευθύνσεις που θα ισχύουν στο πιστοποιητικό. Η `.10` κρατιέται για μελλοντική χρήση |
| `--write-kubeconfig-mode 644` | Το `kubectl` δουλεύει χωρίς `sudo` |
| `--disable traefik` | Χωρίς το Traefik, που κατευθύνει αιτήσεις web. Δεν το χρειαζόμαστε ακόμα |

## Πώς έγινε τελικά: το setup.sh

Το `setup.sh` το έγραψε ο Claude για αυτό το mini PC, και το τρέξαμε εμείς με `sudo`. Κάνει τα παραπάνω μαζί με ελέγχους, και βάζει SSH για να χειριζόμαστε το mini PC από το laptop. Ολόκληρο υπάρχει στο κεφάλαιο 17.

@minipc Με το `http.server` ανοιχτό στο laptop:

```
wget http://192.168.1.100:8000/master/setup.sh -O ~/setup.sh
sudo bash ~/setup.sh
```

Σε πέντε βήματα:

1. **Ελέγχει** ότι τρέχει στο σωστό μηχάνημα, με σωστή IP και χωρίς υπάρχον K3s.
2. **Κατεβάζει** τα αρχεία από το laptop και συγκρίνει τους κωδικούς SHA-256.
3. **Εγκαθιστά SSH** που δέχεται μόνο το κλειδί του laptop, όχι κωδικό.
4. **Εγκαθιστά το K3s** ως master, με την εντολή του βήματος 2.
5. **Αφήνει αντίγραφο του token** σε αρχείο που διαβάζει ο `issel`.

## Δουλεύει;

@minipc

```
systemctl is-active k3s
kubectl get nodes
kubectl get pods -A
```
```out
active

NAME        STATUS   ROLES           AGE   VERSION
edge-srv1   Ready    control-plane   32m   v1.36.7+k3s1

NAMESPACE     NAME                                      READY   STATUS    RESTARTS   AGE
kube-system   coredns-967bdb7cf-w4nnf                   1/1     Running   0          32m
kube-system   local-path-provisioner-5598c9cb4c-llptz   1/1     Running   0          32m
kube-system   metrics-server-5cf8b8b795-kdn9t           1/1     Running   0          32m
```

**Ναι.** Αυτή είναι η πραγματική έξοδος στις 15:24. Το `Ready` σημαίνει ότι ο master είναι υγιής. Τα τρία pods είναι βοηθητικά του K3s:

| Pod | Δουλειά |
|---|---|
| `coredns` | Τηλεφωνικός κατάλογος: βρίσκει εφαρμογές με το όνομά τους |
| `local-path-provisioner` | Δίνει χώρο στον δίσκο σε εφαρμογές που τον ζητούν |
| `metrics-server` | Μετρά επεξεργαστή και μνήμη |

# 12. Η προετοιμασία του worker

Τα ίδια βήματα, αυτή τη φορά με το χέρι στο RPi.

@laptop Σύνδεση:

```
ssh pi@192.168.1.12
```

@rpi

```
cd ~/k3s
sudo install -m 755 k3s-arm64 /usr/local/bin/k3s
sudo mkdir -p /var/lib/rancher/k3s/agent/images
sudo cp k3s-airgap-images-arm64.tar.zst /var/lib/rancher/k3s/agent/images/
k3s --version
sudo ls -lh /var/lib/rancher/k3s/agent/images/
```

Το αρχείο λέγεται `k3s-arm64`, αλλά το αποθηκεύουμε ως `k3s`, γιατί με αυτό το όνομα το ψάχνει το `install.sh`. Η έκδοση βγήκε `v1.36.7+k3s1`, ίδια με του master.

Ως εδώ απλώς μπήκαν αρχεία στη θέση τους. Δεν τρέχει ακόμα τίποτα.

# 13. Το token

Ο master δεν δέχεται όποιον να 'ναι. Όταν εγκαταστάθηκε, έφτιαξε ένα **token**, και μόνο όποιος το έχει μπαίνει στο cluster.

%%token Η διαδρομή του token και η ένταξη του worker.

## Η αλλαγή κλειδιού στην .11

Το laptop θυμάται το «αποτύπωμα» κάθε μηχανήματος όπου συνδέεται. Η `.11` ήταν παλιά του RPi και τώρα είναι του mini PC, οπότε το SSH θα προειδοποιούσε ότι κάτι άλλαξε.

@laptop Ξεχνάμε το παλιό και συνδεόμαστε στο νέο:

```
ssh-keygen -R 192.168.1.11
ssh issel@192.168.1.11 hostname
```

Στην πρώτη σύνδεση το SSH δείχνει το αποτύπωμα και ρωτά αν το εμπιστεύεσαι. Πριν γράψεις `yes`, το συγκρίνεις με αυτό που έδειξε στο τέλος του το `setup.sh`, στην οθόνη του mini PC.

## Η μεταφορά, χωρίς να εμφανιστεί

@laptop

```
ssh issel@192.168.1.11 'cat ~/.k3s-join-token' | ssh pi@192.168.1.12 'umask 077; cat > ~/.k3s-join-token'
ssh pi@192.168.1.12 'wc -c ~/.k3s-join-token'
```
```out
109 /home/pi/.k3s-join-token
```

1. Το πρώτο `ssh` διαβάζει το token από τον master.
2. Το `|` το δίνει κατευθείαν στο δεύτερο, χωρίς να φανεί στην οθόνη.
3. Το δεύτερο `ssh` το γράφει σε αρχείο στο RPi. Με το `umask 077` το διαβάζει μόνο ο `pi`.
4. Το `wc -c` μετρά χαρακτήρες. Οι 109 δείχνουν ότι έφτασε ολόκληρο, χωρίς να το εμφανίσουμε.

# 14. Η εγκατάσταση του worker

!!! problem "Εδώ σταματήσαμε"
    Αυτό το κεφάλαιο **δεν έχει εκτελεστεί ακόμα**. Οι έξοδοι που φαίνονται είναι οι αναμενόμενες, όχι πραγματικές.

## Πριν ξεκινήσεις

1. Άνοιξε router, mini PC και RPi. Ο master ξεκινά μόνος του.
2. Αν είχε κλείσει το RPi, διόρθωσε την ώρα του:

@laptop

```
ssh pi@192.168.1.12 "sudo date -s @$(date +%s)"
ssh pi@192.168.1.12
```

## Βήμα 1: οι ρυθμίσεις

@rpi

```
cd ~/k3s
export INSTALL_K3S_SKIP_DOWNLOAD=true
export K3S_URL="https://192.168.1.11:6443"
export K3S_TOKEN="$(cat ~/.k3s-join-token)"
```

Το `export` φτιάχνει μια **μεταβλητή**, δηλαδή ένα όνομα με τιμή, και την κάνει ορατή στα προγράμματα που θα τρέξεις μετά. Είναι σαν να αφήνεις τρία σημειώματα για το `install.sh`:

| Σημείωμα | Λέει |
|---|---|
| `INSTALL_K3S_SKIP_DOWNLOAD` | Μην κατεβάσεις τίποτα |
| `K3S_URL` | Ο master είναι εκεί, στη θύρα 6443 |
| `K3S_TOKEN` | Αυτό είναι το κλειδί για να με δεχτεί |

Χάνονται αν κλείσεις το παράθυρο. Τότε απλώς τα ξαναγράφεις.

@rpi Έλεγχος, χωρίς να εμφανιστεί το token:

```
echo "$K3S_URL"
echo "${#K3S_TOKEN}"
```

Το `${#...}` δείχνει το μήκος και όχι το περιεχόμενο. Πρέπει να βγει `108`, γιατί το 109 μετρούσε και την αλλαγή γραμμής.

<div class="pb"></div>

## Βήμα 2: η εντολή που το κάνει worker

@rpi **Χωρίς** `sudo` μπροστά:

```
sh install.sh agent --node-ip 192.168.1.12 --flannel-iface wlan0
```

%%install Από τις ρυθμίσεις στην υπηρεσία που τρέχει.

- **`agent`**: γίνε worker. Στον master έγραφε `server`.
- `--flannel-iface wlan0`: το RPi μιλά μέσω Wi-Fi.
- Το script ζητά μόνο του `sudo` όπου χρειάζεται. Αν το βάλεις εσύ μπροστά, χάνονται τα `export`.

Στο `Starting k3s-agent` μπορεί να μείνει 1 με 2 λεπτά, όσο φορτώνει τα images.

## Βήμα 3: έλεγχος

@rpi

```
systemctl is-active k3s-agent
```

@minipc

```
kubectl get nodes
```
```out
NAME        STATUS   ROLES           AGE   VERSION
edge-ag1    Ready    <none>          1m    v1.36.7+k3s1
edge-srv1   Ready    control-plane   ...   v1.36.7+k3s1
```

Δύο nodes σε `Ready` σημαίνουν ότι **έχουμε cluster**. Το RPi μπορεί να δείξει `NotReady` για το πρώτο λεπτό.

## Βήμα 4: ετικέτες και καθάρισμα

@minipc Η ετικέτα «worker» είναι μόνο για να τη βλέπουμε στη λίστα:

```
kubectl label node edge-ag1 node-role.kubernetes.io/worker=worker
kubectl label node edge-ag1 edge.lab/board=rpi3b
kubectl label node edge-srv1 edge.lab/board=nuc
```

@laptop Σβήνουμε τα αντίγραφα του token, **αφού** φανεί `Ready` το RPi:

```
ssh issel@192.168.1.11 'rm ~/.k3s-join-token'
ssh pi@192.168.1.12 'rm ~/.k3s-join-token'
```

Το πρωτότυπο μένει στον master, για μελλοντικούς workers.

# 15. Η πρώτη εφαρμογή

!!! note "Επόμενο βήμα"
    Κι αυτό μένει να δοκιμαστεί, αφού μπει ο worker.

Οι περισσότερες εφαρμογές κατεβάζουν το image τους από το internet. Το **busybox**, ένα πολύ μικρό σετ εργαλείων, υπάρχει ήδη στα offline αρχεία και των δύο μηχανημάτων, οπότε κάνει για πρώτη δοκιμή.

@minipc Ένα pod που τρέχει στο RPi και γράφει κάθε 5 δευτερόλεπτα:

```
kubectl apply -f - <<'EOF'
apiVersion: v1
kind: Pod
metadata:
  name: hello
spec:
  nodeSelector:
    kubernetes.io/hostname: edge-ag1
  containers:
    - name: hello
      image: rancher/mirrored-library-busybox:1.38.0
      command: ["sh", "-c", "while true; do echo Γεια από το $NODE; sleep 5; done"]
      env:
        - name: NODE
          valueFrom: { fieldRef: { fieldPath: spec.nodeName } }
      resources:
        requests: { cpu: 10m, memory: 8Mi }
        limits: { cpu: 100m, memory: 32Mi }
EOF
```

@minipc Πού τρέχει και τι γράφει:

```
kubectl get pod hello -o wide
kubectl logs hello
kubectl delete pod hello
```

| Κομμάτι | Σημαίνει |
|---|---|
| `kind: Pod` | Θέλω ένα pod |
| `nodeSelector` | Να τρέξει σε αυτό το node. Χωρίς αυτό διαλέγει ο scheduler |
| `image` | Ποιο πακέτο. Πρέπει να ταιριάζει με τον επεξεργαστή του node |
| `resources` | Πόσο επεξεργαστή και μνήμη επιτρέπεται. Απαραίτητο με 1 GB RAM |
| `kubectl logs` | Δείχνει τι έγραψε η εφαρμογή |

Μετά από αυτό ακολουθεί το ενδιαφέρον κομμάτι του project: η μετακίνηση εφαρμογών από node σε node και η συμπεριφορά όταν ένα node χαθεί.

# 16. Μέσα στο install.sh

Το `install.sh` **δεν το γράψαμε εμείς**. Είναι το επίσημο script του K3s, 1218 γραμμές, από το `https://get.k3s.io`. Πάνω ορίζει συναρτήσεις, και στο τέλος τις καλεί με τη σειρά:

```
{
    verify_system
    setup_env "$@"
    download_and_verify
    setup_selinux
    create_symlinks
    create_killall
    create_uninstall
    systemd_disable
    create_env_file
    create_service_file
    service_enable_and_start
}
```

| Συνάρτηση | Με απλά λόγια |
|---|---|
| `verify_system` | Έχει το μηχάνημα systemd ή openrc, για να τρέξει υπηρεσίες; |
| `setup_env` | Διαβάζει τις ρυθμίσεις: server ή agent; |
| `download_and_verify` | Κατεβάζει το K3s. Εμείς το παραλείπουμε |
| `setup_selinux` | Αφορά άλλες διανομές Linux |
| `create_symlinks` | Φτιάχνει εντολές όπως `kubectl`, που δείχνουν στο `k3s` |
| `create_killall`, `create_uninstall` | Φτιάχνει scripts για σταμάτημα και απεγκατάσταση |
| `systemd_disable` | Απενεργοποιεί τυχόν παλιά υπηρεσία |
| `create_env_file` | Αποθηκεύει URL και token σε αρχείο που διαβάζει μόνο ο root |
| `create_service_file` | Φτιάχνει την υπηρεσία `k3s` ή `k3s-agent` |
| `service_enable_and_start` | Την ξεκινά, τώρα και σε κάθε άνοιγμα |

| Αρχείο | Ποιος το έγραψε | Σχέση |
|---|---|---|
| `install.sh` | Η ομάδα του K3s | Εγκαθιστά το K3s, σε master ή worker |
| `setup.sh` | Ο Claude, για το δικό μας mini PC | Ετοιμάζει το μηχάνημα και **καλεί** το `install.sh server` |

# 17. Ολόκληρο το setup.sh

Το δημόσιο κλειδί είναι συντομευμένο. Το αρχείο βρίσκεται στο `~/Desktop/k3s-offline/master/setup.sh`.

```long
#!/bin/bash
# Στήνει το mini PC ως K3s master, χωρίς internet. Τρέχει στο mini PC με sudo.
set -euo pipefail
SRC=http://192.168.1.100:8000/master
IMAGES=/var/lib/rancher/k3s/agent/images
PUBKEY='ssh-ed25519 AAAA... (το δημόσιο κλειδί του laptop)'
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
```

| Σημείο | Εξήγηση |
|---|---|
| `set -euo pipefail` | Αν αποτύχει κάτι, σταμάτα. Μη συνεχίζεις στα τυφλά |
| `stop()` | Δική μας συνάρτηση: γράφει τον λόγο και σταματά |
| `trap ... ERR` | Αν κάτι σπάσει, γράφει σε ποια γραμμή |
| `mktemp -d`, `trap ... EXIT` | Προσωρινός φάκελος, που σβήνεται μόνος του στο τέλος |
| `PasswordAuthentication no` | Στο SSH μπαίνεις μόνο με κλειδί |
| `dpkg -i` | Εγκαθιστά πακέτα `.deb` από αρχείο, χωρίς internet |
| `chmod 600` | Το αρχείο το διαβάζει και το γράφει μόνο ο ιδιοκτήτης του |

# 18. Προβλήματα και λύσεις

| Τι είδαμε | Γιατί | Λύση |
|---|---|---|
| `Host key verification failed` στο SSH | Άλλαξε η IP, το laptop δεν ήξερε τη νέα | Έλεγχος του αποτυπώματος και `yes`. Για παλιό κλειδί, `ssh-keygen -R IP` |
| `Could not resolve host` στο RPi | Το router δεν έχει internet | Offline εγκατάσταση |
| Λάθος ώρα στο RPi και στο mini PC | Δεν υπάρχει internet για συγχρονισμό | Ώρα με το χέρι (κεφ. 10) |
| Το `sudo` ζητά άγνωστο κωδικό | Δεν ξέραμε τον κωδικό του `issel` | Νέος από το recovery mode (κεφ. 7) |
| Το `Esc` δεν έβγαζε το GRUB | Πολύ μικρό χρονικό περιθώριο | Επανάληψη, `Shift` ή διακοπή εκκίνησης |
| `root: command not found` | Το `root` είναι επιλογή μενού, όχι εντολή | Επιλογή με τα βελάκια |
| `sudo: vgs: command not found` | Δεν υπάρχει LVM | Τίποτα, δεν χρειάζεται |
| Το `ping` έβγαζε λάθος | Έλειπε ο αριθμός μετά το `-c` | `ping -c 3 IP` |
| `cp: cannot stat ... No such file` | Το αρχείο ήταν σε άλλο φάκελο | `pwd`, `ls`, `find ~ -name "..."` |
| `404 Not Found` στο `wget` | Λείπει το `/master/` από τη διεύθυνση | Σωστή διεύθυνση |
| `Connection refused` στη θύρα 22 | Το mini PC δεν είχε SSH server | Εγκατάσταση από το `setup.sh` |

## Αν κάτι δεν πάει καλά στον worker

| Σύμπτωμα | Τι κοιτάς πρώτα |
|---|---|
| Δεν εμφανίζεται στο `kubectl get nodes` | Στο RPi: `sudo journalctl -u k3s-agent -n 30 --no-pager` |
| `x509` ή `certificate` στα μηνύματα | Η ώρα του RPi |
| `connection refused` ή `timeout` | Ο master: `ping 192.168.1.11` και `systemctl is-active k3s` |
| Μήνυμα για λάθος token | Ξανά το κεφάλαιο 13 |
| `NotReady` για πολλή ώρα | Wi-Fi, μνήμη (`free -h`), τροφοδοσία (`vcgencmd get_throttled`) |
| Pod σε `ImagePullBackOff` | Το image δεν υπάρχει offline και δεν μπορεί να κατέβει |
| Pod με `exec format error` | Το image είναι για άλλον επεξεργαστή |

Για να δεις από το laptop αν ακούει ο master: `curl -k https://192.168.1.11:6443`. Η απάντηση `401` είναι **καλό** σημάδι: λειτουργεί, απλώς δεν μας αναγνωρίζει.

# 19. Καθημερινή χρήση

## Άνοιγμα

1. Router, μετά mini PC, μετά RPi.
2. Περίμενε 2 λεπτά.
3. Διόρθωσε την ώρα του RPi και δες την κατάσταση:

@laptop

```
ssh pi@192.168.1.12 "sudo date -s @$(date +%s)"
ssh issel@192.168.1.11 kubectl get nodes
```

## Κλείσιμο

Πάντα με εντολή, ποτέ κατευθείαν από την πρίζα, για να μη χαλάσουν η κάρτα και ο δίσκος.

@laptop

```
ssh pi@192.168.1.12 sudo shutdown -h now
```

@minipc

```
sudo shutdown -h now
```

Στο RPi περίμενε να σταματήσει το πράσινο λαμπάκι πριν βγάλεις το ρεύμα.

## Οι εντολές του cluster

@minipc

| Εντολή | Δείχνει ή κάνει |
|---|---|
| `kubectl get nodes -o wide` | Τα μηχανήματα, με IP και λειτουργικό |
| `kubectl get pods -A -o wide` | Όλα τα pods και σε ποιο node τρέχουν |
| `kubectl top nodes` | Χρήση επεξεργαστή και μνήμης |
| `kubectl describe pod ΟΝΟΜΑ` | Λεπτομέρειες, χρήσιμο όταν κάτι δεν ξεκινά |
| `kubectl logs ΟΝΟΜΑ` | Τι έγραψε μια εφαρμογή |
| `journalctl -u k3s -n 40 --no-pager` | Τα τελευταία μηνύματα του master |

## Σημαντικά αρχεία

| Αρχείο ή φάκελος | Πού | Τι είναι |
|---|---|---|
| `~/Desktop/k3s-offline/` | laptop | Όλα τα αρχεία εγκατάστασης |
| `/usr/local/bin/k3s` | και στα δύο | Το πρόγραμμα |
| `/var/lib/rancher/k3s/` | και στα δύο | Τα δεδομένα του K3s |
| `/etc/rancher/k3s/k3s.yaml` | mini PC | Τα κλειδιά διαχείρισης του `kubectl`. Μυστικό |
| `/var/lib/rancher/k3s/server/node-token` | mini PC | Το πρωτότυπο token. Μυστικό |
| `/etc/systemd/system/k3s.service` | mini PC | Η υπηρεσία του master |
| `/etc/systemd/system/k3s-agent.service` | RPi, μετά το κεφ. 14 | Η υπηρεσία του worker |

## Απεγκατάσταση

!!! danger "Σβήνει το K3s μαζί με τα δεδομένα του"
    Στον master χάνεται ολόκληρο το cluster. Χρησιμοποίησέ το μόνο αν θέλεις να ξεκινήσεις από την αρχή.

@minipc

```
sudo /usr/local/bin/k3s-uninstall.sh
```

@rpi

```
sudo /usr/local/bin/k3s-agent-uninstall.sh
```

## Ασφάλεια

- **Ποτέ** σε GitHub, φωτογραφία ή μήνυμα: το token, το `k3s.yaml`, το ιδιωτικό κλειδί `id_ed25519`, ο κωδικός του Wi-Fi.
- Λόγω του `--write-kubeconfig-mode 644`, κάθε χρήστης του mini PC μπορεί να διαχειριστεί το cluster. Σε κοινόχρηστο μηχάνημα προτιμάται το `600`, μαζί με `sudo kubectl`.
- Το router συνδέεται στο δίκτυο του εργαστηρίου μόνο με έγκριση.

# 20. Ερωτήσεις που μπορεί να σου κάνουν

**Τι είναι το K3s και σε τι διαφέρει από το Kubernetes;**
Είναι μια πλήρης διανομή του Kubernetes, πακεταρισμένη σε ένα μικρό αρχείο. Ως βάση χρησιμοποιεί εξ ορισμού SQLite αντί για etcd. Ταιριάζει σε μικρά μηχανήματα.

**Γιατί το mini PC έγινε master;**
Ο master κρατά την κατάσταση του cluster και χρειάζεται μνήμη και γρήγορο δίσκο. Το mini PC έχει 8 GB και SSD, ενώ το RPi 1 GB και κάρτα microSD.

**Πώς ξέρει το RPi ότι είναι worker;**
Από τη λέξη `agent` στην εγκατάσταση. Το `K3S_URL` του λέει ποιος είναι ο master και το `K3S_TOKEN` αποδεικνύει ότι επιτρέπεται να μπει.

**Γίνεται να συνεργάζονται Intel και ARM;**
Ναι. Κάθε node τρέχει το δικό του εκτελέσιμο. Οι εφαρμογές χρειάζονται image για την αρχιτεκτονική του node όπου θα τρέξουν.

**Πώς έγινε η εγκατάσταση χωρίς internet;**
Κατεβάσαμε πρόγραμμα και images στο laptop, τα ελέγξαμε με SHA-256 και τα μεταφέραμε μέσω του τοπικού δικτύου. Λέγεται air-gapped installation.

**Τι γίνεται αν πέσει ο worker;**
Ο master το καταλαβαίνει και, μετά από ένα χρονικό περιθώριο (5 λεπτά εξ ορισμού), ξαναφτιάχνει σε άλλο node τα pods που ανήκουν σε Deployment. Ένα σκέτο pod, όπως το `hello`, δεν ξαναφτιάχνεται.

**Και αν πέσει ο master;**
Ό,τι τρέχει στον worker συνεχίζει, αλλά δεν μπορούμε να δώσουμε εντολές ούτε μετακινείται τίποτα. Για αντοχή χρειάζονται τρεις masters, κάτι που ανήκει σε επόμενη φάση.

**Γιατί script και όχι εντολές με το χέρι;**
Γίνεται πάντα με τον ίδιο τρόπο, ελέγχει πριν προχωρήσει και μένει γραμμένο τι ακριβώς έγινε.

# 21. Όλες οι εντολές με τη σειρά

Συνοπτικά, για επανάληψη από την αρχή. Οι εξηγήσεις είναι στα αντίστοιχα κεφάλαια.

## RPi: από master σε worker (κεφ. 6)

@rpi

```
sudo touch /etc/cloud/cloud-init.disabled
sudo hostnamectl set-hostname edge-ag1
sudo sed -i 's/edge-srv1/edge-ag1/g' /etc/hosts
sudo nmcli connection modify router-wifi ipv4.addresses 192.168.1.12/24
sudo reboot
```

## Mini PC: κωδικός (κεφ. 7)

@recovery

```
mount -o remount,rw /
passwd issel
sync
reboot -f
```

## Mini PC: δίκτυο, όνομα, ώρα (κεφ. 8 και 10)

@minipc

```
CON=$(nmcli -g GENERAL.CONNECTION device show eno1)
sudo nmcli connection modify "$CON" ipv4.method manual ipv4.addresses 192.168.1.11/24 ipv4.gateway 192.168.1.1 ipv4.dns 192.168.1.1
sudo hostnamectl set-hostname edge-srv1
sudo sed -i 's/issel-NUC7i5BNH/edge-srv1/g' /etc/hosts
sudo reboot
```

@minipc Μετά την επανεκκίνηση, με την ώρα του laptop:

```
sudo timedatectl set-timezone Europe/Athens
sudo timedatectl set-ntp false
sudo timedatectl set-time "ΕΕΕΕ-ΜΜ-ΗΗ ΩΩ:ΛΛ:00"
```

## Master (κεφ. 9 και 11)

@laptop

```
cd ~/Desktop/k3s-offline
python3 -m http.server 8000 --bind 192.168.1.100
```

@minipc

```
wget http://192.168.1.100:8000/master/setup.sh -O ~/setup.sh
sudo bash ~/setup.sh
kubectl get nodes
```

## Worker (κεφ. 9, 10, 12, 13 και 14)

@laptop

```
ssh pi@192.168.1.12 'mkdir -p ~/k3s'
cd ~/Desktop/k3s-offline/worker
scp k3s-arm64 k3s-airgap-images-arm64.tar.zst install.sh sha256sum-arm64.txt pi@192.168.1.12:k3s/
ssh pi@192.168.1.12 "sudo date -s @$(date +%s)"
ssh-keygen -R 192.168.1.11
ssh issel@192.168.1.11 'cat ~/.k3s-join-token' | ssh pi@192.168.1.12 'umask 077; cat > ~/.k3s-join-token'
ssh pi@192.168.1.12
```

@rpi

```
cd ~/k3s
sha256sum -c --ignore-missing sha256sum-arm64.txt
sudo install -m 755 k3s-arm64 /usr/local/bin/k3s
sudo mkdir -p /var/lib/rancher/k3s/agent/images
sudo cp k3s-airgap-images-arm64.tar.zst /var/lib/rancher/k3s/agent/images/
```

@rpi Από εδώ και κάτω δεν έχει γίνει ακόμα:

```
export INSTALL_K3S_SKIP_DOWNLOAD=true
export K3S_URL="https://192.168.1.11:6443"
export K3S_TOKEN="$(cat ~/.k3s-join-token)"
sh install.sh agent --node-ip 192.168.1.12 --flannel-iface wlan0
```

@minipc

```
kubectl get nodes
```
