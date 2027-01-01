from models import ToolResult
from tools.eligibility_check import EligibilityCheck


class ReturnAction:

    def __init__(self, eligibility: EligibilityCheck):
        self.eligibility = eligibility

    def create_return(self, order_id: str) -> ToolResult:

        # The model can call this tool without checking eligibility first,
        # so the policy is enforced here as well.
        result = self.eligibility.check_eligibility(order_id)

        if not result.status:
            return result

        order = result.data

        return_data = {
            "order_id": order.order_id,
            "customer_id": order.customer_id,
            "return_status": "initiated",
            "pickup_required": True,
            "reverse_pickup": True,
            "pickup_attempts": 2
        }

        return ToolResult(
            status=True,
            message="Return request initiated successfully.",
            data=return_data
        )