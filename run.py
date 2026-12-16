"""
run.py — Start KiranaGuard on 0.0.0.0:8000 so multiple devices on the same Wi-Fi/LAN
can access the app simultaneously.
"""

import uvicorn
from src.server.auth import get_lan_urls

if __name__ == "__main__":
    port = 8000
    print("\n=== KiranaGuard Multi-Device Server ===")
    print(f"Local URL:  http://127.0.0.1:{port}")
    for url in get_lan_urls(port=port):
        print(f"LAN URL:    {url}  (open on phone / tablet / other PC)")
    print("=======================================\n")
    uvicorn.run("src.server.app:app", host="0.0.0.0", port=port, reload=True)
