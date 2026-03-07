



from datetime import datetime
from src.model.compliance_request import ComplianceRequest
from src.model.policy_result import PolicyResult


class CallAttemptPolicy: 

    def check(self, compliance_request: ComplianceRequest) -> PolicyResult:
        
        "Max 3 callback attempts per prospect within any 7-day period"
        if compliance_request.number_of_attempts > 3:
            return PolicyResult(
                is_compliant=False,
                policy_name="CallAttemptPolicy",
                reason="Max 3 callback attempts per prospect within any 7-day period"
            )
        return PolicyResult(
            is_compliant=True,
            policy_name="CallAttemptPolicy",
            reason="Max 3 callback attempts per prospect within any 7-day period"
        )