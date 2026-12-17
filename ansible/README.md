# Ansible

Με το Ansible ρυθμίζουμε τους κόμβους από το laptop μέσω SSH, αντί να μπαίνουμε σε καθέναν με το χέρι.
Οι κόμβοι δεν χρειάζονται agent ή internet, μόνο SSH και Python 3.

> **Κατάσταση, 17 Δεκεμβρίου 2026:** υπάρχουν το inventory και το [`first.yml`](first.yml), ένα δοκιμαστικό
> playbook για το laptop. Playbooks για τους κόμβους δεν έχουν γραφτεί ακόμα.

## Inventory

Το αρχείο [`inventory`](inventory) λέει ποια μηχανήματα υπάρχουν και πώς συνδεόμαστε:

| Ομάδα | Μηχάνημα | Σύνδεση |
|---|---|---|
| `practice` | `laptop` | Τοπικά, χωρίς SSH. Για δοκιμές χωρίς ρίσκο στο cluster |
| `master` | `edge-srv1` (Intel NUC) | `issel@192.168.1.11` |
| `workers` | `edge-ag1` (Raspberry Pi 3B) | `pi@192.168.1.12` |
| `workers` | `edge-ag2` (Raspberry Pi 3B+) | `pi@edge-ag2.local`. Δεν είναι ακόμα στο K3s cluster |

## Πρώτες εντολές

Τρέχουν στο laptop, μέσα στον φάκελο `ansible/`:

```bash
ansible-inventory -i inventory --graph    # δείχνει ομάδες και μηχανήματα
ansible -i inventory practice -m ping     # δοκιμή στο laptop
ansible -i inventory all -m ping          # δοκιμή σε όλα, θέλει σύνδεση στο router
```

Το `ping` εδώ δεν είναι το ping του δικτύου: ελέγχει ότι το Ansible συνδέεται και βρίσκει Python.
Η σωστή απάντηση είναι `"ping": "pong"`.

## Προσοχή

- Στο `edge-srv1` το `sudo` ζητά κωδικό. Όπου χρειάζεται `--become`, βάλε και `--ask-become-pass` (`-K`).
- Κωδικοί και το token του K3s δεν μπαίνουν ποτέ στο inventory ή σε playbook.
- Οι κόμβοι δεν έχουν internet, οπότε ό,τι κατεβάζει πακέτα (π.χ. `apt`) θα αποτύχει.
