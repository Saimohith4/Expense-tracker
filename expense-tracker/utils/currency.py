def get_currency_symbol(code: str) -> str:
    return {
        "INR": "₹",
        "USD": "$",
        "EUR": "€",
    }.get(code, "₹")
