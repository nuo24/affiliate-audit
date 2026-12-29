"""Check a saved affiliate catalog offline. No external calls or writebacks.

Usage: python3 audit_catalog.py sample.html
Or supply a single index.html file. Use --review for local, 1-based row positions.
Only compare with the most frequent code as a screening step. Verify ownership
and any approved secondary codes independently before changing a link.
"""

import argparse
from collections import Counter
import json
from pathlib import Path
import re
from urllib.parse import parse_qs, urlsplit
from zipfile import ZipFile, is_zipfile


def read_catalog(path):
    if is_zipfile(path):
        with ZipFile(path) as archive:
            text = archive.read("index.html").decode("utf-8")
    else:
        text = path.read_text(encoding="utf-8")
    groups = {}
    for name in ("MEN", "GIRLS"):
        hit = re.search(r"\bconst\s+" + name + r"\s*=\s*", text)
        if not hit:
            raise ValueError(f"Missing {name} array. Check snapshot structure.")
        data, _ = json.JSONDecoder().raw_decode(text, hit.end())
        if not isinstance(data, list):
            raise ValueError(f"{name} must be an array")
        groups[name] = data
    return groups


def audit(groups, review=False):
    rows, items, codes, links = [], set(), Counter(), set()
    for group, products in groups.items():
        for number, entry in enumerate(products, 1):
            link = entry.get("link") or ""
            params = parse_qs(urlsplit(link).query, keep_blank_values=True)
            tag = params.get("affcode", [])
            code = tag[0].strip() if len(tag) == 1 else ""
            dest = params.get("url", [])
            target = urlsplit(dest[0] if len(dest) == 1 else "")
            ids = parse_qs(target.query).get("itemID", [])
            key = (
                (target.hostname, ids[0]) if target.hostname and len(ids) == 1 else None
            )
            if link:
                links.add(link)
            if key:
                items.add(key)
            if code:
                codes[code] += 1
            rows.append((group, number, code, key))
    leaders = [code for code in codes if codes[code] == max(codes.values())]
    if len(leaders) != 1:
        raise ValueError("No unique leading code. Review values locally.")
    leader = leaders[0]
    different = [(g, n, key) for g, n, code, key in rows if code and code != leader]
    result = {
        "entries": len(rows),
        "by_section": {g: len(products) for g, products in groups.items()},
        "unique_link_strings": len(links),
        "unique_destination_host_and_item_ids": len(items),
        "entries_without_identifiable_destination": sum(
            key is None for *_, key in rows
        ),
        "entries_with_one_nonblank_code": sum(codes.values()),
        "missing_or_ambiguous_code": len(rows) - sum(codes.values()),
        "entries_with_most_frequent_code": codes[leader],
        "entries_with_other_codes": len(different),
        "identified_destinations_with_other_codes": len(
            {k for _, _, k in different if k}
        ),
    }
    if review:
        result["review_positions"] = [
            (g, n) for g, n, code, _ in rows if code != leader
        ]
    return result


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("snapshot", type=Path)
    p.add_argument("--review", action="store_true")
    args = p.parse_args()
    print(json.dumps(audit(read_catalog(args.snapshot), args.review), indent=2))
