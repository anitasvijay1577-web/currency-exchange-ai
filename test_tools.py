from tools import get_exchange_rate, convert_currency

from_currency = input("Enter source currency: ")
to_currency = input("Enter target currency: ")
amount = float(input("Enter amount: "))

rate = get_exchange_rate.invoke({
    "from_currency": from_currency,
    "to_currency": to_currency
})

result = convert_currency.invoke({
    "amount": amount,
    "exchange_rate": rate
})

print("Exchange rate:", rate)
print("Converted amount:", result, to_currency.upper())