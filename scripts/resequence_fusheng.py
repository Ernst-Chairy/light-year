"""Renumber published Fusheng chapters after inserting a new historical scene.

Permanent URLs, source paths, publication dates and body paragraphs never
change. Only the ordinal prefix in the title and chapter-marker line is
updated. Supply an actual ISO-8601 revision timestamp when editing.
"""
from __future__ import annotations

import argparse
from datetime import date, datetime
import html
import json
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]


def story_key(value):
    if not isinstance(value, str) or not re.fullmatch(r"\d{4}-\d{2}-\d{2}:\d{2,}", value):
        raise ValueError(f"story_order should be YYYY-MM-DD:NN: {value!r}")
    day, number = value.split(":")
    return date.fromisoformat(day), int(number)


def zh_number(n):
    if not 1 <= n <= 9999:
        raise ValueError("Chapter and volume numbers must be between 1 and 9999")
    digit = "零一二三四五六七八九"
    units = ["", "十", "百", "千"]
    parts = []
    for place in range(3, -1, -1):
        d = n // 10**place % 10
        if d:
            if parts and pending_zero:
                parts.append(digit[0])
            if not (place == 1 and d == 1 and not parts):
                parts.append(digit[d])
            parts.append(units[place])
            pending_zero = False
        elif parts:
            pending_zero = True
        else:
            pending_zero = False
    return "".join(parts)


def ordered_numbered(posts):
    """Return (post, desired chapter number) pairs, no mutation."""
    groups = {}
    for p in posts:
        if p.get("series") != "fusheng" or p.get("volume_index") or p.get("prologue") or p.get("revision_pending"):
            continue
        groups.setdefault(p["volume"], []).append(p)
    pairs = []
    for volume, group in sorted(groups.items()):
        keyed = [(story_key(p.get("story_order")), p) for p in group]
        keys = [k for k, _ in keyed]
        if len(set(keys)) != len(keys):
            raise ValueError(f"Duplicate story_order in volume {volume}")
        pairs.extend((p, n) for n, (_, p) in enumerate(sorted(keyed, key=lambda x:x[0]), 1))
    return pairs


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--at", required=True, help="Actual ISO-8601 revision timestamp with timezone")
    args=parser.parse_args()
    at=datetime.fromisoformat(args.at.replace("Z","+00:00"))
    if at.tzinfo is None:
        raise SystemExit("--at must include a timezone")
    p=ROOT/"blog/posts.json"
    catalog=json.loads(p.read_text(encoding="utf-8"))
    volumes={x["volume"]:x["volume_title"] for x in catalog["posts"] if x.get("series")=="fusheng" and x.get("volume_index")}
    changed=0
    for entry,n in ordered_numbered(catalog["posts"]):
        _,sep,suffix=entry["title"].partition("｜")
        if not sep or not suffix:
            raise ValueError(f"Chapter title needs a separator: {entry['url']}")
        title=f"浮生录 · 第{zh_number(n)}章｜{suffix}"
        path=(ROOT/entry["source"]).resolve()
        if not path.is_relative_to(ROOT/"blog/content"):
            raise ValueError("Unexpected source path")
        source=path.read_text(encoding="utf-8")
        marker=f'<p class="chapter-marker">卷{zh_number(entry["volume"])} · {html.escape(volumes[entry["volume"]])} / 第{zh_number(n)}章 · {html.escape(suffix)}</p>'
        body,count=re.subn(r'^<p class="chapter-marker">[^\n]*</p>',lambda _:marker,source,count=1)
        if count != 1:
            raise ValueError(f"Expected exactly one leading chapter marker: {path.name}")
        translation_changed = False
        english = entry.get("translations", {}).get("en")
        if english:
            english_title, title_count = re.subn(r"^(Chronicle of Mortal Lives · Chapter )\d+( \| )", lambda m: f"{m[1]}{n}{m[2]}", english["title"], count=1)
            if title_count != 1:
                raise ValueError(f"Missing English chapter number: {entry['url']}")
            english_path = (ROOT/english["source"]).resolve()
            if not english_path.is_relative_to(ROOT/"blog/content"):
                raise ValueError("Unexpected English source path")
            english_source = english_path.read_text(encoding="utf-8")
            english_body, english_count = re.subn(r'^(<p class="chapter-marker">[^\n]*? / Chapter )\d+( · )', lambda m: f"{m[1]}{n}{m[2]}", english_source, count=1)
            if english_count != 1:
                raise ValueError(f"Expected English chapter marker: {english_path.name}")
            translation_changed = english_title != english["title"] or english_body != english_source
            if translation_changed:
                english["title"] = english_title
                if english_body != english_source:
                    english_path.write_text(english_body, encoding="utf-8")
        if translation_changed or (entry.get("chapter"),entry["title"],source)!=(n,title,body):
            entry["chapter"]=n
            entry["title"]=title
            entry["updated"]=args.at
            if body!=source:
                path.write_text(body,encoding="utf-8")
            changed+=1
    p.write_text(json.dumps(catalog,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    print(f"{changed} chapters renumbered; prose paragraphs and permalinks preserved")


if __name__=="__main__":
    main()
