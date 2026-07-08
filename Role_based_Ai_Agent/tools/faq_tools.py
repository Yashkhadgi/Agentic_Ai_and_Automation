"""
tools/faq_tools.py — Simple keyword-based FAQ search.

In a real app this could query a vector DB. Here we use a Python
dictionary of common Q&A pairs to keep things learnable.

Tool call format the AI produces:
    TOOL_CALL: faq_search | query="how do I reset my password"
"""

# ── FAQ Knowledge Base ────────────────────────────────────────────────────────
# Each entry is a dict with "keywords" and "answer".
# The search scores entries by how many keywords appear in the user query.

FAQ_DATABASE = [
    {
        "keywords": ["reset", "password", "forgot", "login", "sign in"],
        "question": "How do I reset my password?",
        "answer": (
            "To reset your password: "
            "1. Click 'Forgot Password' on the login page. "
            "2. Enter your registered email address. "
            "3. Check your email for a reset link (valid for 1 hour). "
            "4. Click the link and set a new password."
        ),
    },
    {
        "keywords": ["refund", "money back", "cancel", "return"],
        "question": "How do I get a refund?",
        "answer": (
            "Refunds are processed within 5-7 business days. "
            "To request one: Go to Orders → select the order → click 'Request Refund'. "
            "You'll receive a confirmation email once approved."
        ),
    },
    {
        "keywords": ["billing", "charge", "invoice", "payment", "card"],
        "question": "How does billing work?",
        "answer": (
            "We charge monthly on the date you signed up. "
            "Invoices are emailed automatically and available under Account → Billing. "
            "We accept all major credit/debit cards and PayPal."
        ),
    },
    {
        "keywords": ["account", "delete", "close", "deactivate"],
        "question": "How do I delete my account?",
        "answer": (
            "To delete your account: Settings → Account → Delete Account. "
            "This action is irreversible. All your data will be removed within 30 days. "
            "Open tickets will be closed automatically."
        ),
    },
    {
        "keywords": ["plan", "upgrade", "downgrade", "subscription", "pricing"],
        "question": "How do I change my subscription plan?",
        "answer": (
            "Go to Settings → Subscription to upgrade or downgrade. "
            "Changes take effect at the start of your next billing cycle. "
            "Upgrading gives you immediate access to higher-tier features."
        ),
    },
    {
        "keywords": ["contact", "support", "human", "agent", "talk", "call"],
        "question": "How do I contact a human support agent?",
        "answer": (
            "You can reach our support team by: "
            "1. Opening a ticket (fastest — average response: 2 hours). "
            "2. Live chat (available Mon–Fri, 9am–6pm UTC). "
            "3. Email: support@example.com"
        ),
    },
    {
        "keywords": ["slow", "performance", "lag", "speed", "loading"],
        "question": "The app is slow — what can I do?",
        "answer": (
            "Try these steps: "
            "1. Clear browser cache and cookies. "
            "2. Disable browser extensions. "
            "3. Try a different browser or device. "
            "4. Check our status page at status.example.com for outages."
        ),
    },
]


def faq_search(query: str) -> dict:
    """
    Search the FAQ knowledge base for the most relevant answer.

    Args:
        query: The user's question as a plain string.

    Returns:
        Dict with the best matching answer or a fallback message.
    """
    query_lower = query.lower()
    best_score = 0
    best_entry = None

    for entry in FAQ_DATABASE:
        # Score = number of keywords from this entry found in the query
        score = sum(1 for kw in entry["keywords"] if kw in query_lower)
        if score > best_score:
            best_score = score
            best_entry = entry

    if best_entry and best_score > 0:
        return {
            "success": True,
            "matched_question": best_entry["question"],
            "answer": best_entry["answer"],
            "confidence_score": best_score,
        }

    return {
        "success": False,
        "message": "No FAQ match found. Consider creating a support ticket for personalised help.",
    }
