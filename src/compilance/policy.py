from typing import Protocol

from src.model.compliance_request import ComplianceRequest


class CompliancePolicy(Protocol): 

    def check(self, compliance_request: ComplianceRequest) -> bool:
            ...
