# Infra, OpenShift, GitOps and DevSecOps Interview Lab Guide

![Hybrid Banking Platform Architecture](architecture-diagram.svg)

Interactive animated view: [architecture-flow.html](architecture-flow.html)

## 1. What this project demonstrates

This repository combines five interview areas:

1. FastAPI microservice development.
2. Docker and container security.
3. Terraform for OpenStack and Proxmox infrastructure.
4. OpenShift, Helm, Routes, Security Context Constraints, and Argo CD.
5. GitHub Actions, Trivy, Checkov, pytest, and policy-as-code.

The payment API is a learning application, not real banking software. Do not connect it
to payment networks or use sample account data in a real PCI environment.

Repository entry points:

- Animated architecture: `docs/architecture-flow.html`
- Static architecture: `docs/architecture-diagram.svg`
- Application: `app/main.py`
- Container: `app/Dockerfile`
- Helm chart: `app/open-shift-gitops/charts/payment-service`
- Argo CD application: `app/open-shift-gitops/charts/argocd/application.yaml`
- OpenStack module: `terraform/modules/openstack-compute`
- Proxmox module: `terraform/modules/proxmox-vm`
- Python automation: `python-automation`
- CI workflows: `.github/workflows`
- Architecture/SOP: `docs/architecture-and-sops.md`

## 2. Current free local lab

Use Docker Desktop and the following commands.

```bash
cd /Users/gowthan/Projects/infra-gitops-platform

python3 -m pip install -r app/requirements.txt
python3 -m pytest -v app/test_main.py

docker build -t payment-service:local ./app
docker run --rm -d --name payment-api -p 8080:8080 payment-service:local

curl http://127.0.0.1:8080/healthz
curl -H 'Content-Type: application/json' \
  -d '{"account_id":"ACC12345678","amount":1500,"currency":"INR"}' \
  http://127.0.0.1:8080/api/v1/payments/validate

docker rm -f payment-api
```

Expected health response:

```json
{"status":"healthy","env":"prod"}
```

Expected normal payment status: `APPROVED`.

Expected INR payment above 500000: `HOLD_FOR_AML_REVIEW`.

Test validations include:

- Account ID: 8-20 characters.
- Amount: greater than zero and at most 1000000.
- Currency: only `INR`, `USD`, or `EUR`.

Do not remove input validation and pass raw values to a database or external payment
provider in a production design.

## 3. Add Kubernetes locally

Docker Desktop Kubernetes is a good first step. Enable it in Docker Desktop settings.
Then:

```bash
kubectl get nodes
kubectl apply -f -
```

Kind is another free option:

```bash
brew install kind kubernetes-cli
kind create cluster --name interview-lab
kubectl cluster-info
kubectl get nodes
```

Use Kubernetes locally to learn Pods, Deployments, Services, Secrets, ConfigMaps,
ingress/network policy, resource requests, probes, RBAC, and scheduling.

Do not use Docker Desktop Kubernetes for a production-capacity test. It is not OpenShift
and it will not validate all SCC, Route, or Operator behavior.

## 4. Run OpenShift locally

The most direct free lab is OpenShift Local (formerly Red Hat CodeReady Containers).

Requirements:

- macOS with hardware virtualization enabled.
- Sufficient CPU and memory; 16 GB RAM is practical, 32 GB is better.
- Red Hat account for pull secrets and entitlement data.
- OpenShift Local license terms accepted.
- 100 GB or more free disk is recommended.

Typical process:

1. Register at Red Hat Hybrid Cloud Console.
2. Download OpenShift Local for macOS.
3. Create a pull secret.
4. Start:

```bash
crc setup
crc start
eval $(crc oc-env)
oc login -u developer https://api.crc.testing:6443
```

Log in as `kubeadmin` if testing cluster administration.

Create and inspect the namespace:

```bash
oc new-project banking-payments-prod
oc project banking-payments-prod
oc get scc
```

OpenShift Local is a developer environment. It is not a full multi-node platform test
and should not be presented as production evidence.

## 5. Deploy the Helm chart

Install Helm:

```bash
brew install helm
helm lint app/open-shift-gitops/charts/payment-service
helm template payment-service \
  app/open-shift-gitops/charts/payment-service \
  >/tmp/payment-rendered.yaml
kubectl apply -f /tmp/payment-rendered.yaml
```

Important Helm parameters:

- `replicaCount`: number of pod replicas.
- `image.repository`: registry and image name.
- `image.tag`: immutable image version or digest.
- `image.pullPolicy`: `IfNotPresent`, `Always`, or `Never`.
- `service.port`: application service port.
- `route.enabled`: creates an OpenShift Route.
- `route.host`: externally visible hostname.
- `route.tls.termination`: `edge`, `passthrough`, or `reencrypt`.
- `resources.requests.cpu/memory`: scheduling and autoscaling baseline.
- `resources.limits.cpu/memory`: maximum resources.

