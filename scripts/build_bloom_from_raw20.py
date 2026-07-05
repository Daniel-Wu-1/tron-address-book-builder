import argparse
import hashlib
import math
from pathlib import Path


ITEM_SIZE = 20
DEFAULT_CHUNK_ITEMS = 1_000_000


def indexes(item: bytes, bit_count: int, hash_count: int):
    digest = hashlib.blake2b(item, digest_size=16).digest()
    h1 = int.from_bytes(digest[:8], "little")
    h2 = int.from_bytes(digest[8:], "little") or 1
    for i in range(hash_count):
        yield (h1 + i * h2) % bit_count


def build(raw_path: Path, out_path: Path, false_positive_rate: float, chunk_items: int) -> None:
    size = raw_path.stat().st_size
    if size % ITEM_SIZE:
        raise SystemExit(f"raw20 file size is not divisible by {ITEM_SIZE}: {size}")

    count = size // ITEM_SIZE
    if count <= 0:
        raise SystemExit("raw20 file is empty")

    bit_count = math.ceil(-count * math.log(false_positive_rate) / (math.log(2) ** 2))
    hash_count = max(1, round((bit_count / count) * math.log(2)))
    byte_count = (bit_count + 7) // 8
    bits = bytearray(byte_count)

    print(f"raw={raw_path}")
    print(f"addresses={count}")
    print(f"false_positive_rate={false_positive_rate}")
    print(f"bits={bit_count} bytes={byte_count} hash_count={hash_count}")

    done = 0
    with raw_path.open("rb") as f:
        while True:
            data = f.read(chunk_items * ITEM_SIZE)
            if not data:
                break
            if len(data) % ITEM_SIZE:
                raise SystemExit("truncated raw20 chunk")
            for offset in range(0, len(data), ITEM_SIZE):
                item = data[offset: offset + ITEM_SIZE]
                for idx in indexes(item, bit_count, hash_count):
                    bits[idx >> 3] |= 1 << (idx & 7)
            done += len(data) // ITEM_SIZE
            print(f"\radded={done}/{count}", end="", flush=True)

    out_path.parent.mkdir(parents=True, exist_ok=True)
    with out_path.open("wb") as f:
        f.write(b"TRONBF1\n")
        f.write(f"{count},{bit_count},{hash_count},{false_positive_rate}\n".encode("ascii"))
        f.write(bits)

    print(f"\nwrote={out_path}")
    print(f"size={out_path.stat().st_size}")


def main() -> int:
    parser = argparse.ArgumentParser(description="Build a TRONBF1 Bloom filter from sorted raw20 addresses.")
    parser.add_argument("--raw", required=True, type=Path)
    parser.add_argument("--out", required=True, type=Path)
    parser.add_argument("--false-positive-rate", default=1e-6, type=float)
    parser.add_argument("--chunk-items", default=DEFAULT_CHUNK_ITEMS, type=int)
    args = parser.parse_args()
    build(args.raw, args.out, args.false_positive_rate, args.chunk_items)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
