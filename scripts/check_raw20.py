import argparse
import mmap
from pathlib import Path

from tron_address import tron_to_raw20


ITEM_SIZE = 20


def binary_search(mm: mmap.mmap, target: bytes, count: int) -> bool:
    lo = 0
    hi = count
    while lo < hi:
        mid = (lo + hi) // 2
        start = mid * ITEM_SIZE
        item = mm[start: start + ITEM_SIZE]
        if item < target:
            lo = mid + 1
        elif item > target:
            hi = mid
        else:
            return True
    return False


def main() -> int:
    parser = argparse.ArgumentParser(description="Exact lookup in sorted tron_accounts.raw20.bin.")
    parser.add_argument("--raw", required=True, type=Path)
    parser.add_argument("addresses", nargs="+", help="TRON T... addresses or 20-byte hex addresses")
    args = parser.parse_args()

    size = args.raw.stat().st_size
    if size % ITEM_SIZE:
        raise SystemExit(f"raw20 file size is not divisible by {ITEM_SIZE}: {size}")
    count = size // ITEM_SIZE

    with args.raw.open("rb") as f:
        with mmap.mmap(f.fileno(), 0, access=mmap.ACCESS_READ) as mm:
            for value in args.addresses:
                raw20 = tron_to_raw20(value)
                result = "hit" if binary_search(mm, raw20, count) else "miss"
                print(f"{value}\t{result}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
