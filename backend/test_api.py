import urllib.request
import json

def test_api():
    try:
        # Login
        req = urllib.request.Request(
            'http://127.0.0.1:8000/api/auth/login/',
            data=json.dumps({"username":"admin","password":"admin123"}).encode('utf-8'),
            headers={'Content-Type': 'application/json'}
        )
        res = urllib.request.urlopen(req)
        token = json.loads(res.read().decode('utf-8'))['access']
        print(f"Token: {token[:10]}...")

        # Fetch sucursales
        req2 = urllib.request.Request(
            'http://127.0.0.1:8000/api/sucursales/',
            headers={'Authorization': f'Bearer {token}'}
        )
        res2 = urllib.request.urlopen(req2)
        print("Status Code:", res2.getcode())
        print("Response:", res2.read().decode('utf-8'))
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    test_api()