Best practices:

- Use a released tag or SHA, not `latest`.
- Set CPU/memory requests and limits.
- Use two or more replicas for availability.
- Set `maxUnavailable: 0` and `maxSurge: 1` for zero-downtime updates.
- Run read-only, non-root containers.
- Drop Linux capabilities.
- Mount writable directories only where required.
- Never place passwords in `values.yaml`.

Do not:

- Set `hostNetwork: true` just to expose a Pod.
- Run privileged containers.
- Use `0.0.0.0/0` except when a real public endpoint requires it.
- Store private registry credentials in Git.
- Assume a Route is available on standard Kubernetes.

## 6. OpenShift route and security concepts

Example route parameters:

```yaml
tls:
  termination: edge
  insecureEdgeTerminationPolicy: Redirect
```

An edge Route terminates TLS at the OpenShift router and forwards HTTP to the Service.
For more sensitive traffic, use end-to-end or re-encrypt TLS and validate certificates.

Inspect and test:

```bash
oc get route,service,pods
oc get pod -o wide
oc describe pod <pod-name>
oc logs deploy/payment-service
oc port-forward service/payment-service 8080:8080
curl http://127.0.0.1:8080/healthz
```

OpenShift SCC differs from Kubernetes Pod Security Admission. A container should be
designed for `restricted-v2`: non-root UID, no privilege escalation, dropped
capabilities, and a read-only root filesystem.

## 7. Argo CD GitOps

GitOps means Git is the desired state and a controller reconciles the cluster.

Install the OpenShift GitOps Operator with the OperatorHub UI, or use a lab-specific
manifest. Then inspect:

```bash
oc get applications.argoproj.io -n openshift-gitops
oc get applicationset -n openshift-gitops
oc get pods -n openshift-gitops
```

The repository application is:

- Repository: `gowthamchelladurai92/infra-gitops-platform`
- Branch: `main`
- Helm path: `app/open-shift-gitops/charts/payment-service`
- Destination namespace: `banking-payments-prod`
- `prune: true`: delete resources removed from Git.
- `selfHeal: true`: correct manual cluster drift.

Do not enable prune in an unknown production namespace without a rollback and a dry run.
Do not give Argo CD cluster-admin if namespace-scoped permissions are sufficient.

GitOps rollback:

```bash
git revert <bad-commit>
git push origin main
```

Argo CD should reconcile the previous version. Verify rollout:

```bash
oc rollout status deployment/payment-service -n banking-payments-prod
oc get pods -n banking-payments-prod
```

## 8. Proxmox free lab

Proxmox Virtual Environment is free for community use. It can be run on a spare physical
server or a machine with nested virtualization. A production plan should account for
community subscriptions, backup policy, support requirements, and hardware compatibility.

Minimum hardware experiment:

- CPU with virtualization support.
- 16 GB RAM minimum; 32 GB is better.
- 256 GB SSD or more.
- Separate management and VM networks if testing VLANs.

Create a Linux/Windows template, then map the Terraform module:

- `target_node`: Proxmox node name.
- `template_vm_id`: VM template ID.
- `vm_name_prefix`: generated VM name prefix.
- `cpu_cores`: vCPU count.
- `memory_mb`: RAM in MB.
- `vlan_tag`: VLAN ID; use a valid segregated VLAN.

Example API/config:

```hcl
module "legacy_core_migrated_vm" {
  source         = "../../modules/proxmox-vm"
  vm_name_prefix = "core-ledger-db"
  target_node    = "pve-node-01"
  template_vm_id = 9000
  cpu_cores      = 4
  memory_mb      = 8192
  vlan_tag       = 205
}
```

Before Terraform:

```bash
export PROXMOX_VE_ENDPOINT="https://proxmox.example:8006/"
export PROXMOX_VE_API_TOKEN="terraform@pve!terraform=secret"

terraform -chdir=terraform/environments/prod-banking init
terraform -chdir=terraform/environments/prod-banking plan
```

Use environment variables for credentials. Never commit an API token or `terraform.tfvars`
containing secrets.

Do not point this module at real production Proxmox as a learning exercise without
snapshots, maintenance windows, network isolation, and approval.

## 9. OpenStack free lab

For learning, use DevStack or MicroStack on a disposable Ubuntu virtual machine or server.
DevStack is suitable for code-level learning, not production.

Current module parameters:

