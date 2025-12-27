import httpx

url = "http://localhost:8001/api/users/register"
data = {"username": "debuguser"}

try:
    with httpx.Client(timeout=10.0) as client:
        response = client.post(url, json=data)
        print(f"Status: {response.status_code}")
        print(f"Headers: {response.headers}")
        print(f"Content: {response.text}")
        print(f"JSON: {response.json()}")
except Exception as e:
    print(f"Error: {e}")
    import traceback
    traceback.print_exc()
