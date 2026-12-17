<div class="cover" markdown="1">
<div class="big">Ο worker μπήκε στο cluster</div>
<div class="sub">Όλα τα βήματα και οι εντολές της 17ης Δεκεμβρίου 2026</div>

Σήμερα το Raspberry Pi 3B έγινε worker και στήσαμε το laptop ώστε να χειρίζεται το cluster με `kubectl`. Το cluster έχει πλέον δύο κόμβους σε κατάσταση `Ready`.

| Σήμερα | Πού | Κατάσταση |
|---|---|---|
| 1. Εγκατάσταση του K3s agent | RPi | ✓ |
| 2. Labels στους κόμβους | cluster | ✓ |
| 3. Σωστή ώρα στο RPi | laptop | ✓ |
| 4. Αντιγραφή και ρύθμιση του kubeconfig | laptop | ✓ |
| 5. Εγκατάσταση του `kubectl` | laptop | ✓ |
| Μόνιμο `KUBECONFIG`, διαγραφή του token | laptop, RPi | ◌ |
| Πρώτα pods | cluster | ◌ |

<figure><img src="diagram.svg" style="width:100%"><figcaption>Η δομή του cluster στις 17 Δεκεμβρίου 2026.</figcaption></figure>
</div>

# Πώς φτάσαμε ως εδώ

| Ημέρα | Τι έγινε | Αναλυτικά |
|---|---|---|
| 15/12 | Raspberry Pi OS στην κάρτα, πρώτο boot, SSH, Wi-Fi, σταθερή IP | Τα 3 PDF στο `2026-12-15 Στήσιμο edge-srv1/` |
| 16/12 | Το mini PC (Intel NUC) έγινε master. Το RPi πήρε όνομα `edge-ag1`, IP `.12`, τα αρχεία του K3s και το token. Φτιάχτηκε το inventory του Ansible | Το PDF στο `2026-12-16 K3s master και worker/` |
| **17/12** | **Το RPi έγινε worker, και το `kubectl` δουλεύει από το laptop** | **Αυτό το PDF** |

| Μηχάνημα | Όνομα | IP | Ρόλος | Σύνδεση από το laptop |
|---|---|---|---|---|
| Mini PC (Intel NUC) | `edge-srv1` | `192.168.1.11` | Master | `ssh issel@192.168.1.11` |
| Raspberry Pi 3B | `edge-ag1` | `192.168.1.12` | Worker | `ssh pi@192.168.1.12` |
| Laptop | | `192.168.1.100` | Χειριστήριο, εκτός cluster | |

Η ετικέτα πάνω από κάθε εντολή λέει σε ποιο μηχάνημα τη γράφεις. Τα ανοιχτόχρωμα πλαίσια είναι εντολές και τα σκούρα η απάντηση του υπολογιστή.

## Βήμα 1: εγκατάσταση του worker

Το πρόγραμμα, τα images και το token ήταν ήδη στο RPi από χθες. Έμενε να τρέξει η εγκατάσταση.

@laptop Σύνδεση στο RPi:

```
ssh pi@192.168.1.12
```

@rpi Οι ρυθμίσεις και η εγκατάσταση, **χωρίς** `sudo` μπροστά:

```
cd ~/k3s
export INSTALL_K3S_SKIP_DOWNLOAD=true
export K3S_URL="https://192.168.1.11:6443"
export K3S_TOKEN="$(cat ~/.k3s-join-token)"
sh install.sh agent --node-ip 192.168.1.12 --flannel-iface wlan0
```

| Κομμάτι | Τι κάνει |
|---|---|
| `cd ~/k3s` | Πηγαίνει στον φάκελο με το `install.sh` |
| `export ΟΝΟΜΑ=τιμή` | Ορίζει μια μεταβλητή που τη βλέπει και το `install.sh`. Χάνεται όταν κλείσει το τερματικό |
| `INSTALL_K3S_SKIP_DOWNLOAD` | Μην κατεβάσεις τίποτα: δεν υπάρχει internet και το πρόγραμμα είναι ήδη εδώ |
| `K3S_URL` | Πού είναι ο master. Στη θύρα 6443 ακούει το API του Kubernetes |
| `K3S_TOKEN` | Ο κωδικός για να μπει στο cluster. Το `$(cat ...)` τον διαβάζει από το αρχείο, χωρίς να φανεί στην οθόνη |
| `agent` | Γίνε worker. Στον master έγραφε `server` |
| `--node-ip` | Με ποια IP δηλώνεται το RPi στο cluster |
| `--flannel-iface wlan0` | Το δίκτυο των pods περνά από το Wi-Fi |

