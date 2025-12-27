import sys
sys.path.append('/Users/xingmo/workspace/py/my-os/meaningless-check-in/cli')

from api_client import APIClient

client = APIClient("http://localhost:8001")

try:
    result = client.register("directtest")
    print(f"Success: {result}")
except Exception as e:
    print(f"Error: {e}")
    import traceback
    traceback.print_exc()
