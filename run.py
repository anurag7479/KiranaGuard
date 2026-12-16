"""
run.py — Start KiranaGuard with HTTPS on 0.0.0.0:8000 so multiple devices on the
same Wi-Fi/LAN can connect securely over TLS.

Pass `--http` (or set KG_HTTP=1) to fall back to plain HTTP if needed.
"""

from __future__ import annotations

import datetime
import ipaddress
import os
import sys
from pathlib import Path

import uvicorn
from cryptography import x509
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import rsa
from cryptography.x509.oid import NameOID

from src.server.auth import get_lan_ips, get_lan_urls

ROOT = Path(__file__).resolve().parent
CERTS_DIR = ROOT / "certs"
CERT_FILE = CERTS_DIR / "cert.pem"
KEY_FILE = CERTS_DIR / "key.pem"


def ensure_local_tls_cert() -> tuple[Path, Path]:
    """Generate a self-signed SAN TLS certificate for localhost + LAN IPs if missing."""
    if CERT_FILE.exists() and KEY_FILE.exists():
        return CERT_FILE, KEY_FILE

    CERTS_DIR.mkdir(parents=True, exist_ok=True)
    key = rsa.generate_private_key(public_exponent=65537, key_size=2048)

    subject = issuer = x509.Name(
        [
            x509.NameAttribute(NameOID.ORGANIZATION_NAME, "KiranaGuard Local"),
            x509.NameAttribute(NameOID.COMMON_NAME, "KiranaGuard Local HTTPS"),
        ]
    )

    san_list: list[x509.GeneralName] = [
        x509.DNSName("localhost"),
        x509.IPAddress(ipaddress.ip_address("127.0.0.1")),
    ]
    for ip in get_lan_ips():
        try:
            san_list.append(x509.IPAddress(ipaddress.ip_address(ip)))
        except ValueError:
            pass

    now = datetime.datetime.now(datetime.timezone.utc)
    cert = (
        x509.CertificateBuilder()
        .subject_name(subject)
        .issuer_name(issuer)
        .public_key(key.public_key())
        .serial_number(x509.random_serial_number())
        .not_valid_before(now - datetime.timedelta(minutes=5))
        .not_valid_after(now + datetime.timedelta(days=365))
        .add_extension(x509.SubjectAlternativeName(san_list), critical=False)
        .sign(key, hashes.SHA256())
    )

    KEY_FILE.write_bytes(
        key.private_bytes(
            encoding=serialization.Encoding.PEM,
            format=serialization.PrivateFormat.TraditionalOpenSSL,
            encryption_algorithm=serialization.NoEncryption(),
        )
    )
    CERT_FILE.write_bytes(cert.public_bytes(serialization.Encoding.PEM))
    return CERT_FILE, KEY_FILE


if __name__ == "__main__":
    port = int(os.getenv("PORT", "8000"))
    use_http = "--http" in sys.argv or os.getenv("KG_HTTP", "") == "1"

    if use_http:
        print("\n=== KiranaGuard Multi-Device Server (HTTP) ===")
        print(f"Local URL:  http://127.0.0.1:{port}")
        for url in get_lan_urls(port=port, scheme="http"):
            print(f"LAN URL:    {url}")
        print("==============================================\n")
        uvicorn.run("src.server.app:app", host="0.0.0.0", port=port, reload=True)
    else:
        cert, key = ensure_local_tls_cert()
        print("\n=== KiranaGuard Multi-Device Server (HTTPS) ===")
        print(f"Local URL:  https://127.0.0.1:{port}")
        for url in get_lan_urls(port=port, scheme="https"):
            print(f"LAN URL:    {url}  (open on phone / tablet / other PC)")
        print(f"TLS Cert:   {cert}")
        print("Note: First visit on a device will show a self-signed cert prompt; click Advanced -> Proceed.")
        print("===============================================\n")
        uvicorn.run(
            "src.server.app:app",
            host="0.0.0.0",
            port=port,
            reload=True,
            ssl_certfile=str(cert),
            ssl_keyfile=str(key),
        )
