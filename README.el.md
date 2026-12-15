# k3s-edge-cluster: edge cluster με K3s σε παλιά Raspberry Pi

Παλιές πλακέτες από εργαστήριο του ΑΠΘ γίνονται ένα **edge cluster με [K3s](https://k3s.io)**.
Ο στόχος είναι να ελέγχουμε **σε ποιον κόμβο τρέχει κάθε εφαρμογή**, να τη μετακινούμε από κόμβο
σε κόμβο και να συνεχίζει να τρέχει όταν ένας κόμβος πέσει.

*[English → `README.md`](README.md)*

> **Κατάσταση, 15 Δεκεμβρίου 2026: σε εξέλιξη.** Ο πρώτος κόμβος ξεκινά, μπαίνει στο Wi-Fi και
> δέχεται SSH. Το K3s δεν έχει εγκατασταθεί ακόμα.

## Κόμβοι

| Πλακέτα | Ρόλος | Κατάσταση |
|---|---|---|
| Raspberry Pi 3 Model B+ | `edge-srv1`, K3s server | Λειτουργεί, με SSH |
| Raspberry Pi 3 Model B | `edge-ag1`, K3s agent | Περιμένει κάρτα microSD |
| Intel NUC7i5BNH (amd64) | Υποψήφιος server | Δεν ελέγχθηκαν RAM και δίσκος |
| NVIDIA Jetson TK1 (32-bit armv7) | Κανένας προς το παρόν | Δύσκολα τρέχει σημερινό K3s |

## Τι μένει πριν από το K3s

1. **Τροφοδοσία:** το `edge-srv1` έδειξε `throttled=0x50000`, δηλαδή είχε υπόταση και throttling
   μετά το boot. Χρειάζεται καλύτερο τροφοδοτικό ή καλώδιο.
2. **Σταθερή IP** για το `edge-srv1`. Τώρα παίρνει διεύθυνση με DHCP.
3. **Δεύτερη microSD** για το `edge-ag1`.

## Έγγραφα

| Αρχείο | Τι έχει |
|---|---|
| [Οδηγός](docs/k3s-guide.el.pdf) | Όλα τα βήματα, από το flashing ως τα demos. Οι IP `192.168.50.x` είναι παράδειγμα |
| [Πρόοδος 15/12](docs/progress-2026-12-15.el.pdf) | Τι έγινε πριν από το πρώτο boot, και προβλήματα που λύθηκαν |
| [Βήματα χωρίς internet](docs/offline-steps.el.txt) | Πρώτο boot και σύνδεση στο δίκτυο του router |

Η πρόοδος γράφτηκε πριν από το πρώτο boot, οπότε δείχνει το Wi-Fi ως εκκρεμότητα και έχει παλιές
διαδρομές αρχείων. Η τρέχουσα κατάσταση είναι σε αυτό το README.

### Ένα λάθος που αξίζει να θυμόμαστε

Το `cmdline.txt` πρέπει να είναι **μία γραμμή**. Εδώ οι παράμετροι του cgroup μπήκαν κατά λάθος σε νέα:

![Λάθος cmdline.txt, με τις παραμέτρους σε ξεχωριστή γραμμή](docs/images/cmdline-edit.jpg)

## Scripts

Τρέχουν στο laptop:

- `scripts/check-pi.sh [IP]`: ελέγχει το `edge-srv1` και γράφει στο `nodes/edge-srv1/logs/check.txt`.
- `scripts/fix-pi-wifi.sh [IP]`: ρυθμίζει το Wi-Fi του Pi μέσω SSH και γράφει στο `nodes/edge-srv1/logs/wifi-log.txt`.

## Προσοχή στα μυστικά

Το `network-config` περιέχει τον κωδικό του Wi-Fi και **δεν ανεβαίνει στο git**. Το πρότυπό του είναι το
[`network-config.example`](nodes/edge-srv1/network-config.example). Οι πρωτότυπες φωτογραφίες μένουν
τοπικά στο `photos/`. Στο `docs/images/` είναι μικρότερες, με καλυμμένα τα serial numbers και τις MAC.
