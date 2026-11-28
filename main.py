import requests

BASE_URL = "http://127.0.0.1:5000"

results = []  # (check name, expected status, actual status, status text)


def check(name, expected, response):
    results.append((name, expected, response.status_code, response.reason))
    print(f"{name}: expected {expected}, got {response.status_code} {response.reason}")


try:
    # GET /orders -> 200
    response = requests.get(f"{BASE_URL}/orders")
    check("GET /orders", 200, response)

    # GET /orders/<id> -> 200
    response = requests.get(f"{BASE_URL}/orders/1")
    check("GET /orders/1", 200, response)

    # Error handling (404): order that does not exist
    response = requests.get(f"{BASE_URL}/orders/9999")
    if response.status_code == 404:
        print("Handled 404 error:", response.json()["error"])
    check("GET /orders/9999", 404, response)

    # POST /orders -> 201
    response = requests.post(f"{BASE_URL}/orders", json={"item": "Sinigang", "paid": False})
    check("POST /orders", 201, response)
    new_id = response.json()["order_id"]

    # Error handling (400): POST with a blank item
    response = requests.post(f"{BASE_URL}/orders", json={"item": ""})
    if response.status_code == 400:
        print("Handled 400 error:", response.json()["error"])
    check("POST /orders (blank item)", 400, response)

    # PATCH /orders/<id> -> 200
    response = requests.patch(f"{BASE_URL}/orders/{new_id}", json={"paid": True})
    check(f"PATCH /orders/{new_id}", 200, response)

    # Error handling (400): PATCH with an invalid paid value
    response = requests.patch(f"{BASE_URL}/orders/{new_id}", json={"paid": "yes"})
    if response.status_code == 400:
        print("Handled 400 error:", response.json()["error"])
    check(f"PATCH /orders/{new_id} (invalid paid)", 400, response)

    # DELETE /orders/<id> -> 200
    response = requests.delete(f"{BASE_URL}/orders/{new_id}")
    check(f"DELETE /orders/{new_id}", 200, response)

    # Error handling (404): delete an order that does not exist
    response = requests.delete(f"{BASE_URL}/orders/9999")
    check("DELETE /orders/9999", 404, response)

except requests.exceptions.ConnectionError:
    print("Cannot connect to the API. Is the partner's app running?")

# Summary report
print("\n--- SUMMARY REPORT ---")
passed = 0
for name, expected, got, reason in results:
    result = "PASS" if expected == got else "FAIL"
    passed += result == "PASS"
    print(f"{name:<32} expected {expected}  got {got} {reason:<12} {result}")
print(f"{passed}/{len(results)} checks passed")
