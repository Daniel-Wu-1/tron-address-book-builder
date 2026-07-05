import argparse
from pathlib import Path

from tron_address import raw20_to_tron


ITEM_SIZE = 20


def verify_sorted(raw_path: Path, max_bad: int) -> int:
    size = raw_path.stat().st_size
    if size % ITEM_SIZE:
        raise SystemExit(f"BAD: file size is not divisible by {ITEM_SIZE}: {size}")

    count = size // ITEM_SIZE
    print(f"raw={raw_path}")
    print(f"bytes={size}")
    print(f"count={count}")
    if count == 0:
        print("BAD: empty raw20 file")
        return 1

    bad = 0
    prev = None
    first = None
    last = None
    index = 0
    with raw_path.open("rb") as f:
        while True:
            item = f.read(ITEM_SIZE)
            if not item:
                break
            if len(item) != ITEM_SIZE:
                raise SystemExit("BAD: truncated final item")
            if first is None:
                first = item
            last = item
            if prev is not None and item <= prev:
                bad += 1
                print(f"BAD_ORDER index={index} prev={prev.hex()} current={item.hex()}")
                if bad >= max_bad:
                    break
            prev = item
            index += 1

    print(f"first_hex={first.hex()}")
    print(f"first_tron={raw20_to_tron(first)}")
    print(f"last_hex={last.hex()}")
    print(f"last_tron={raw20_to_tron(last)}")
    if bad:
        print(f"BAD: raw20 is not strictly sorted, bad_pairs={bad}")
        return 1
    print("OK: raw20 size is valid and entries are strictly sorted")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description="Verify tron_accounts.raw20.bin size and sorted order.")
    parser.add_argument("--raw", required=True, type=Path)
    parser.add_argument("--max-bad", default=10, type=int)
    args = parser.parse_args()
    return verify_sorted(args.raw, args.max_bad)


if __name__ == "__main__":
    raise SystemExit(main())