**Γιατί χωρίς `sudo`;** Το `sudo` συνήθως δεν περνά τις μεταβλητές του `export`. Το script το καλεί μόνο του όπου χρειάζεται.

Το script έφτιαξε την υπηρεσία `k3s-agent`, που ξεκινά μόνη της σε κάθε άνοιγμα. Ο κόμβος γράφτηκε στο cluster στις **11:21**.

@rpi Έλεγχος ότι τρέχει:

```
systemctl is-active k3s-agent
```
```out
active
```

@minipc Έλεγχος από τον master:

```
kubectl get nodes
```
```out
NAME        STATUS   ROLES           AGE   VERSION
edge-ag1    Ready    worker          23m   v1.36.7+k3s1
edge-srv1   Ready    control-plane   20h   v1.36.7+k3s1
```

## Βήμα 2: labels

Το label είναι μια ετικέτα πάνω σε έναν κόμβο. Αργότερα θα λέμε «τρέξε αυτό όπου `edge.lab/board=rpi3b`».

@minipc

```
kubectl label node edge-ag1 node-role.kubernetes.io/worker=worker
kubectl label node edge-ag1 edge.lab/board=rpi3b
kubectl label node edge-srv1 edge.lab/board=nuc
```

Το πρώτο label εμφανίζει τη λέξη `worker` στη στήλη `ROLES`. Για να τα δεις όλα:

```
kubectl get nodes --show-labels
```

## Βήμα 3: η ώρα του RPi

Το RPi δεν έχει ρολόι με μπαταρία και το router δεν έχει internet. Έτσι, μετά από κάθε άνοιγμα μένει σε παλιά ώρα.

!!! problem "Η εντολή είχε τρέξει μέσα στο RPi"
    Πριν από την εγκατάσταση γράφτηκε `sudo date -s @$(date +%s)` στο τερματικό του RPi. Εκεί το `$(date +%s)` δίνει την ώρα **του ίδιου του RPi**, οπότε το ρολόι πήρε ξανά τη λάθος ώρα του. Ο έλεγχος στις 11:44 έδειξε ακόμα 16 Δεκεμβρίου, 16:05.

@laptop Η σωστή εντολή τρέχει από το laptop:

```
ssh pi@192.168.1.12 "sudo date -s @$(date +%s)"
```

| Κομμάτι | Τι κάνει |
|---|---|
| `date +%s` | Η ώρα σε δευτερόλεπτα από την 1/1/1970 |
| `$(...)` μέσα σε διπλά εισαγωγικά | Υπολογίζεται **στο laptop**, πριν φύγει η εντολή για το RPi |
| `sudo date -s @...` | Βάζει αυτή την ώρα στο RPi |

@laptop Έλεγχος, οι δύο ώρες πρέπει να συμφωνούν:

```
date; ssh pi@192.168.1.12 date
```

Με λάθος ώρα μπορεί να αποτύχουν οι κρυπτογραφημένες συνδέσεις (μηνύματα `x509`), και τα logs δείχνουν λάθος στιγμές.

## Βήμα 4: το kubeconfig στο laptop

Το **kubeconfig** λέει στο `kubectl` σε ποιο cluster να συνδεθεί και με ποια στοιχεία. Το έφτιαξε το K3s στον master. Με ένα αντίγραφο στο laptop δίνουμε εντολές χωρίς `ssh`.

@laptop Φάκελος και αντιγραφή:

```
mkdir -p ~/.kube
scp issel@192.168.1.11:/etc/rancher/k3s/k3s.yaml ~/.kube/edge-config
```

- `mkdir -p`: φτιάχνει τον φάκελο, αν δεν υπάρχει. Η τελεία στο `.kube` τον κάνει κρυφό: φαίνεται με `ls -a`.
- `scp από προς`: αντιγράφει αρχείο μέσω SSH.

@laptop Σωστή διεύθυνση και δικαιώματα:

```
sed -i 's/127.0.0.1/192.168.1.11/' ~/.kube/edge-config
chmod 600 ~/.kube/edge-config
```

| Κομμάτι | Τι κάνει |
|---|---|
| `sed -i 's/παλιό/νέο/'` | Αντικαθιστά κείμενο (`s`) και γράφει την αλλαγή μέσα στο αρχείο (`-i`) |
| `127.0.0.1` → `192.168.1.11` | Το `127.0.0.1` σημαίνει «αυτό το μηχάνημα». Στο laptop πρέπει να γράφει την IP του master |
| `chmod 600` | Διαβάζει και γράφει μόνο ο ιδιοκτήτης. Ψηφία: εσύ, ομάδα, υπόλοιποι. Άθροισμα: 4 ανάγνωση, 2 εγγραφή, 1 εκτέλεση |

