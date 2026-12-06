# Plan: k3s-lan as a usable dev-test cluster

Issue: [#2770](https://github.com/paruff/fawkes/issues/2770). Decision: [ADR-041](../../adr/ADR-041-lan-k3s-cluster.md).

## Fix: ingress-nginx never Ready on the lab VM

containerd's default AppArmor profile denies nginx's reload signal on the Ubuntu 26.04 Lima VM
(`apparmor=DENIED operation=signal signal=hup`), so the controller never turns Ready, the admission webhook has no
endpoints and Argo CD cannot diff `tekton`, `prometheus-stack` or `python-fawkes-path`. The lab copy
(`platform/lab/ingress-nginx-application.yaml`, the one the `lab-platform` ApplicationSet follows) sets
`appArmorProfile: Unconfined` on the controller container. The AKS copy in `platform/apps/` is untouched.

## Verification Strategy

- `helm template` of chart 4.15.1 with the values before and after differs only by the added `appArmorProfile`.
- After sync: both controller pods Ready, all Argo CD Applications Synced and Healthy, `make test-live-lan` passes.
