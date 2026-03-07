

from compilance.call_attempt_policy import CallAttemptPolicy
from compilance.call_back_timings import CallBackTimings
from compilance.call_consent_policy import CallConsentPolicy
from compilance.do_not_call_back_policy import DoNotCallBackPolicy
from src.model.compliance_request import ComplianceRequest
from src.model.compliance_result import ComplianceResult




policies = [CallAttemptPolicy(), CallBackTimings(), CallConsentPolicy(), DoNotCallBackPolicy()]

class ComplianceCheck:

    def __init__(self):
        self.policies = policies

    def check(self, compliance_request: ComplianceRequest) -> ComplianceResult:
        for policy in self.policies:
            policy_result = policy.check(compliance_request)
            if not policy_result.is_compliant:
                return ComplianceResult(is_compliant=False, policy_results=[policy_result])
        return ComplianceResult(is_compliant=True, policy_results=[])

