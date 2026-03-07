



from datetime import datetime, time
from src.model.compliance_request import ComplianceRequest
from src.model.policy_result import PolicyResult


class CallBackTimings: 


    def check(self, compliance_request: ComplianceRequest) -> PolicyResult:
        
        "Calls only between 8 AM - 10:30 PM in prospect's timezone"
        proposed_time = compliance_request.proposed_time.time()
        if proposed_time < time(8, 0) or proposed_time > time(21, 0):
            return PolicyResult(
                is_compliant=False,
                policy_name="CallBackTimings",
                reason="Call is not between 8 AM - 10:30 PM in prospect's timezone"
            )
        return PolicyResult(
            is_compliant=True,
            policy_name="CallBackTimings",
            reason="Call is between 8 AM - 10:30 PM in prospect's timezone"
        )