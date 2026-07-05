import argparse
import hashlib
from pathlib import Path

from tron_address import tron_to_raw20


def indexes(item: bytes, bit_count: int, hash_count: int):
    digest = hashlib.blake2b(item, digest_size=16).digest()
    h1 = int.from_bytes(digest[:8], "little")
    h2 = int.from_bytes(digest[8:], "little") or 1
    for i in range(hash_count):
        yield (h1 + i * h2) % bit_count


def load_bloom(path: Path):
    with path.open("rb") as f:
        magic = f.readline()
        if magic != b"TRONBF1\n":
            raise ValueError("bad bloom magic")
        count, bit_count, hash_count, rate = f.readline().decode("ascii").strip().split(",")
        bits = f.read()
    return int(count), int(bit_count), int(hash_count), float(rate), bits


def contains(addr: bytes, bit_count: int, hash_count: int, bits: bytes) -> bool:
    for idx in indexes(addr, bit_count, hash_count):
        if not (bits[idx >> 3] & (1 << (idx & 7))):
            return False
    return True


def main() -> int:
    parser = argparse.ArgumentParser(description="Check addresses against a TRONBF1 Bloom filter.")
    parser.add_argument("--bloom", required=True, type=Path)
    parser.add_argument("addresses", nargs="+")
    args = parser.parse_args()

    count, bit_count, hash_count, rate, bits = load_bloom(args.bloom)
    print(f"bloom_count={count} fpr={rate} hash_count={hash_count}")
    for value in args.addresses:
        raw20 = tron_to_raw20(value)
        result = "hit" if contains(raw20, bit_count, hash_count, bits) else "miss"
        print(f"{value}\t{result}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
