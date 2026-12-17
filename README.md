# k3s-edge-cluster: a K3s edge cluster on old Raspberry Pi boards

Old embedded boards from a lab at the Aristotle University of Thessaloniki (AUTH) become an
**edge cluster with [K3s](https://k3s.io)**. The goal is to control **which node runs each workload**,
move workloads between nodes, and recover when a node fails.

*[Ελληνικά → `README.el.md`](README.el.md)*

> **Status, 17 Dec 2026: work in progress.** The cluster has two `Ready` nodes: the Intel NUC (server) and a
> Raspberry Pi 3 B (worker). A second Pi, `edge-ag2`, is booted and managed with Ansible, but **has not joined
> the cluster yet**. No workloads have run so far, so there are no migration results.

![Hardware check on the Intel NUC before installing K3s](<2026-12-16 K3s master και worker/πηγή/nuc-hw.jpg>)

## Target architecture

```mermaid
flowchart TB
    laptop["Laptop<br/>kubectl, ssh, Ansible"]
    router(["Router, no internet<br/>192.168.1.0/24"])
    subgraph cluster["K3s cluster"]
        srv["edge-srv1<br/>Intel NUC, amd64<br/>192.168.1.11<br/>K3s server + workloads"]
        ag["edge-ag1<br/>Raspberry Pi 3 B, arm64<br/>192.168.1.12<br/>K3s agent"]
        srv <-. "Flannel VXLAN" .-> ag
    end
    ag2["edge-ag2 (not in the cluster yet)<br/>Raspberry Pi 3 B+, arm64<br/>planned IP 192.168.1.13"]
    laptop ---|cable| router
    router ---|cable| srv
    router -.-|Wi-Fi| ag
    router ---|cable| ag2
```

The first plan had a Raspberry Pi 3 B+ as the server. The server writes the cluster state to disk often,
so on 16 Dec the role moved to the NUC, which has 8 GB of RAM and an SSD.

- The server keeps its state in **SQLite instead of etcd**, and Traefik is disabled.
- Each Raspberry Pi has only 1 GB of RAM, so every workload has **memory and CPU limits**.
- The cluster **mixes amd64 and arm64**, so an image must support the architecture of its node.
- The router has no internet, so K3s is installed **offline (air-gapped)** with files from the laptop.

## Hardware

| Board | Role | State |
|---|---|---|
| Intel NUC7i5BNH (amd64, 8 GB RAM, 120 GB SSD) | `edge-srv1`, K3s server | K3s v1.36.7+k3s1, `Ready` |
| Raspberry Pi 3 Model B (arm64, 1 GB RAM) | `edge-ag1`, K3s agent | K3s v1.36.7+k3s1, joined on 17 Dec, `Ready` |
| Raspberry Pi 3 Model B+ (arm64, 1 GB RAM) | `edge-ag2`, planned second K3s agent | Booted, answers Ansible over Ethernet. Not in the cluster yet, needs better cooling |
| NVIDIA Jetson TK1 (32-bit armv7) | None planned | Unlikely to run a current K3s |

<p>
  <img src="docs/images/jetson-tk1-front.jpg" alt="NVIDIA Jetson TK1 board" height="260">
  <img src="docs/images/intel-nuc-label.jpg" alt="Label of the Intel NUC7i5BNH" height="260">
</p>

## Progress

- [x] Flash Raspberry Pi OS Lite and configure the first boot with cloud-init
- [x] Enable the memory cgroup that K3s needs
- [x] Connect the Raspberry Pi to the Wi-Fi, with key-only SSH and a static IP
- [x] Move the server role to the NUC, and rename the Pi to `edge-ag1`
- [x] Install the K3s v1.36.7+k3s1 server on `edge-srv1`, offline
- [x] Prepare `edge-ag1`: K3s binary, images, clock and join token
- [x] Write the Ansible inventory
- [x] Join `edge-ag1` to the cluster as an agent, and label the nodes
- [x] Set up `kubectl` on the laptop
- [x] Boot `edge-ag2` and add it to the Ansible inventory
- [ ] Manage the nodes with Ansible playbooks
- [ ] Cool `edge-ag2`, give it a static IP and join it to the cluster
- [ ] Run the migration demos and measure the times
- [ ] Add more boards, then high availability with kube-vip
- [ ] Study stateful migration (external state, CRIU checkpoint/restore)

**Measured on 16 Dec:** the server was `Ready` with CoreDNS, the local-path provisioner and metrics-server
running. The Pi had 817 MB of its 954 MB of RAM available and reported `throttled=0x0`. The day before it had
reported `0x50000` (undervoltage, [log](nodes/edge-srv1/logs/wifi-log.txt)), so its power supply needs watching.

**Measured on 17 Dec:** `edge-ag2` was at 74.1 °C while idle, against 54.8 °C on `edge-ag1`, which was running K3s.

## Repository layout

| Path | Contents |
|---|---|
| [`docs/`](docs/) | Guide, progress report and offline steps (in Greek), and photos |
| [`2026-12-16 K3s master και worker/`](<2026-12-16 K3s master και worker/>) | Beginner's guide to the whole setup (Greek PDF and its source) |
| [`2026-12-17 Worker και kubectl/`](<2026-12-17 Worker και kubectl/>) | Joining the worker, `kubectl`, and adding `edge-ag2` with Ansible (Greek PDFs and their source) |
| [`offline/`](offline/) | Script that installed the server offline, and the official K3s checksums |
| [`nodes/`](nodes/) | Boot configuration and logs. `edge-srv1/` is from 15 Dec, when the Pi had that name |
| [`ansible/`](ansible/) | Ansible inventory of the laptop and the three machines, and a first test playbook |
| [`scripts/`](scripts/) | Scripts that run on the laptop |
| [`manifests/`](manifests/) | Kubernetes manifests for the demos, not run on the cluster yet |

## Installing K3s offline

The [16 Dec guide](<2026-12-16 K3s master και worker/Οδηγός K3s από το μηδέν.pdf>) explains every command.
In short:

1. On the laptop, download the K3s binary, the airgap images and `install.sh` for each architecture, and
   check them with the `sha256sum` files in [`offline/`](offline/). They are too large for this repo.
2. Serve them on the local network with `python3 -m http.server`.
3. On the NUC, run [`setup.sh`](offline/master/setup.sh) with `sudo`. It checks the machine and the files,
   installs an SSH server and then the K3s server. It also needs four Ubuntu `.deb` packages in `master/ssh/`.
   The IPs, the hostname and the **SSH public key in it are specific to this lab**, so replace them.
4. On the Pi, set the clock, then run `install.sh agent` with the server URL and the token.

## Preparing a Raspberry Pi

1. Flash Raspberry Pi OS Lite (64-bit) to the card. The [guide](docs/k3s-guide.el.pdf) has every step.
2. In `nodes/edge-srv1/user-data`, replace the SSH public key **with your own**, and set the hostname.
3. Create the Wi-Fi configuration and fill in your network:
   ```bash
   cp nodes/edge-srv1/network-config.example nodes/edge-srv1/network-config
   ```
4. Copy `user-data` and `network-config` to the `bootfs` partition of the card.
5. Add `cgroup_memory=1 cgroup_enable=memory` to the end of the card's own `cmdline.txt`. Do not copy
   the one in this repo: its `PARTUUID` belongs to one specific image. The file must stay **one line**.
6. Boot the Pi, wait a few minutes, and check it:
   ```bash
   ssh pi@<IP>
   ./scripts/check-pi.sh <IP>
   ```

`scripts/fix-pi-wifi.sh [IP]` changes the Wi-Fi of a Pi that is reachable over Ethernet. It asks for the
password without showing it or saving it in the repo. It also **removes a static IP**, because it recreates the connection. The network names in it are specific to this lab.

## Planned demos

| Demo | What triggers the move | What is measured |
|---|---|---|
| Drain | Node maintenance | Time until the new pod is Ready |
| `nodeSelector` | An explicit command | Time until the new pod is Ready |
| Failover | The node loses its network | Time to `NotReady`, and to the new pod |

In all three, Kubernetes stops the pod and starts a new one, so **in-memory state is lost**.
[`whereami.yaml`](manifests/whereami.yaml) makes this visible with a counter that restarts from 0.

## Secrets

The Wi-Fi password, the K3s token, the kubeconfig and private keys are excluded through
[`.gitignore`](.gitignore). Serial numbers and MAC addresses are covered in the photos.
