from pathlib import Path
from OpenSSL import crypto

CERT_FILE = "cert.pem"
KEY_FILE = "key.pem"

key = crypto.PKey()
key.generate_key(crypto.TYPE_RSA, 2048)

cert = crypto.X509()
cert.get_subject().CN = "irc.chat.twitch.tv"
cert.set_serial_number(1000)
cert.gmtime_adj_notBefore(0)
cert.gmtime_adj_notAfter(365 * 24 * 60 * 60)
cert.set_issuer(cert.get_subject())
cert.set_pubkey(key)
cert.sign(key, "sha256")

Path(CERT_FILE).write_bytes(
    crypto.dump_certificate(crypto.FILETYPE_PEM, cert)
)

Path(KEY_FILE).write_bytes(
    crypto.dump_privatekey(crypto.FILETYPE_PEM, key)
)

print("[OK] cert.pem / key.pem created")
