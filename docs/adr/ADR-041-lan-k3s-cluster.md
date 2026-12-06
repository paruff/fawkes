# ADR-041: Run one LAN k3s cluster, with the NAS as storage and the runner host

> **Status:** Proposed
> **Date:** 2026-12-01
> **Author:** AI-assisted, approval pending from the owner
> **DORA Capability:** Cap 6: Quality internal platforms
> **Dojo Module:** not applicable

## Context

`docs/ai-sdlc/client-scale-delivery/plan.md` ("Where each check runs") says the LAN
k3s cluster, arm64 and x86, proves Argo CD convergence from Git, Tekton, canary and
rollback, and the scheduled plane scripts. Today that cluster does not exist as one
cluster. Read on 2026-12-01 with `kubectl`: `nuc` is a single-node k3s
(`paruff-ser`, 192.168.1.13); `mmm4` is a separate single-node k3s inside a Lima VM
(`lima-k3s-server`, 192.168.5.15, a VM address other LAN machines probably cannot
reach); the `mac-mini-k3s` context has an invalid certificate. `scripts/session.sh`
records that the NUC is on Wi-Fi only.

Other facts that constrain the design. The development machine is a 2018 MacBook Pro,
16 GB, macOS, running Docker through colima. The NAS is a Synology Plus at
192.168.1.10. The Azure cluster's API server accepts only the home public address
(`94.63.241.121/32`), so any machine on this LAN reaches it, and GitHub-hosted runners
cannot (workflow runs 46741900908 and 46741958632 failed with `dial tcp
132.220.50.54:443: i/o timeout`). The repository is public. The gitops history has a
branch `fix/pin-amd64-arch-mismatch`, so images are probably amd64 only; not
verified for every image.

## Decision

We will run one k3s cluster on the LAN, with the control plane on the Mac mini
(the `k3s-server` Lima VM, kube context `k3s-lan`) and the NUC as a tainted worker,
and we will use the NAS for storage, backups and the self-hosted GitHub runner
rather than as a cluster node.

**Amended 2026-12-06 (owner):** this reverses the first draft, which put the control
plane on the NUC. The NUC powers down every day, so it cannot hold the control plane;
the Mac mini stays on. The NUC joins as a worker, tainted so that only workloads that
tolerate losing it run there. The development MacBook may add k3s agent nodes in its
colima Docker when it has spare CPU and memory (see below).

## Rationale

- One cluster is what the plan's LAN row needs: Argo CD, Tekton and canary rollback
  tested across nodes, not three isolated single-node clusters.
- A single server is enough for a test cluster; three servers need three stable
  machines, and the only wired-capable x86 box is on Wi-Fi.
- The NAS is always on, has a fixed LAN address and the same public address Azure
  already allows, so it is the right host for a nightly runner and for etcd snapshots.
- A runner on the LAN solves the GitHub-hosted runner's failed API connection without
  opening the Azure API server to GitHub's address ranges.

## Consequences

**Positive:**

- The same plane scripts (`scripts/validate-golden-path-*.sh`) run against Azure and
  the LAN, as the plan requires.
- The nightly `golden-path-verification` can reach AKS.

**Negative:**

- Mixed architecture: arm64 nodes cannot run amd64-only images, so workloads are
  pinned to x86 nodes until images are built multi-arch.
- The control plane is as reliable as the NUC's network until it is wired.
- A self-hosted runner on a public repository is an attack surface (see below).
- The Lima VM needs bridged networking to join the cluster; not yet done or tested.

**For agents:**

- Agents MUST NOT run a job on a self-hosted runner from a `pull_request` or other
  fork-triggerable event. Self-hosted jobs use only `schedule` and `workflow_dispatch`.
- Agents MUST NOT store the runner registration token or a kubeconfig in git.
- Agents MUST pin workloads to `kubernetes.io/arch: amd64` until their images are
  multi-arch, and MUST NOT assume the Mac mini can run them.
- Agents MUST NOT add the NAS as a k3s node or run workloads that need fast local
  disk on it.
- Roles are labels and taints plus one namespace per environment
  (`fawkes-python-alpha|beta|prod`, #2302). Agents MUST NOT create separate clusters
  to separate roles.

## Alternatives Considered

| Option | Why Rejected |
| --- | --- |
| Keep one single-node cluster per machine | Nothing is tested across nodes, and `mmm4`'s address is not reachable from the other machines. |
| Three-server HA control plane | Needs three stable machines on wired links; the hardware does not exist. |
| MacBook Pro as an always-on k3s agent | It is the development machine and already runs colima; a node there competes with the work. Accepted on demand instead: the owner may run k3s agent nodes in colima when there is spare CPU and memory (colima is 2 CPU and 2 GB today, so it must be resized first), and must drain and remove them afterwards. |
| NAS as a k3s node | Synology DSM is not a supported k3s platform (not verified on this unit) and its job is storage. |
| Allow GitHub's address ranges on the AKS API server | The ranges are far above the 200-range limit and change often. |
| Run the verification as an in-cluster job instead of a runner | Valid and needs no inbound access, but it is a larger build; kept as the fallback if the runner proves unsafe. |

## Implementation

- [x] Bridge the `k3s-server` Lima VM onto the LAN (`lima: bridged`, `vmType: vz`). The k3s server runs with `/etc/rancher/k3s/config.yaml` (`node-ip`, `advertise-address`, `flannel-iface: lima0`, `tls-san`). The VM uses a static address on the router's static range (netplan override `60-lima0-static.yaml`), following the 10-13 machine pattern.
- [x] Remove the NUC's own k3s server and join it to `k3s-lan` as a tainted worker (`fawkes.io/intermittent=true:NoSchedule`, labels `fawkes.io/role=worker`, `node-role.kubernetes.io/worker`; `kubernetes.io/arch=amd64`). Workloads must tolerate the taint and its daily shutdown, and pin `kubernetes.io/arch` until images are multi-arch. The `node-role` label is set with `kubectl label` (the kubelet refuses it as a flag).
- [ ] Optional colima k3s agent nodes on the MacBook, on demand → not yet created
- [ ] Label nodes by role and architecture; add taints and resource quotas → labels and the NUC taint done; resource quotas not yet created
- [ ] NFS storage class and etcd snapshots to the NAS → not yet created
- [ ] Self-hosted runner on the NAS; `golden-path-verification` switches to it, `schedule` and `workflow_dispatch` only → not yet created
- [ ] Reset the expired NAS login, owner action → not yet created
- [ ] Multi-arch image builds → not yet created

**AGENTS.md:** the two runner rules above probably belong in `AGENTS.md` §6 "Must
Never". `AGENTS.md` is not edited without maintainer instruction, so this is a proposal
for the owner.
