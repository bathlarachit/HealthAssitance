



from datetime import datetime
from src.model.compliance_request import ComplianceRequest
from src.model.policy_result import PolicyResult


class CallConsentPolicy: 

    def check(self, compliance_request: ComplianceRequest) -> PolicyResult:
        
        "Consent to call is required"
        if not compliance_request.consent_to_call:
            return PolicyResult(
                is_compliant=False,
                policy_name="CallConsentPolicy",
                reason="Consent to call is required"
            )
        return PolicyResult(
            is_compliant=True,
            policy_name="CallConsentPolicy",
            reason="Consent to call is not required"
        )