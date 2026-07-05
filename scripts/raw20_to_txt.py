import argparse
from pathlib import Path

from tron_address import raw20_to_tron


ITEM_SIZE = 20
DEFAULT_CHUNK_ITEMS = 1_000_000


def convert(raw_path: Path, txt_path: Path, chunk_items: int) -> None:
    size = raw_path.stat().st_size
    if size % ITEM_SIZE:
        raise SystemExit(f"raw20 file size is not divisible by {ITEM_SIZE}: {size}")

    count = size // ITEM_SIZE
    txt_path.parent.mkdir(parents=True, exist_ok=True)
    done = 0
    with raw_path.open("rb") as src, txt_path.open("w", encoding="ascii", newline="\n") as dst:
        while True:
            data = src.read(chunk_items * ITEM_SIZE)
            if not data:
                break
            if len(data) % ITEM_SIZE:
                raise SystemExit("truncated raw20 chunk")
            lines = []
            for offset in range(0, len(data), ITEM_SIZE):
                lines.append(raw20_to_tron(data[offset: offset + ITEM_SIZE]))
            dst.write("\n".join(lines))
            dst.write("\n")
            done += len(lines)
            print(f"\rconverted={done}/{count}", end="", flush=True)
    print(f"\nwrote={txt_path}")


def main() -> int:
    parser = argparse.ArgumentParser(description="Convert tron_accounts.raw20.bin to one T... address per line.")
    parser.add_argument("--raw", required=True, type=Path, help="input raw20 file")
    parser.add_argument("--out", required=True, type=Path, help="output txt file")
    parser.add_argument("--chunk-items", default=DEFAULT_CHUNK_ITEMS, type=int)
    args = parser.parse_args()
    convert(args.raw, args.out, args.chunk_items)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
