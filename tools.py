import requests
from langchain_core.tools import tool


@tool
def get_exchange_rate(
    from_currency: str,
    to_currency: str
) -> float:
    """Get the latest available exchange rate between two
    currencies using their three-letter currency codes,
    such as USD, INR, EUR or GBP."""

    from_currency = from_currency.upper()
    to_currency = to_currency.upper()

    url = f"https://open.er-api.com/v6/latest/{from_currency}"

    response = requests.get(url, timeout=10)
    response.raise_for_status()

    data = response.json()

    if data.get("result") != "success":
        raise ValueError("Failed to fetch exchange rates")

    if to_currency not in data["rates"]:
        raise ValueError("Unsupported target currency")

    return data["rates"][to_currency]


@tool
def convert_currency(
    amount: float,
    exchange_rate: float
) -> float:
    """Convert a currency amount using the given exchange rate."""

    return round(amount * exchange_rate, 2)