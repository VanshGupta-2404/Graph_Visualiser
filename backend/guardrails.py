import re

DOMAIN_KEYWORDS = [
    "order", "delivery", "invoice", "payment", "product", "customer",
    "billing", "shipment", "material", "plant", "journal", "sales",
    "amount", "quantity", "date", "status", "flow", "trace"
]

BLOCKED_PATTERNS = [
    r"write.*(?:poem|story|essay)",
    r"who.*(?:president|prime minister|ceo)",
    r"weather|recipe|sports|movie",
    r"(?:capital|population) of",
]

def is_on_topic(query: str) -> bool:
    q = query.lower()
    # Block obvious off-topic patterns
    for pattern in BLOCKED_PATTERNS:
        if re.search(pattern, q):
            return False
    # Require at least one domain keyword
    return any(kw in q for kw in DOMAIN_KEYWORDS)

OFF_TOPIC_RESPONSE = (
    "This system is designed to answer questions about the supply chain "
    "dataset only (orders, deliveries, invoices, payments, products, customers). "
    "Please ask a question related to the dataset."
)
