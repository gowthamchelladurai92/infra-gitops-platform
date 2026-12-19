from openstack_quota_auditor import QuotaStatus, evaluate_capacity
from pci_compliance_scanner import scan_terraform_directory


def test_quota_audit_passes_when_capacity_available():
    quotas = [
        QuotaStatus(resource="vCPUs", used=20, limit=64, requested=16),
        QuotaStatus(resource="Storage_GB", used=500, limit=2000, requested=360),
    ]
    result = evaluate_capacity(quotas)
    assert result["approved"] is True
    assert result["breaches"] == []


def test_quota_audit_fails_when_capacity_is_insufficient():
    quotas = [
        QuotaStatus(resource="vCPUs", used=60, limit=64, requested=16),
    ]
    result = evaluate_capacity(quotas)
    assert result["approved"] is False
    assert len(result["breaches"]) == 1


def test_pci_scanner_passes_hardened_modules():
    violations = scan_terraform_directory("terraform")
    assert violations == []


def test_pci_scanner_catches_open_cidr(tmp_path):
    bad_tf = tmp_path / "bad_sg.tf"
    bad_tf.write_text(
        'resource "openstack_networking_secgroup_rule_v2" "bad" {\n'
        ' direction = "ingress"\n'
        ' remote_ip_prefix = "0.0.0.0/0"\n'
        '}'
    )
    violations = scan_terraform_directory(str(tmp_path))
    assert any("PCI-DSS-NET-01" in v for v in violations)
