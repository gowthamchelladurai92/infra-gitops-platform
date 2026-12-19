# Architecture & Standard Operating Procedures (SOPs)

## Architecture diagrams

- [Open the animated 3D architecture flow](architecture-flow.html)
- [Open the static architecture diagram](architecture-diagram.svg)

```mermaid
flowchart LR
    DEV[Developer] --> PR[GitHub pull request]
    PR --> CI[GitHub Actions\npytest, Trivy, Checkov, Conftest]
    CI --> GIT[main branch]
    GIT --> ARGO[Argo CD]
    ARGO --> OCP[OpenShift\nRoute + SCC]
    OCP --> APP[FastAPI payment service]

    TF[Terraform] --> OS[OpenStack\nNova, Neutron OVN, Cinder]
    TF --> PVE[Proxmox VE\nVMware migration]
    OS --> OCP

    SEC[OPA, NetworkPolicy,\nlogging, audit] -. controls .-> APP
    SEC -. controls .-> OS
```

## 1. Hybrid Virtualization Strategy (OpenStack + VMware-to-Proxmox Migration)
- **OpenShift Infrastructure Layer:** Provisioned on OpenStack (`Nova` compute, `Neutron` OVN private VLANs, and LUKS-encrypted `Cinder` block volumes) via modular Terraform.
- **Legacy Workload Migration:** Provides a repeatable Terraform module (`terraform/modules/proxmox-vm`) for migrating traditional workloads off VMware ESXi onto Proxmox VE with strict VLAN tagging (`vmbr0`) and host-level firewalling.

## 2. SOP: Pre-Deployment Capacity & Compliance Gate
1. **Quota Verification:** Before scaling OpenShift worker nodes, CI runs `python-automation/openstack_quota_auditor.py` to confirm Nova vCPU/RAM and Cinder storage headroom.
2. **Policy-as-Code Enforcement:**
   - Infrastructure changes must pass `Checkov` and `pci_compliance_scanner.py` (no `0.0.0.0/0` ingress, mandatory LUKS encryption, mandatory `DataClassification` metadata).
   - OpenShift manifests must pass OPA `Conftest` rules (`readOnlyRootFilesystem: true`, `allowPrivilegeEscalation: false`, TLS edge termination on OpenShift `Route`).

## 3. SOP: Zero-Downtime Release & Rollback (ArgoCD)
- Deployments use `RollingUpdate` (`maxUnavailable: 0`, `maxSurge: 1`) paired with `/healthz` readiness probes.
- In the event of degraded latency or elevated 5xx rates in Prometheus/Grafana, revert the Git commit in `main`; ArgoCD (`selfHeal: true`) automatically reconciles the cluster back to the previous known-good state.
