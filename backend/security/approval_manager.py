from dataclasses import dataclass


@dataclass(frozen=True)
class ApprovalRequest:
    action: str
    description: str
    target: str


def require_approval(request: ApprovalRequest) -> bool:
    """Ask for explicit interactive approval; default is rejection."""
    print(f"\nApproval required: {request.action}")
    print(request.description)
    print(f"Target: {request.target}")
    answer = input("Approve? [y/N] ").strip().lower()
    return answer == "y"
