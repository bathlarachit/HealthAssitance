



from datetime import datetime
from src.model.compliance_request import ComplianceRequest
from src.model.policy_result import PolicyResult


class DoNotCallBackPolicy: 

    def __init__(self):
        self.numbers = set()

    def _add_number(self, number: str):
        self.numbers.add(number)


    def _check_number(self, number: str) -> bool:
        return number in self.numbers
    
    def check(self, compliance_request: ComplianceRequest) -> PolicyResult:
        if self._check_number(compliance_request.phone_number):
            return PolicyResult(
                is_compliant=False,
                policy_name="DoNotCallBackPolicy",
                reason="Number is on the Do Not Call registry"
            )
        return PolicyResult(
            is_compliant=True,
            policy_name="DoNotCallBackPolicy",
            reason="Number is not on the Do Not Call registry"
        )
        