- `cluster_name`: worker naming prefix.
- `instance_count`: number of Nova instances.
- `flavor_name`: Nova CPU/RAM shape.
- `image_name`: RHCOS or testing image name.
- `network_name`: Neutron network name.
- `cinder_volume_size_gb`: volume size.
- `compliance_tags`: metadata tags.

Example OpenStack credentials:

```bash
export OS_AUTH_URL="https://openstack.example/v3"
export OS_PROJECT_NAME="ocp-fin-prod"
export OS_USERNAME="terraform-user"
export OS_PASSWORD="replace-me"
export OS_REGION_NAME="RegionOne"
export OS_USER_DOMAIN_NAME="Default"
export OS_PROJECT_DOMAIN_NAME="Default"
```

Use an application credential or cloud file instead of a long-lived password.
Never commit `clouds.yaml` containing secrets.

Typical checks:

```bash
openstack network list
openstack volume type list
openstack image list
openstack flavor list
openstack server list
openstack security group rule list
```

Terraform:

```bash
terraform fmt -check -recursive terraform
terraform -chdir=terraform/environments/prod-banking init
terraform -chdir=terraform/environments/prod-banking plan
terraform -chdir=terraform/environments/prod-banking validate
```

Do not run `apply` until provider credentials, quotas, network names, flavor names,
image names, and volumes types are confirmed.

Key capacity formulas:

- Required vCPU = requested worker count x worker flavor vCPU.
- Required RAM = requested worker count x worker flavor RAM.
- Required storage = worker count x persistent volume size plus etcd/registry overhead.
- Available quota = quota limit - current usage.

The Python quota script is a demonstration with sample values. Replace sample quotas
with live OpenStack API values and separate warning/critical thresholds.

## 10. Terraform concepts

Core Terraform parameters:

- `required_version`: supported Terraform range.
- `required_providers`: provider source and version.
- `resource`: infrastructure object.
- `module`: reusable set of resources.
- `variable`: caller input.
- `output`: value returned by a module.
- `count`: indexed resource set.
- `for_each`: keyed resource set.
- `data`: read-only external lookup.
- `depends_on`: explicit dependency.

Best practices:

- Pin provider major/minor versions in `required_providers`.
- Store remote state in encrypted object storage.
- Enable state locking.
- Restrict state access.
- Use separate state per environment.
- Run `plan` and peer review before `apply`.
- Keep secrets out of state where possible.
- Add resource lifecycle protections for critical databases.

Do not:

- Commit `.terraform`, provider binaries, or credentials.
- Share a state file by email or Git.
- Use `terraform destroy` in production as a release rollback.
- Change immutable fields manually.
- Use broad `*` permissions for automation.

## 11. CI/CD and DevSecOps

Run the app gate:

```bash
python3 -m pip install -r app/requirements.txt
python3 -m pytest -v app/test_main.py

docker build -t payment-service:test ./app
docker run --rm -d -p 8080:8080 payment-service:test
curl http://127.0.0.1:8080/healthz
docker rm -f $(docker ps -q --filter ancestor=payment-service:test)
```

Run infrastructure automation:

```bash
python3 -m pip install -r python-automation/requirements.txt
PYTHONPATH=python-automation python3 -m pytest -v python-automation/tests
python3 python-automation/openstack_quota_auditor.py
python3 python-automation/pci_compliance_scanner.py terraform
```

Run Helm and policy:

```bash
brew install helm
helm lint app/open-shift-gitops/charts/payment-service
helm template payment-service app/open-shift-gitops/charts/payment-service \
  >/tmp/payment-rendered.yaml
```

Install Conftest and enforce the Rego policy:

```bash
brew install conftest
conftest test /tmp/payment-rendered.yaml \
  -p app/open-shift-gitops/charts/policies
```

Security gates:

- pytest: application behavior.
- Trivy: container OS/library vulnerabilities.
- Checkov: Terraform security misconfiguration.
- Conftest/Rego: manifest policy.
- Terraform fmt/validate: syntax and provider correctness.
- Helm lint/template: chart correctness.
- GitHub Actions: repeatable CI.

Do not set Trivy `exit-code: 0` for critical production findings. Do not `soft_fail`
Checkov in a required production gate. Use exceptions only through a documented
time-limited waiver.

## 12. Interview questions and strong answers

### OpenShift vs Kubernetes

OpenShift is Kubernetes plus opinionated integrations, security defaults, Operators,
Routes, registry, cluster tooling, and lifecycle management. Kubernetes provides the
core API and scheduling. OpenShift route objects are not Kubernetes-native ingress.

### How would you deploy safely?

Use Git as source of truth, CI tests and scans, immutable image tags, Helm chart
versioning, Argo CD or pipeline deployment, readiness/liveness probes, rolling
updates, progressive rollout, observability, and rollback.

