#!/usr/bin/env python3
"""Reproduce the fixed-stratum public Mainnet block context sample."""

import argparse
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from hashlib import sha256
import json
from math import ceil
from pathlib import Path
import re
import sys
import time
from urllib.error import URLError
from urllib.request import Request, urlopen


ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from dependency_study.independent import hash256, parse_transaction, require


API = "https://mempool.space/api"
EPOCH = (975744, 977759)
STRATUM_SIZE = 72
HEIGHTS = range(EPOCH[0] + STRATUM_SIZE // 2, EPOCH[1] + 1, STRATUM_SIZE)
MAX_WEIGHT = 4_000_000
CUTS = (326, 652, 1304)
PERCENTILES = (5, 25, 50, 75, 90, 95, 99)
COMMITMENT_PREFIX = "6a24aa21a9ed"


def json_bytes(data):
    return (json.dumps(data, indent=2, allow_nan=False) + "\n").encode()


def retrieve(url, path, limit):
    request = Request(url, headers={"User-Agent": "public-bitcoin-block-research/1.0"})
    for delay in (1, 3, 8, None):
        try:
            with urlopen(request, timeout=30) as response:
                body = response.read(limit + 1)
            require(0 < len(body) <= limit, f"invalid response length for {url}")
            with path.open("xb") as stream:
                stream.write(body)
            return {
                "path": path.name, "url": url, "sha256": sha256(body).hexdigest(),
                "bytes": len(body), "retrieved_utc": datetime.now(timezone.utc).isoformat(),
            }, body
        except (URLError, TimeoutError) as error:
            if delay is None:
                raise
            print(f"{url}: {error}. Retrying in {delay}s.", file=sys.stderr)
            time.sleep(delay)


def fetch(height, raw_dir):
    height_row, value = retrieve(f"{API}/block-height/{height}", raw_dir / f"{height}.hash", 256)
    block_hash = value.decode("ascii").strip()
    require(re.fullmatch(r"[a-f0-9]{64}", block_hash), f"invalid hash response at {height}")
    url = f"{API}/block/{block_hash}"
    meta_row, _ = retrieve(url, raw_dir / f"{height}.json", 32768)
    raw_row, _ = retrieve(f"{url}/raw", raw_dir / f"{height}.raw", MAX_WEIGHT)
    print(f"Retrieved block {height} ({raw_row['bytes']:,} bytes)", file=sys.stderr)
    return {"height": height, "hash": block_hash, "lookup": height_row,
            "metadata": meta_row, "raw": raw_row}


def checked_bytes(raw_dir, entry):
    path = raw_dir / entry["path"]
    body = path.read_bytes()
    require(len(body) == entry["bytes"] and sha256(body).hexdigest() == entry["sha256"],
            f"archived response digest or length differs for {path.name}")
    return body


def merkle(leaves):
    while len(leaves) > 1:
        if len(leaves) % 2:
            leaves.append(leaves[-1])
        leaves = [hash256(a + b) for a, b in zip(leaves[::2], leaves[1::2])]
    return leaves[0]


def parse_block(raw):
    """Frame each transaction once before calling the shared transaction decoder."""
    cursor = 80

    def skip(length):
        nonlocal cursor
        start = cursor
        cursor += length
        require(cursor <= len(raw), "truncated block serialization")
        return start

    def compact_size():
        value = raw[skip(1)]
        if value < 253:
            return value
        width, minimum = {253: (2, 253), 254: (4, 65536), 255: (8, 2**32)}[value]
        start = skip(width)
        amount = int.from_bytes(raw[start:cursor], "little")
        require(amount >= minimum, "noncanonical CompactSize")
        return amount

    def read_count(label):
        amount = compact_size()
        require(0 < amount <= 100000, f"invalid {label} count")
        return amount

    count = read_count("block transaction")
    transactions = []
    for _ in range(count):
        start = skip(4)
        witness = raw[cursor:cursor + 2] == b"\x00\x01"
        if witness:
            skip(2)
        inputs = read_count("input")
        for _ in range(inputs):
            skip(36)
            skip(compact_size())
            skip(4)
        for _ in range(read_count("output")):
            skip(8)
            skip(compact_size())
        if witness:
            for _ in range(inputs):
                items = compact_size()
                require(items <= 100000, "invalid witness count")
                for _ in range(items):
                    skip(compact_size())
        skip(4)
        transactions.append(parse_transaction(raw[start:cursor].hex()))
    require(cursor == len(raw), "trailing block bytes")
    txids = [bytes.fromhex(tx["txid"])[::-1] for tx in transactions]
    require(merkle(txids) == raw[36:68], "block merkle root mismatch")
    return {"hash": hash256(raw[:80])[::-1].hex(), "transactions": transactions,
            "time": int.from_bytes(raw[68:72], "little")}


def verify_witness(transactions):
    coinbase = transactions[0]
    require(len(coinbase["inputs"]) == 1, "coinbase must have one input")
    coinbase_input = coinbase["inputs"][0]
    require(coinbase_input["txid"] == "0" * 64 and coinbase_input["vout"] == 2**32 - 1,
            "first transaction must be coinbase")
    commitments = [
        out["script"][12:76] for out in coinbase["outputs"]
        if out["script"].startswith(COMMITMENT_PREFIX) and len(out["script"]) >= 76
    ]
    if not commitments:
        require(all(tx["txid"] == tx["wtxid"] for tx in transactions),
                "witness data without a commitment")
        return False
    reserved = coinbase_input.get("witness", [])
    require(len(reserved) == 1 and len(reserved[0]) == 64, "invalid witness reserved value")
    wtxids = [b"\x00" * 32] + [bytes.fromhex(tx["wtxid"])[::-1] for tx in transactions[1:]]
    require(hash256(merkle(wtxids) + bytes.fromhex(reserved[0])).hex() == commitments[-1],
            "witness commitment mismatch")
    return True


def parse_checked_block(height, block_hash, meta, raw):
    require(meta["id"] == block_hash and meta["height"] == height, "metadata height or hash mismatch")
    require(meta["size"] == len(raw), f"raw size differs from metadata at {height}")
    block = parse_block(raw)
    transactions = block["transactions"]
    require(block["hash"] == block_hash, f"header hash mismatch at {height}")
    require(int.from_bytes(raw[68:72], "little") == meta["timestamp"]
            and raw[4:36][::-1].hex() == meta["previousblockhash"]
            and raw[36:68][::-1].hex() == meta["merkle_root"],
            f"header metadata mismatch at {height}")
    bits = int.from_bytes(raw[72:76], "little")
    exponent, coefficient = bits >> 24, bits & 0x7fffff
    require(bits == meta["bits"] and 3 <= exponent <= 32 and coefficient
            and not bits & 0x800000 and int(block_hash, 16) <= coefficient << (8 * (exponent - 3)),
            f"proof of work or target mismatch at {height}")
    count = len(transactions)
    require(count == meta["tx_count"] and count > 1, f"transaction count mismatch at {height}")
    overhead = len(raw) - sum(tx["size"] for tx in transactions)
    weight = 4 * overhead + sum(tx["weight"] for tx in transactions)
    require(weight == meta["weight"] and 0 < weight <= MAX_WEIGHT, f"block weight mismatch at {height}")
    verified_witness = verify_witness(transactions)
    block_txids = {tx["txid"] for tx in transactions[1:]}
    require(len(block_txids) == count - 1, f"duplicate transaction IDs at {height}")
    earlier = {}
    sizes = Counter()
    children = 0
    for tx in transactions[1:]:
        sizes[tx["vsize"]] += 1
        parents = [inp for inp in tx["inputs"] if inp["txid"] in block_txids]
        for parent in parents:
            require(parent["txid"] in earlier and parent["vout"] < earlier[parent["txid"]],
                    f"invalid same-block parent or output at {height}")
        children += bool(parents)
        earlier[tx["txid"]] = len(tx["outputs"])
    row = {
        "height": height, "hash": block_hash, "header_time_utc":
            datetime.fromtimestamp(block["time"], timezone.utc).isoformat(),
        "bits": bits, "transaction_count_including_coinbase": count,
        "noncoinbase_count": count - 1, "noncoinbase_with_same_block_parent": children,
        "same_block_parent_share": children / (count - 1),
        "weight_wu": weight, "weight_utilization": weight / MAX_WEIGHT,
        "witness_commitment_verified": verified_witness,
    }
    return row, sizes


def nearest_rank(values, percentile):
    return values[ceil(percentile * len(values) / 100) - 1]


def quantiles(values):
    values = sorted(values)
    return {f"p{point:02d}": nearest_rank(values, point) for point in PERCENTILES}


def analyze(raw_dir, manifest):
    require(manifest["source"] == API and manifest["schema_version"] == 1,
            "unsupported provenance manifest")
    rows = manifest["blocks"]
    require([entry["height"] for entry in rows] == list(HEIGHTS), "predetermined heights differ")
    blocks, sizes = [], Counter()
    for entry in rows:
        height, block_hash = entry["height"], entry["hash"]
        lookup = checked_bytes(raw_dir, entry["lookup"]).decode("ascii").strip()
        require(lookup == block_hash, f"height lookup differs from manifest at {height}")
        metadata = json.loads(checked_bytes(raw_dir, entry["metadata"]))
        raw = checked_bytes(raw_dir, entry["raw"])
        block, by_size = parse_checked_block(height, block_hash, metadata, raw)
        blocks.append(block)
        sizes.update(by_size)
    require(len({block["bits"] for block in blocks}) == 1, "blocks cross a difficulty boundary")
    require(all(block["witness_commitment_verified"] for block in blocks),
            "expected witness commitments for the sampled epoch")
    denominator = sum(sizes.values())
    with_parent = sum(row["noncoinbase_with_same_block_parent"] for row in blocks)
    lower, groups = 0, []
    for upper in (*CUTS, None):
        count = sum(count for size, count in sizes.items() if size > lower and (upper is None or size <= upper))
        groups.append({"vsize_exclusive_lower": lower, "vsize_inclusive_upper": upper,
                       "count": count, "share": count / denominator})
        lower = upper
    return {
        "status": "passed",
        "scope": "Public confirmed Bitcoin Mainnet blocks. Mempool arrival, pending demand, and selector counterfactuals are unobserved.",
        "sampling": {"method": "fixed midpoint, zero-based offset 36, one block per consecutive 72-block stratum",
                     "difficulty_epoch_heights_inclusive": list(EPOCH), "heights": list(HEIGHTS),
                     "sampled_blocks": len(blocks)},
        "total_noncoinbase_transactions": denominator,
        "vsize_vb_definition": "ceil(BIP 141 transaction weight / 4), excluding the coinbase",
        "vsize_quantile_method": "pooled nearest rank",
        "vsize_vb_quantiles": quantiles(sizes.elements()),
        "vsize_bins": groups,
        "same_block_parent": {
            "definition": "Noncoinbase transaction spending at least one output of an earlier noncoinbase transaction in its block",
            "count": with_parent, "denominator_noncoinbase_transactions": denominator,
            "share": with_parent / denominator,
        },
        "block_weight_utilization": {
            "definition": "Full serialized block weight, including block header, transaction-count field and coinbase, divided by 4,000,000 WU",
            "min": min(row["weight_utilization"] for row in blocks),
            "max": max(row["weight_utilization"] for row in blocks),
            "quantiles": quantiles(row["weight_utilization"] for row in blocks),
        },
        "blocks": blocks,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("raw_dir", type=Path, help="Local archive for bytes returned by the public API")
    parser.add_argument("evidence_dir", type=Path, help="Directory for compact provenance and findings")
    parser.add_argument("--fetch", action="store_true", help="Acquire the predetermined Mainnet sample")
    args = parser.parse_args()
    args.evidence_dir.mkdir(parents=True, exist_ok=True)
    provenance = args.evidence_dir / "provenance.json"
    if args.fetch:
        args.raw_dir.mkdir(parents=True)
        with ThreadPoolExecutor(max_workers=3) as executor:
            entries = list(executor.map(lambda h: fetch(h, args.raw_dir), HEIGHTS))
        manifest = {"schema_version": 1, "source": API, "blocks": entries}
        with provenance.open("xb") as stream:
            stream.write(json_bytes(manifest))
    else:
        manifest = json.loads(provenance.read_text())
    result = analyze(args.raw_dir, manifest)
    result["provenance_sha256"] = sha256(provenance.read_bytes()).hexdigest()
    report = json_bytes(result)
    output = args.evidence_dir / "verification.json"
    if output.exists():
        require(output.read_bytes() == report, "offline rerun differs from the frozen result")
        print(f"Offline verification matched {output}")
    else:
        with output.open("xb") as stream:
            stream.write(report)
        print(f"Verified {len(HEIGHTS)} blocks in {output}")


if __name__ == "__main__":
    main()
