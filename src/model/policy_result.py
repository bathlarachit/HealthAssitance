from pydantic import BaseModel, Field


class PolicyResult(BaseModel):
    is_compliant: bool = Field(description="Whether the policy is compliant", default=True)
    policy_name: str
    reason: str = Field(description="The reason for the policy result", default="")

   