### How does Argo CD differ from Jenkins?

Jenkins/pipelines execute imperative tasks. Argo CD is a declarative reconciliation
controller for Kubernetes desired state. They complement each other: CI builds and
scans, CD reconciles.

### How do you handle secrets?

Use External Secrets Operator or Sealed Secrets, an enterprise secrets manager,
short-lived credentials, least privilege, encryption at rest, rotation, audit logs,
and not Git. Do not replace real secret management with base64 ConfigMaps.

### How do you secure containers?

Use minimal base images, no root, read-only root filesystem, capability drops,
seccomp, resource limits, network policies, image scanning, signed/provenance
metadata, registry access control, and patching.

### How do you migrate VMware to Proxmox?

Inventory workloads and dependencies, validate network/VLAN/storage mappings,
remove vendor-specific dependencies, test backups and restore, migrate in waves,
run shadow monitoring, validate performance, then cut over with rollback.

### How do you provision OpenStack workers for OpenShift?

First check capacity and network. Then provision private networks, security groups,
encrypted volumes, RHCOS workers, and add them to the cluster. Store provider state,
tag resources, validate quotas, and use machine sets or lifecycle automation.

### What is PCI-DSS?

It is a standard for protecting cardholder data. For an interview project, demonstrate
network segmentation, encryption, least privilege, logging, vulnerability management,
and auditability. It is not enough to add labels and call the system compliant.

### What is RBI high-value transaction handling?

The sample code returns a hold status for high INR amounts. A real implementation
requires approved risk rules, AML/KYC integration, audit trails, approval workflows,
and regulatory/legal validation.

## 13. Missing items in the project

The repository still needs the following for a complete live demonstration:

1. Provider credentials and a real OpenStack/Proxmox backend.
2. Terraform environment variables and a remote state backend.
3. Real Nova, Cinder, Neutron, PVE, and RHCOS endpoints.
4. OpenShift cluster and pull secret.
5. GHCR image build and push from CI.
6. Registry permissions for `ghcr.io/gowthamchelladurai92/payment-service`.
7. Argo CD Operator installation and `core-banking` AppProject.
8. A real Route hostname for the OpenShift domain.
9. NetworkPolicy/ServiceMonitor/Grafana/Prometheus evidence.
10. External secrets and certificate management.
11. Database design and persistence for payment records.
12. Backup/restore and disaster recovery procedures.
13. Live quota API instead of sample quota values.
14. Image signature, SBOM, and provenance.
15. Threat modeling and incident response runbooks.

Do not claim end-to-end live PCI-DSS compliance based on static labels and scanners.
The project demonstrates controls and architecture; certification requires real
scope, evidence, audit, and organizational process.

## 14. Recommended 30-day preparation plan

### Week 1: Linux, containers, and application

- Practice Docker build/run/log/exec/inspect.
- Explain namespaces and cgroups.
- Complete all FastAPI tests.
- Debug a failing container.
- Practice Dockerfile security.

### Week 2: Kubernetes and OpenShift

- Run kind or Docker Desktop Kubernetes.
- Create Pod, Deployment, Service, ConfigMap, Secret.
- Add liveness/readiness, resources, and security context.
- Install OpenShift Local.
- Deploy and troubleshoot Helm.
- Understand Route, SCC, RBAC, Operators.

### Week 3: Terraform and virtualization

- Recreate the OpenStack module.
- Explain state, plan, apply, import, and rollback.
- Explain Nova, Neutron, Cinder, security groups.
- Build a Proxmox VM in a lab.
- Explain VLAN, virtual bridge, clone, firewall, and template.

### Week 4: GitOps and interview storytelling

- Run CI workflows.
- Use Trivy, Checkov, Conftest.
- Deploy with Argo CD.
- Revert a bad commit and prove self-healing.
- Record architecture diagrams and screenshots.
- Prepare an explanation for every YAML and Terraform parameter.

## 15. Demo script

Use this as a short interview demonstration:

1. Show the architecture diagram.
2. Run unit tests.
3. Build and run the container.
4. Explain the FastAPI validation and health endpoint.
5. Render and lint the Helm chart.
6. Show read-only root, non-root, capabilities, requests, limits, probes, and Route.
7. Explain the Argo CD desired-state flow.
8. Explain Terraform modules and provider state.
9. Explain OpenStack quota and Nova/Neutron/Cinder.
10. Explain Proxmox migration mapping and VLANs.
11. Explain PCI/RBI policy gates.
12. Demonstrate a rollback or simulated policy failure.
13. Clearly state what is simulated versus live.
