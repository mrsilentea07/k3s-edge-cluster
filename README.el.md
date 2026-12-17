# k3s-edge-cluster: edge cluster με K3s σε παλιά Raspberry Pi

Παλιές πλακέτες από εργαστήριο του ΑΠΘ γίνονται ένα **edge cluster με [K3s](https://k3s.io)**.
Ο στόχος είναι να ελέγχουμε **σε ποιον κόμβο τρέχει κάθε εφαρμογή**, να τη μετακινούμε από κόμβο
σε κόμβο και να συνεχίζει να τρέχει όταν ένας κόμβος πέσει.

*[English → `README.md`](README.md)*

> **Κατάσταση, 17 Δεκεμβρίου 2026: σε εξέλιξη.** Το cluster έχει δύο κόμβους `Ready`: το Intel NUC (master)
> και το Raspberry Pi 3B (worker). Το δεύτερο Pi, το `edge-ag2`, ξεκίνησε και απαντά στο Ansible, αλλά
> **δεν έχει μπει ακόμα στο cluster**.

![Η δομή του cluster στις 17/12](docs/images/cluster-2026-12-17.png)

Το σχήμα δείχνει μόνο τους κόμβους του cluster, γι' αυτό λείπει το `edge-ag2`.

## Κόμβοι

| Πλακέτα | Ρόλος | Κατάσταση |
|---|---|---|
| Intel NUC7i5BNH (amd64, 8 GB RAM, SSD 120 GB) | `edge-srv1`, K3s server, `192.168.1.11` με καλώδιο | K3s v1.36.7+k3s1, `Ready` |
| Raspberry Pi 3 Model B (arm64, 1 GB RAM) | `edge-ag1`, K3s agent, `192.168.1.12` με Wi-Fi | K3s v1.36.7+k3s1, μπήκε στις 17/12, `Ready` |
| Raspberry Pi 3 Model B+ (arm64, 1 GB RAM) | `edge-ag2`, θα γίνει δεύτερος K3s agent, με καλώδιο | Ξεκίνησε και απαντά στο Ansible. Εκτός cluster, θέλει καλύτερη ψύξη |
| NVIDIA Jetson TK1 (32-bit armv7) | Κανένας προς το παρόν | Δύσκολα τρέχει σημερινό K3s |

## Επόμενα βήματα

1. **Ώρα στο RPi:** δεν έχει ρολόι με μπαταρία και το router δεν έχει internet. Μετά από κάθε άνοιγμα,
   από το laptop: `ssh pi@192.168.1.12 "sudo date -s @$(date +%s)"`
2. **Ψύξη του `edge-ag2`:** ήταν στους 74.1 °C χωρίς να κάνει δουλειά.
3. **Playbooks με Ansible:** ώρα, σταθερή IP `192.168.1.13` στο `edge-ag2`, και μετά ένταξη στο cluster.
4. **Πρώτη εφαρμογή** στο RPi (κεφάλαιο 15), και μετά τα demos μετακίνησης.

## Έγγραφα

| Αρχείο | Τι έχει |
|---|---|
| [Οδηγός](docs/k3s-guide.el.pdf) | Όλα τα βήματα, από το flashing ως τα demos. Οι IP `192.168.50.x` είναι παράδειγμα |
| [Πρόοδος 15/12](docs/progress-2026-12-15.el.pdf) | Τι έγινε πριν από το πρώτο boot, και προβλήματα που λύθηκαν |
| **[Οδηγός K3s από το μηδέν, 16/12](<2026-12-16 K3s master και worker/Οδηγός K3s από το μηδέν.pdf>)** | **Ξεκίνα από εδώ.** Ό,τι έγινε ως τις 16/12, με κάθε εντολή εξηγημένη. Πηγή στο `πηγή/` |
| [Worker και kubectl, 17/12](<2026-12-17 Worker και kubectl/>) | Η ένταξη του `edge-ag1`, το `kubectl` στο laptop, και το `edge-ag2` στο Ansible |
| [Στήσιμο του edge-srv1](<2026-12-15 Στήσιμο edge-srv1/>) | Καταγραφή της 15/12, όταν το RPi λεγόταν ακόμα `edge-srv1` |
| [Βήματα χωρίς internet](docs/offline-steps.el.txt) | Πρώτο boot και σύνδεση στο δίκτυο του router |

Η πρόοδος γράφτηκε πριν από το πρώτο boot, οπότε δείχνει το Wi-Fi ως εκκρεμότητα και έχει παλιές
διαδρομές αρχείων. Η τρέχουσα κατάσταση είναι σε αυτό το README.

### Ένα λάθος που αξίζει να θυμόμαστε

Το `cmdline.txt` πρέπει να είναι **μία γραμμή**. Εδώ οι παράμετροι του cgroup μπήκαν κατά λάθος σε νέα:

![Λάθος cmdline.txt, με τις παραμέτρους σε ξεχωριστή γραμμή](docs/images/cmdline-edit.jpg)

## Scripts

Τρέχουν στο laptop:

- `scripts/check-pi.sh 192.168.1.12`: ελέγχει το RPi και γράφει στο `nodes/edge-srv1/logs/check.txt`.
- `scripts/fix-pi-wifi.sh [IP]`: ρυθμίζει το Wi-Fi του Pi μέσω SSH και γράφει στο `nodes/edge-srv1/logs/wifi-log.txt`.
  Ξαναφτιάχνει τη σύνδεση, οπότε **σβήνει τη σταθερή IP**.

Τρέχει στο mini PC:

- [`offline/master/setup.sh`](offline/master/setup.sh): εγκατέστησε SSH και K3s server χωρίς internet. Οι IP, το
  όνομα και το δημόσιο κλειδί SSH είναι του εργαστηρίου. Το `offline/` έχει και τα επίσημα checksums, αλλά όχι
  τα μεγάλα αρχεία του K3s. Πώς τα κατεβάζεις το λέει το κεφάλαιο 9 του οδηγού.

## Ansible

Οι κόμβοι θα ρυθμίζονται από το laptop με Ansible. Προς το παρόν υπάρχουν το inventory, με το `edge-ag2` μέσα, και ένα δοκιμαστικό playbook. Οι πρώτες
εντολές είναι στο [`ansible/README.md`](ansible/README.md).

## Προσοχή στα μυστικά

Το `network-config` περιέχει τον κωδικό του Wi-Fi και **δεν ανεβαίνει στο git**. Το πρότυπό του είναι το
[`network-config.example`](nodes/edge-srv1/network-config.example). Οι πρωτότυπες φωτογραφίες μένουν
τοπικά στο `photos/`. Στο `docs/images/` είναι μικρότερες, με καλυμμένα τα serial numbers και τις MAC.
