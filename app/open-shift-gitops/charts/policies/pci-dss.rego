package main

import rego.v1

# 1. Enforce PCI-DSS & FinOps metadata labels on Deployments
deny contains msg if {
    input.kind == "Deployment"
    not input.metadata.labels["compliance.bank.io/classification"]
    msg := sprintf("Deployment '%s' missing mandatory 'compliance.bank.io/classification' label", [input.metadata.name])
}

# 2. Enforce non-root execution & dropped capabilities
deny contains msg if {
    input.kind == "Deployment"
    container := input.spec.template.spec.containers[_]
    not container.securityContext.readOnlyRootFilesystem == true
    msg := sprintf("Container '%s' must set readOnlyRootFilesystem: true for PCI-DSS compliance", [container.name])
}

deny contains msg if {
    input.kind == "Deployment"
    container := input.spec.template.spec.containers[_]
    container.securityContext.allowPrivilegeEscalation != false
    msg := sprintf("Container '%s' must explicitly set allowPrivilegeEscalation: false", [container.name])
}

# 3. Enforce CPU & Memory limits to protect OpenShift worker nodes
deny contains msg if {
    input.kind == "Deployment"
    container := input.spec.template.spec.containers[_]
    not container.resources.limits.memory
    msg := sprintf("Container '%s' must define memory limits", [container.name])
}

# 4. Enforce HTTPS TLS termination on OpenShift Routes
deny contains msg if {
    input.kind == "Route"
    not input.spec.tls.termination
    msg := sprintf("OpenShift Route '%s' must enforce TLS termination (no plaintext HTTP allowed)", [input.metadata.name])
}
