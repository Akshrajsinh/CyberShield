import hashlib
import secrets


def generate_serial_number(prefix="CS"):
    """Generates a certificate / case serial number, e.g. CS-7F3A9C21."""
    return f"{prefix}-{secrets.token_hex(4).upper()}"


def sha256_hash(text: str) -> str:
    """Powers the simulated 'Hash Generator' tool in the Cyber Lab."""
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def md5_hash(text: str) -> str:
    return hashlib.md5(text.encode("utf-8")).hexdigest()
