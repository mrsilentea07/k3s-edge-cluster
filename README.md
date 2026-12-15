# k3s-edge-cluster: a K3s edge cluster on old Raspberry Pi boards

Old embedded boards from a lab at the Aristotle University of Thessaloniki (AUTH) become an
**edge cluster with [K3s](https://k3s.io)**. The goal is to control **which node runs each workload**,
move workloads between nodes, and recover when a node fails.

*[Ελληνικά → `README.el.md`](README.el.md)*

> **Status, 15 Dec 2026: work in progress.** The first node boots, joins the Wi-Fi and accepts SSH.
> K3s is not installed yet, so there are no migration results so far.

![First boot of edge-srv1, with cloud-init finished](docs/images/edge-srv1-first-boot.jpg)

## Target architecture

```mermaid
flowchart TB
    laptop["Laptop<br/>kubectl, ssh"]
    router(["Wi-Fi router, 2.4 GHz<br/>192.168.1.0/24"])
    subgraph cluster["K3s cluster"]
        srv["edge-srv1<br/>Raspberry Pi 3 B+<br/>K3s server + workloads"]
        ag["edge-ag1<br/>Raspberry Pi 3 B<br/>K3s agent"]
        srv <-. "Flannel VXLAN" .-> ag
    end
    laptop --- router
    router --- srv
    router --- ag
```

Each board has only 1 GB of RAM, and that shapes the design:

- The server keeps its state in **SQLite instead of etcd**, and Traefik is disabled.
- Every workload has **memory and CPU limits**.
- The OS is **64-bit and has no desktop** (Raspberry Pi OS Lite, Debian 13), so arm64 images run.

## Hardware

| Board | Role | State |
|---|---|---|
| Raspberry Pi 3 Model B+ | Planned for `edge-srv1`, K3s server | Not booted yet |
| Raspberry Pi 3 Model B | Planned for `edge-ag1`, K3s agent | Currently runs the `edge-srv1` card, SSH works |
| Intel NUC7i5BNH (amd64) | Candidate server | RAM and disk not checked yet |
| NVIDIA Jetson TK1 (32-bit armv7) | None planned | Unlikely to run a current K3s |

<p>
  <img src="docs/images/jetson-tk1-front.jpg" alt="NVIDIA Jetson TK1 board" height="260">
  <img src="docs/images/intel-nuc-label.jpg" alt="Label of the Intel NUC7i5BNH" height="260">
</p>

## Progress

- [x] Flash Raspberry Pi OS Lite and configure the first boot with cloud-init
- [x] Enable the memory cgroup that K3s needs
- [x] Connect `edge-srv1` to the Wi-Fi, with key-only SSH
- [x] Give `edge-srv1` a static IP
- [ ] Fix the power supply of `edge-srv1`
- [ ] Prepare `edge-ag1`
- [ ] Install K3s v1.36.7+k3s1 on both nodes
- [ ] Run the migration demos and measure the times
- [ ] Add more boards, then high availability with kube-vip
- [ ] Study stateful migration (external state, CRIU checkpoint/restore)

**Measured on `edge-srv1`** ([log](nodes/edge-srv1/logs/wifi-log.txt)): `aarch64`, 904 MiB of RAM with
750 MiB available, memory cgroup active, and `throttled=0x50000`. That last value means the board has had
undervoltage and throttling since boot, so it needs a better power supply or cable before K3s.

## Repository layout

| Path | Contents |
|---|---|
| [`docs/`](docs/) | Guide, progress report and offline steps (in Greek), and photos |
| [`nodes/`](nodes/) | Boot configuration and logs of each node |
| [`scripts/`](scripts/) | Scripts that run on the laptop |
| [`manifests/`](manifests/) | Kubernetes manifests for the demos, not run on the cluster yet |
| [`CLAUDE.md`](CLAUDE.md) | Full project context and conventions, also used by Claude Code |

## Preparing a node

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
   ssh pi@edge-srv1.local
   ./scripts/check-pi.sh            # or: ./scripts/check-pi.sh <IP>
   ```

`scripts/fix-pi-wifi.sh [IP]` changes the Wi-Fi of a Pi that is reachable over Ethernet. It asks for the
password without showing it or saving it in the repo. The network names in it are specific to this lab.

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
