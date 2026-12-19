"""
Audits OpenStack Nova (Compute) and Cinder (Storage) project quotas
prior to scaling OpenShift worker nodes to prevent mid-deployment failures.
"""
from dataclasses import dataclass
from typing import Dict, List


@dataclass
class QuotaStatus:
    resource: str
    used: int
    limit: int
    requested: int

    @property
    def available(self) -> int:
        return self.limit - self.used

    @property
    def is_sufficient(self) -> bool:
        return self.available >= self.requested


def evaluate_capacity(quotas: List[QuotaStatus]) -> Dict[str, object]:
    """Evaluates whether OpenStack project quotas can support requested scaling."""
    breaches = []
    for q in quotas:
        if not q.is_sufficient:
            breaches.append(
                f"{q.resource}: requested {q.requested}, but only {q.available} available "
                f"(used {q.used}/{q.limit})"
            )

    return {
        "approved": len(breaches) == 0,
        "breaches": breaches,
    }


if __name__ == "__main__":
    sample_quotas = [
        QuotaStatus(resource="vCPUs (Nova)", used=48, limit=64, requested=12),
        QuotaStatus(resource="RAM_GB (Nova)", used=192, limit=256, requested=48),
        QuotaStatus(resource="Storage_GB (Cinder)", used=1200, limit=2000, requested=360),
    ]
    result = evaluate_capacity(sample_quotas)
    print(f"Capacity Audit Result: {result}")
    if not result["approved"]:
        raise SystemExit(1)
