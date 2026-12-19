"""
Static Terraform HCL / Plan scanner enforcing banking PCI-DSS & RBI guardrails:
1. Blocks unrestricted 0.0.0.0/0 ingress rules.
2. Ensures Cinder block volumes specify encrypted volume types.
3. Ensures mandatory compliance metadata tags are present.
"""
import pathlib
import sys
import re
from typing import List


def scan_terraform_directory(tf_dir: str) -> List[str]:
    violations: List[str] = []
    base_path = pathlib.Path(tf_dir)

    for tf_file in base_path.rglob("*.tf"):
        content = tf_file.read_text(encoding="utf-8")

        if re.search(r'remote_ip_prefix\s*=\s*"0\.0\.0\.0/0"', content):
            violations.append(
                f"[PCI-DSS-NET-01] Unrestricted ingress (0.0.0.0/0) found in {tf_file}"
            )

        if "openstack_blockstorage_volume_v3" in content and "Encrypted" not in content:
            violations.append(
                f"[PCI-DSS-ENC-02] Unencrypted Cinder volume type detected in {tf_file}"
            )

        if (
            "openstack_compute_instance_v2" in content
            and "DataClassification" not in content
            and "var.compliance_tags" not in content
        ):
            violations.append(
                f"[RBI-GOV-03] Missing DataClassification metadata tag in {tf_file}"
            )

    return violations


if __name__ == "__main__":
    target = sys.argv[1] if len(sys.argv) > 1 else "terraform"
    issues = scan_terraform_directory(target)
    if issues:
        for issue in issues:
            print(f"FAIL: {issue}")
        sys.exit(1)
    print("PASS: All Terraform modules passed PCI-DSS & RBI static checks.")