Οι δύο εντολές δεν τυπώνουν τίποτα όταν πετύχουν.

@laptop Έλεγχος:

```
grep server: ~/.kube/edge-config
ls -l ~/.kube/edge-config
```
```out
    server: https://192.168.1.11:6443
-rw------- 1 mrsilentea mrsilentea 2952 Dec 17 11:47 /home/mrsilentea/.kube/edge-config
```

!!! problem "Στον πρώτο έλεγχο δεν είχε αλλάξει τίποτα"
    Έδειξε ακόμα `127.0.0.1` και `-rw-r--r--`. Η ώρα του αρχείου ήταν 11:39, δηλαδή η στιγμή του `scp`, άρα το `sed` και το `chmod` δεν είχαν εφαρμοστεί. Τα ξανατρέξαμε και πέτυχαν.

### Πώς διαβάζεται το αρχείο

```
clusters:
- cluster:
    certificate-authority-data: <κρυμμένο>
    server: https://192.168.1.11:6443
  name: default
contexts:
- context:
    cluster: default
    user: default
  name: default
current-context: default
users:
- name: default
  user:
    client-certificate-data: <κρυμμένο>
    client-key-data: <κρυμμένο>
```

Είναι γραμμένο σε **YAML**: `κλειδί: τιμή`, τα κενά στην αρχή δείχνουν τι ανήκει πού, και η παύλα `-` είναι στοιχείο λίστας. Δεν επιτρέπεται Tab.

| Κλειδί | Τι λέει |
|---|---|
| `clusters` | Πού είναι το cluster και το πιστοποιητικό του |
| `users` | Με ποια στοιχεία μπαίνουμε |
| `contexts` | Ζευγάρια cluster και χρήστη |
| `current-context` | Ποιο ζευγάρι χρησιμοποιείται τώρα |

!!! danger "Είναι μυστικό"
    Όποιος έχει αυτό το αρχείο ελέγχει όλο το cluster. Δεν μπαίνει σε GitHub, screenshot ή μήνυμα.

## Βήμα 5: το kubectl στο laptop

Διαλέξαμε την έκδοση 1.36.7, ίδια με του cluster. Το laptop έχει internet από το Wi-Fi, άρα το κατεβάζει κανονικά.

@laptop Λήψη και έλεγχος:

```
curl -fLO https://dl.k8s.io/release/v1.36.7/bin/linux/amd64/kubectl
curl -fLO https://dl.k8s.io/release/v1.36.7/bin/linux/amd64/kubectl.sha256
echo "$(cat kubectl.sha256)  kubectl" | sha256sum --check
```
```out
kubectl: OK
```

@laptop Εγκατάσταση:

```
install -m 755 kubectl ~/.local/bin/kubectl
```

| Κομμάτι | Τι κάνει |
|---|---|
| `curl -fLO` | Κατεβάζει το αρχείο με το όνομά του (`O`), ακολουθεί ανακατευθύνσεις (`L`) και σταματά αν ο server απαντήσει με λάθος (`f`) |
| `sha256sum --check` | Συγκρίνει το «δακτυλικό αποτύπωμα». Αν δεν βγει `OK`, δεν συνεχίζουμε |
| `install -m 755` | Αντιγράφει το πρόγραμμα και το κάνει εκτελέσιμο |
| `~/.local/bin` | Προγράμματα μόνο για τον χρήστη μας, χωρίς `sudo` |

@laptop Δοκιμή:

```
export KUBECONFIG=~/.kube/edge-config
kubectl version
kubectl get nodes
```
```out
Client Version: v1.36.7
Kustomize Version: v5.8.1
Server Version: v1.36.7+k3s1

NAME        STATUS   ROLES           AGE   VERSION
edge-ag1    Ready    worker          33m   v1.36.7+k3s1
edge-srv1   Ready    control-plane   21h   v1.36.7+k3s1
```

Το `KUBECONFIG` λέει στο `kubectl` ποιο αρχείο να διαβάσει. **Ισχύει μόνο για το τερματικό όπου το έγραψες.**

# Η κατάσταση τώρα

| Μέτρηση στις 17/12, περίπου 11:56 | `edge-srv1` | `edge-ag1` |
|---|---|---|
| Κατάσταση | `Ready` | `Ready` |
| CPU (`kubectl top nodes`) | 112m, 2% | 79m, 1% |
| Μνήμη (`kubectl top nodes`) | 1733 Mi, 22% | 224 Mi, 23% |
| Διαθέσιμη μνήμη (`free -h`) | 6.3 GB | 715 MB |
| Ελεύθερος δίσκος | 93 GB | 9.9 GB |
| Τροφοδοσία (`vcgencmd get_throttled`) | | `0x0`, κανένα πρόβλημα |
| Θερμοκρασία | | 53.2 °C |

