# Financial Infrastructure & OpenShift GitOps Platform (`fin-infra-gitops-platform`)

Production-style DevSecOps and Infrastructure-as-Code reference architecture designed for regulated banking workloads (PCI-DSS / RBI compliance).

## Architecture Overview
- **Infrastructure as Code (`terraform/`):** Reusable modules for OpenStack (Nova, Neutron OVN, LUKS-encrypted Cinder volumes) and Proxmox VE (VMware ESXi migration target).
- **Python Platform Automation (`python-automation/`):** Unit-tested Python CLI tools for OpenStack quota capacity auditing and static PCI-DSS/RBI compliance scanning.
- **OpenShift GitOps & App (`app/`, `app/open-shift-gitops/`):** FastAPI payment validation service packaged for OpenShift `restricted-v2` SCC (arbitrary UID, read-only root filesystem), deployed via Helm + ArgoCD, and gated by OPA Conftest policies.
- **CI/CD Pipelines (`.github/workflows/`):** Automated linting, Trivy CVE scanning, Checkov security validation, and policy enforcement on every push and pull request.

## Visual architecture

- [Animated 3D architecture flow](./architecture-flow.html)
- [Static architecture diagram](./architecture-diagram.svg)
- [Architecture and SOP notes](./architecture-and-sops.md)
- [Interview lab PDF](./interview-lab-guide.pdf)
