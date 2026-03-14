#!/usr/bin/env python3
from __future__ import annotations

import json
import re
from pathlib import Path

import requests
from bs4 import BeautifulSoup

from build_yilin_data import HEXAGRAMS

ROOT = Path(__file__).resolve().parent.parent
OUTPUT_PATH = ROOT / "data" / "jiaoshiyilin-commentary.js"
SOURCE_LABEL = "易學網《易林註》"

HEX_ORDER = [item["name"] for item in HEXAGRAMS]
TRIGRAM_LINE_RE = re.compile(r"^[\u4e00-\u9fff]下[\u4e00-\u9fff]上[\u4e00-\u9fff]?$")
ENTRY_RE = re.compile(r"^(\d+)\.?((?:之)?[\u4e00-\u9fff]+)?")


def fetch_page(page: int) -> list[str]:
    response = requests.get(f"https://www.eee-learning.com/giaju/{page}", timeout=20)
    response.raise_for_status()
    soup = BeautifulSoup(response.text, "html.parser")
    lines = []
    for paragraph in soup.find_all("p"):
        text = "".join(paragraph.stripped_strings).strip()
        compact = "".join(text.split())
        if not compact:
            continue
        if compact.startswith("閱讀古書"):
            continue
        if compact.startswith("易林卷第"):
            continue
        if TRIGRAM_LINE_RE.match(compact):
            continue
        lines.append(text)
    return lines


def parse_commentary() -> dict[str, dict]:
    parsed: dict[str, dict] = {}

    for page_number, source_name in enumerate(HEX_ORDER, start=1):
        lines = fetch_page(page_number)
        if not lines:
            raise ValueError(f"第 {page_number} 页没有解析到正文。")

        current_target = source_name
        note_parts = ["無註"] if "無註" in lines[0] else []

        def flush(target_name: str, parts: list[str]) -> None:
            key = f"{source_name}->{target_name}"
            note = "\n".join(part for part in parts if part).strip()
            parsed[key] = {
                "status": "no_note" if note.replace(" ", "") in {"", "無註", "（無註）"} else "note",
                "note": note or "無註",
                "sourceLabel": SOURCE_LABEL,
                "sourceUrl": f"https://www.eee-learning.com/giaju/{page_number}",
                "page": page_number,
            }

        for line in lines[1:]:
            compact = "".join(line.split())
            match = ENTRY_RE.match(compact)
            if match:
                number = int(match.group(1))
                if 1 <= number <= 64:
                    flush(current_target, note_parts)
                    current_target = HEX_ORDER[number - 1]
                    note_parts = ["無註"] if "無註" in compact else []
                    continue
            note_parts.append(line)

        flush(current_target, note_parts)

    missing = [
        (source, target)
        for source in HEX_ORDER
        for target in HEX_ORDER
        if f"{source}->{target}" not in parsed
    ]
    if missing:
        raise ValueError(f"古注数据缺漏：{missing[:5]}")

    return parsed


def main() -> None:
    commentary = parse_commentary()
    payload = {
        "meta": {
            "sourceLabel": SOURCE_LABEL,
            "entryCount": len(commentary),
            "notedCount": sum(1 for item in commentary.values() if item["status"] == "note"),
        },
        "entries": commentary,
    }
    OUTPUT_PATH.write_text(
        "window.JIAOSHI_YILIN_COMMENTARY = "
        + json.dumps(payload, ensure_ascii=False, separators=(",", ":"))
        + ";\n",
        encoding="utf-8",
    )
    print(
        json.dumps(
            {
                "entries": len(commentary),
                "withNotes": payload["meta"]["notedCount"],
                "output": str(OUTPUT_PATH),
            },
            ensure_ascii=False,
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
