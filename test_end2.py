
import urllib.request
import urllib.error
import json

# API endpoint
url = "http://127.0.0.1:5000/transfers"

# Transfer information
data = {
    "customerId": 1,
    "recipientId": 1,
    "amount": 10000
}

# Convert Python dictionary to JSON
json_data = json.dumps(data).encode("utf-8")

# Create POST request
request = urllib.request.Request(
    url,
    data=json_data,
    headers={
        "Content-Type": "application/json"
    },
    method="POST"
)

# Send request
try:

    with urllib.request.urlopen(request) as response:

        print("Status Code:", response.status)

        result = json.loads(response.read().decode("utf-8"))

        print("Response:")
        print(json.dumps(result, indent=4))

except urllib.error.HTTPError as error:

    print("Status Code:", error.code)

    print("Error:")
    print(error.read().decode("utf-8"))

except urllib.error.URLError as error:

    print("Connection Error:", error.reason)
