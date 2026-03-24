"""
Tool functions for the Bookly support agent.
Each function returns a dict that gets serialized to JSON for the API.
"""

import random
from mock_data import ORDERS, POLICIES


def lookup_order(order_id: str = None, customer_email: str = None) -> dict:
    """
    Look up order by order_id OR customer_email.
    - If order_id: return that specific order or error.
    - If customer_email: return ALL orders for that email or error.
    - If neither: return error.
    """
    if order_id:
        order = ORDERS.get(order_id)
        if order:
            return order
        return {"error": f"Order '{order_id}' not found. Please check the order ID and try again."}

    if customer_email:
        customer_orders = [
            order for order in ORDERS.values()
            if order["customer_email"].lower() == customer_email.lower()
        ]
        if customer_orders:
            # Return all matching orders — the LLM will present them to the
            # customer and ask which one they need help with. This keeps the
            # tool simple (no disambiguation logic) and lets the conversational
            # layer handle the ambiguity naturally.
            return {"orders": customer_orders, "count": len(customer_orders)}
        return {"error": f"No orders found for email '{customer_email}'."}

    return {"error": "Please provide an order ID or customer email to look up an order."}


def initiate_return(order_id: str, reason: str) -> dict:
    """
    Initiate a return for a given order.
    Checks that the order exists and is eligible for return.
    """
    order = ORDERS.get(order_id)
    if not order:
        return {"success": False, "reason": f"Order '{order_id}' not found."}

    if not order.get("return_eligible"):
        # Give a specific reason based on order status
        if order["status"] == "cancelled":
            explanation = "This order was cancelled and cannot be returned."
        elif order["status"] == "processing":
            explanation = "This order is still being processed and hasn't shipped yet. You can cancel it instead."
        elif order["status"] == "shipped":
            explanation = "This order is currently in transit. Please wait until delivery to initiate a return."
        else:
            explanation = "This order is outside the 30-day return window."
        return {"success": False, "reason": f"Order is not eligible for return. {explanation}"}

    return_id = f"RET-{random.randint(10000, 99999)}"
    return {
        "success": True,
        "return_id": return_id,
        "order_id": order_id,
        "message": f"Return {return_id} has been initiated for order {order_id}. "
                   f"You will receive a return shipping label at {order['customer_email']} shortly.",
        "refund_estimate": "5-7 business days after we receive the returned item",
    }


def get_policy(topic: str) -> dict:
    """
    Retrieve policy information by topic.
    Normalizes input to handle variations in casing/whitespace.
    """
    normalized = topic.strip().lower().replace(" ", "_")
    policy_text = POLICIES.get(normalized)
    if policy_text:
        return {"topic": normalized, "policy": policy_text}
    available = ", ".join(POLICIES.keys())
    return {"error": f"No policy found for '{topic}'. Available topics: {available}"}