Στον master τρέχουν τα τρία pods του συστήματος: `coredns`, `local-path-provisioner` και `metrics-server`. Στο RPi δεν τρέχει ακόμα κανένα pod.

## Τι μένει

**1. Μόνιμο `KUBECONFIG`.** Για να ισχύει σε κάθε νέο τερματικό. Θέλει διπλό `>>`, γιατί το μονό `>` θα έσβηνε το αρχείο.

@laptop

```
echo 'export KUBECONFIG=~/.kube/edge-config' >> ~/.bashrc
```

**2. Διαγραφή του token από το RPi.** Ο κόμβος μπήκε στο cluster, άρα το αντίγραφο δεν χρειάζεται. Στον master το αντίγραφο έχει ήδη σβηστεί. Το πρωτότυπο μένει εκεί για μελλοντικούς workers.

@laptop

```
ssh pi@192.168.1.12 'rm ~/.k3s-join-token'
```

**3. Πρώτα pods.** Πρώτα δοκιμή σε κάθε κόμβο, μετά μετακίνηση εφαρμογής από τον έναν στον άλλο. Τα images `nginx` και `busybox:1.36` των `manifests/` πρέπει πρώτα να περαστούν offline στους κόμβους.

## Κάθε φορά που ανοίγουμε το cluster

1. Router, μετά mini PC, μετά RPi. Αναμονή περίπου 2 λεπτά.
2. Ώρα στο RPi και έλεγχος:

@laptop

```
ssh pi@192.168.1.12 "sudo date -s @$(date +%s)"
export KUBECONFIG=~/.kube/edge-config
kubectl get nodes
```

Για κλείσιμο, πάντα με εντολή και ποτέ κατευθείαν από την πρίζα. Το `-t` χρειάζεται στο mini PC, γιατί εκεί το `sudo` ζητά κωδικό.

@laptop

```
ssh pi@192.168.1.12 sudo shutdown -h now
ssh -t issel@192.168.1.11 sudo shutdown -h now
```

## Αν κάτι δεν δουλεύει

| Τι βλέπεις | Τι κοιτάς πρώτα |
|---|---|
| `connection refused` σε `127.0.0.1` ή `localhost` | Δεν έτρεξε το `export KUBECONFIG` ή το `sed` |
| `timeout` στο `192.168.1.11` | Καλώδιο προς το router, `ping -c 3 192.168.1.11` |
| `kubectl: command not found` | Άνοιξε νέο τερματικό, `ls ~/.local/bin` |
| `x509` ή `certificate` | Η ώρα του RPi (βήμα 3) |
| `edge-ag1` σε `NotReady` | Στο RPi: `sudo journalctl -u k3s-agent -n 30 --no-pager` |

## Όλες οι σημερινές εντολές με τη σειρά

Με τη σωστή ώρα πρώτα, όπως πρέπει να γίνεται σε επόμενο worker.

@laptop

```
ssh pi@192.168.1.12 "sudo date -s @$(date +%s)"
ssh pi@192.168.1.12
```

@rpi

```
cd ~/k3s
export INSTALL_K3S_SKIP_DOWNLOAD=true
export K3S_URL="https://192.168.1.11:6443"
export K3S_TOKEN="$(cat ~/.k3s-join-token)"
sh install.sh agent --node-ip 192.168.1.12 --flannel-iface wlan0
systemctl is-active k3s-agent
exit
```

@minipc

```
kubectl get nodes
kubectl label node edge-ag1 node-role.kubernetes.io/worker=worker
kubectl label node edge-ag1 edge.lab/board=rpi3b
kubectl label node edge-srv1 edge.lab/board=nuc
```

@laptop

```
mkdir -p ~/.kube
scp issel@192.168.1.11:/etc/rancher/k3s/k3s.yaml ~/.kube/edge-config
sed -i 's/127.0.0.1/192.168.1.11/' ~/.kube/edge-config
chmod 600 ~/.kube/edge-config
curl -fLO https://dl.k8s.io/release/v1.36.7/bin/linux/amd64/kubectl
curl -fLO https://dl.k8s.io/release/v1.36.7/bin/linux/amd64/kubectl.sha256
echo "$(cat kubectl.sha256)  kubectl" | sha256sum --check
install -m 755 kubectl ~/.local/bin/kubectl
export KUBECONFIG=~/.kube/edge-config
kubectl get nodes
```
