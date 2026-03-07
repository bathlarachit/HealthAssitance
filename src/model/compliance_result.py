

from typing import List
from pydantic import BaseModel, Field

from src.model.policy_result import PolicyResult


class ComplianceResult(BaseModel):
    is_compliant: bool = Field(description="Whether the compliance is compliant", default=True)
    policy_results: List[PolicyResult] = Field(description="The results of the policies", default=[])