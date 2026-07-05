import hashlib


BASE58_ALPHABET = "123456789ABCDEFGHJKLMNPQRSTUVWXYZabcdefghijkmnopqrstuvwxyz"


def b58encode(raw: bytes) -> str:
    num = int.from_bytes(raw, "big")
    encoded = ""
    while num:
        num, rem = divmod(num, 58)
        encoded = BASE58_ALPHABET[rem] + encoded
    pad = len(raw) - len(raw.lstrip(b"\x00"))
    return "1" * pad + (encoded or "1")


def b58decode(value: str) -> bytes:
    num = 0
    for char in value:
        idx = BASE58_ALPHABET.find(char)
        if idx < 0:
            raise ValueError("not a base58 string")
        num = num * 58 + idx
    raw = num.to_bytes((num.bit_length() + 7) // 8, "big")
    pad = len(value) - len(value.lstrip("1"))
    return b"\x00" * pad + raw


def checksum(payload: bytes) -> bytes:
    return hashlib.sha256(hashlib.sha256(payload).digest()).digest()[:4]


def raw20_to_tron(raw20: bytes) -> str:
    if len(raw20) != 20:
        raise ValueError("raw20 address must be exactly 20 bytes")
    payload = b"\x41" + raw20
    return b58encode(payload + checksum(payload))


def tron_to_raw20(value: str) -> bytes:
    value = value.strip()
    if value.startswith("T"):
        decoded = b58decode(value)
        if len(decoded) != 25:
            raise ValueError("bad TRON address length")
        payload, got_checksum = decoded[:21], decoded[21:]
        if payload[0] != 0x41:
            raise ValueError("bad TRON address prefix")
        if got_checksum != checksum(payload):
            raise ValueError("bad TRON address checksum")
        return payload[1:]
    if value.startswith("0x") and len(value) == 42:
        return bytes.fromhex(value[2:])
    if len(value) == 40:
        return bytes.fromhex(value)
    raise ValueError("address must be T..., 0x..., or 40 hex chars")
