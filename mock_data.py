"""
Mock database for Bookly customer support agent.
Contains order records and policy text used by tool functions.
"""

ORDERS = {
    "BK-10421": {
        "order_id": "BK-10421",
        "customer_email": "sarah.chen@email.com",
        "customer_name": "Sarah Chen",
        "items": [
            {"title": "Dune by Frank Herbert", "quantity": 1, "price": 14.99},
            {"title": "The Name of the Wind by Patrick Rothfuss", "quantity": 1, "price": 12.99},
        ],
        "total": 27.98,
        "status": "delivered",
        "tracking_number": "1Z999AA10123456784",
        "order_date": "2026-03-10",
        "delivery_date": "2026-03-15",
        "shipping_method": "standard",
        "return_eligible": True,
    },
    "BK-10422": {
        "order_id": "BK-10422",
        "customer_email": "sarah.chen@email.com",
        "customer_name": "Sarah Chen",
        "items": [
            {"title": "Project Hail Mary by Andy Weir", "quantity": 1, "price": 16.99},
        ],
        "total": 16.99,
        "status": "shipped",
        "tracking_number": "1Z999AA10198765432",
        "order_date": "2026-03-18",
        "delivery_date": None,
        "shipping_method": "expedited",
        "return_eligible": False,
    },
    "BK-10423": {
        "order_id": "BK-10423",
        "customer_email": "marcus.johnson@email.com",
        "customer_name": "Marcus Johnson",
        "items": [
            {"title": "Atomic Habits by James Clear", "quantity": 1, "price": 13.99},
            {"title": "Deep Work by Cal Newport", "quantity": 1, "price": 14.49},
            {"title": "The Pragmatic Programmer by David Thomas", "quantity": 1, "price": 39.99},
        ],
        "total": 68.47,
        "status": "delivered",
        "tracking_number": "1Z999AA10111222333",
        "order_date": "2026-01-15",
        "delivery_date": "2026-01-22",
        "shipping_method": "standard",
        "return_eligible": False,  # Delivered > 30 days ago
    },
    "BK-10424": {
        "order_id": "BK-10424",
        "customer_email": "emily.watson@email.com",
        "customer_name": "Emily Watson",
        "items": [
            {"title": "The Great Gatsby by F. Scott Fitzgerald", "quantity": 2, "price": 9.99},
        ],
        "total": 19.98,
        "status": "processing",
        "tracking_number": None,
        "order_date": "2026-03-20",
        "delivery_date": None,
        "shipping_method": "standard",
        "return_eligible": False,
    },
    "BK-10425": {
        "order_id": "BK-10425",
        "customer_email": "marcus.johnson@email.com",
        "customer_name": "Marcus Johnson",
        "items": [
            {"title": "Educated by Tara Westover", "quantity": 1, "price": 11.99},
        ],
        "total": 11.99,
        "status": "cancelled",
        "tracking_number": None,
        "order_date": "2026-03-12",
        "delivery_date": None,
        "shipping_method": "standard",
        "return_eligible": False,
    },
    "BK-10426": {
        "order_id": "BK-10426",
        "customer_email": "emily.watson@email.com",
        "customer_name": "Emily Watson",
        "items": [
            {"title": "Becoming by Michelle Obama", "quantity": 1, "price": 15.99},
            {"title": "Where the Crawdads Sing by Delia Owens", "quantity": 1, "price": 12.49},
        ],
        "total": 28.48,
        "status": "delivered",
        "tracking_number": "1Z999AA10144455566",
        "order_date": "2026-03-08",
        "delivery_date": "2026-03-14",
        "shipping_method": "expedited",
        "return_eligible": True,
    },
}

POLICIES = {
    "returns": (
        "Bookly accepts returns within 30 days of delivery for a full refund. "
        "Items must be in original condition. Digital purchases (e-books, audiobooks) "
        "are non-refundable once downloaded. To initiate a return, contact support with "
        "your order number. Refunds are processed within 5-7 business days after we "
        "receive the returned item."
    ),
    "shipping": (
        "Standard shipping (5-7 business days): Free on orders over $25, otherwise $4.99. "
        "Expedited shipping (2-3 business days): $9.99. Overnight shipping: $19.99. "
        "We ship to all 50 US states. International shipping is not currently available."
    ),
    "password_reset": (
        "To reset your password, click 'Forgot Password' on the login page. "
        "You'll receive a reset link at your registered email within 5 minutes. "
        "The link expires after 24 hours. If you don't receive the email, check "
        "your spam folder or contact support."
    ),
    "account": (
        "You can update your email, shipping address, and payment methods in "
        "Account Settings. To delete your account, please contact support — "
        "this action is permanent and cannot be undone."
    ),
}
