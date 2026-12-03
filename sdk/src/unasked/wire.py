# Message signing shared by the host SDK and the simulated reference device (S.1).
# This file must stay MicroPython-compatible: no typing, no dataclasses.
# tests/reference_device/wire.py is an identical copy; tests check that the two do not drift.
try:
    import hashlib
except ImportError:  # older MicroPython
    import uhashlib as hashlib
try:
    import binascii
except ImportError:
    import ubinascii as binascii

FIELDS = ("n", "c", "e", "iid", "cat", "ttl", "clip", "len", "sha")


def _hex(b):
    return binascii.hexlify(b).decode()


def sha256_hex(data):
    return _hex(hashlib.sha256(data).digest())


def hmac_sha256_hex(key, data):
    if len(key) > 64:
        key = hashlib.sha256(key).digest()
    key = key + b"\x00" * (64 - len(key))
    ipad = bytes([b ^ 0x36 for b in key])
    opad = bytes([b ^ 0x5C for b in key])
    inner = hashlib.sha256(ipad + data).digest()
    return _hex(hashlib.sha256(opad + inner).digest())


def canonical(msg):
    parts = []
    for k in FIELDS:
        v = str(msg.get(k, ""))
        if "|" in v:
            raise ValueError("field may not contain |")
        parts.append(v)
    return "|".join(parts).encode()


def sign(key, msg):
    out = dict(msg)
    out["mac"] = hmac_sha256_hex(key, canonical(msg))
    return out


def verify(key, msg):
    try:
        mac = msg.get("mac")
        if not isinstance(mac, str):
            return False
        want = hmac_sha256_hex(key, canonical(msg))
        if len(mac) != len(want):
            return False
        diff = 0
        for a, b in zip(mac, want):
            diff |= ord(a) ^ ord(b)
        return diff == 0
    except Exception:
        return False
