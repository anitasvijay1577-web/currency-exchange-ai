import requests

url = "https://open.er-api.com/v6/latest/USD"

response = requests.get(url, timeout=10)

response.raise_for_status()

data = response.json()

print("Base currency:", data["base_code"])
print("Exchange rate:", data["rates"]["INR"])