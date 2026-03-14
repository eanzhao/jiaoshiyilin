#!/usr/bin/env python3
from __future__ import annotations

import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RAW_TEXT_PATH = ROOT / "焦氏易林.txt"
CORRECTED_TEXT_PATH = ROOT / "焦氏易林-校订.txt"
DATA_JS_PATH = ROOT / "data" / "jiaoshiyilin-data.js"

TRIGRAMS = [
    {"name": "乾", "symbol": "☰", "nature": "天", "lines": [1, 1, 1]},
    {"name": "兑", "symbol": "☱", "nature": "泽", "lines": [1, 1, 0]},
    {"name": "离", "symbol": "☲", "nature": "火", "lines": [1, 0, 1]},
    {"name": "震", "symbol": "☳", "nature": "雷", "lines": [1, 0, 0]},
    {"name": "巽", "symbol": "☴", "nature": "风", "lines": [0, 1, 1]},
    {"name": "坎", "symbol": "☵", "nature": "水", "lines": [0, 1, 0]},
    {"name": "艮", "symbol": "☶", "nature": "山", "lines": [0, 0, 1]},
    {"name": "坤", "symbol": "☷", "nature": "地", "lines": [0, 0, 0]},
]

HEXAGRAMS = [
    {"number": 1, "name": "乾", "upper": "乾", "lower": "乾"},
    {"number": 2, "name": "坤", "upper": "坤", "lower": "坤"},
    {"number": 3, "name": "屯", "upper": "坎", "lower": "震"},
    {"number": 4, "name": "蒙", "upper": "艮", "lower": "坎"},
    {"number": 5, "name": "需", "upper": "坎", "lower": "乾"},
    {"number": 6, "name": "讼", "upper": "乾", "lower": "坎"},
    {"number": 7, "name": "师", "upper": "坤", "lower": "坎"},
    {"number": 8, "name": "比", "upper": "坎", "lower": "坤"},
    {"number": 9, "name": "小畜", "upper": "巽", "lower": "乾"},
    {"number": 10, "name": "履", "upper": "乾", "lower": "兑"},
    {"number": 11, "name": "泰", "upper": "坤", "lower": "乾"},
    {"number": 12, "name": "否", "upper": "乾", "lower": "坤"},
    {"number": 13, "name": "同人", "upper": "乾", "lower": "离"},
    {"number": 14, "name": "大有", "upper": "离", "lower": "乾"},
    {"number": 15, "name": "谦", "upper": "坤", "lower": "艮"},
    {"number": 16, "name": "豫", "upper": "震", "lower": "坤"},
    {"number": 17, "name": "随", "upper": "兑", "lower": "震"},
    {"number": 18, "name": "蛊", "upper": "艮", "lower": "巽"},
    {"number": 19, "name": "临", "upper": "坤", "lower": "兑"},
    {"number": 20, "name": "观", "upper": "巽", "lower": "坤"},
    {"number": 21, "name": "噬嗑", "upper": "离", "lower": "震"},
    {"number": 22, "name": "贲", "upper": "艮", "lower": "离"},
    {"number": 23, "name": "剥", "upper": "艮", "lower": "坤"},
    {"number": 24, "name": "复", "upper": "坤", "lower": "震"},
    {"number": 25, "name": "无妄", "upper": "乾", "lower": "震"},
    {"number": 26, "name": "大畜", "upper": "艮", "lower": "乾"},
    {"number": 27, "name": "颐", "upper": "艮", "lower": "震"},
    {"number": 28, "name": "大过", "upper": "兑", "lower": "巽"},
    {"number": 29, "name": "坎", "upper": "坎", "lower": "坎"},
    {"number": 30, "name": "离", "upper": "离", "lower": "离"},
    {"number": 31, "name": "咸", "upper": "兑", "lower": "艮"},
    {"number": 32, "name": "恒", "upper": "震", "lower": "巽"},
    {"number": 33, "name": "遁", "upper": "乾", "lower": "艮"},
    {"number": 34, "name": "大壮", "upper": "震", "lower": "乾"},
    {"number": 35, "name": "晋", "upper": "离", "lower": "坤"},
    {"number": 36, "name": "明夷", "upper": "坤", "lower": "离"},
    {"number": 37, "name": "家人", "upper": "巽", "lower": "离"},
    {"number": 38, "name": "睽", "upper": "离", "lower": "兑"},
    {"number": 39, "name": "蹇", "upper": "坎", "lower": "艮"},
    {"number": 40, "name": "解", "upper": "震", "lower": "坎"},
    {"number": 41, "name": "损", "upper": "艮", "lower": "兑"},
    {"number": 42, "name": "益", "upper": "巽", "lower": "震"},
    {"number": 43, "name": "夬", "upper": "兑", "lower": "乾"},
    {"number": 44, "name": "姤", "upper": "乾", "lower": "巽"},
    {"number": 45, "name": "萃", "upper": "兑", "lower": "坤"},
    {"number": 46, "name": "升", "upper": "坤", "lower": "巽"},
    {"number": 47, "name": "困", "upper": "兑", "lower": "坎"},
    {"number": 48, "name": "井", "upper": "坎", "lower": "巽"},
    {"number": 49, "name": "革", "upper": "兑", "lower": "离"},
    {"number": 50, "name": "鼎", "upper": "离", "lower": "巽"},
    {"number": 51, "name": "震", "upper": "震", "lower": "震"},
    {"number": 52, "name": "艮", "upper": "艮", "lower": "艮"},
    {"number": 53, "name": "渐", "upper": "巽", "lower": "艮"},
    {"number": 54, "name": "归妹", "upper": "震", "lower": "兑"},
    {"number": 55, "name": "丰", "upper": "震", "lower": "离"},
    {"number": 56, "name": "旅", "upper": "离", "lower": "艮"},
    {"number": 57, "name": "巽", "upper": "巽", "lower": "巽"},
    {"number": 58, "name": "兑", "upper": "兑", "lower": "兑"},
    {"number": 59, "name": "涣", "upper": "巽", "lower": "坎"},
    {"number": 60, "name": "节", "upper": "坎", "lower": "兑"},
    {"number": 61, "name": "中孚", "upper": "巽", "lower": "兑"},
    {"number": 62, "name": "小过", "upper": "震", "lower": "艮"},
    {"number": 63, "name": "既济", "upper": "坎", "lower": "离"},
    {"number": 64, "name": "未济", "upper": "离", "lower": "坎"},
]

HEX_ORDER = [item["name"] for item in HEXAGRAMS]
HEX_ALIASES = {"旡妄": "无妄", "遯": "遁"}
TITLE_FIXUPS = {
    "大有之大有-": "大有之大有",
    "大有之中": "大有之中孚",
}

SOURCES = [
    {
        "label": "维基文库《易林（四库全书本）》全览",
        "url": "https://zh.wikisource.org/wiki/%E6%98%93%E6%9E%97_%28%E5%9B%9B%E5%BA%AB%E5%85%A8%E6%9B%B8%E6%9C%AC%29/%E5%85%A8%E8%A6%BD",
    },
    {
        "label": "识典古籍《焦氏易林》",
        "url": "https://www.shidianguji.com/book/SBCK082",
    },
    {
        "label": "易学网《焦氏易林》",
        "url": "https://www.eee-learning.com/book/giauii18",
    },
]

CORRECTIONS = {
    ("小畜", "睽"): {
        "text": "芽蘖生达，阳昌于外。左手执籥，公言锡爵。",
        "reason": "补正缺字“籥”。",
        "source": "维基文库、易学网",
    },
    ("泰", "谦"): {
        "text": "翕翕軥軥，稍坠山颠。灭我令名，长没不全。",
        "reason": "补正残损叠字。",
        "source": "识典古籍检索结果",
    },
    ("否", "离"): {
        "text": "翕翕軥軥，陨坠崩颠。灭其令名，长没不存。",
        "reason": "补正残损叠字。",
        "source": "识典古籍检索结果",
    },
    ("大有", "复"): {
        "text": "火之井谷，杨芒生角。犯历天市，窥观太极。登上玉床，家易六公。",
        "reason": "补正缺字与讹字。",
        "source": "维基文库、识典古籍",
    },
    ("大有", "姤"): {
        "text": "殊类异路，心不相慕。牝豕无豭，鳏居室家。",
        "reason": "补正缺字。",
        "source": "维基文库、易学网",
    },
    ("谦", "大过"): {
        "text": "北方多枣，橘柚所聚。荷囊载香，盈我筐筥。",
        "reason": "补正缺字并统一为校勘后文本。",
        "source": "维基文库、易学网",
    },
    ("谦", "益"): {
        "text": "狡兔趯趯，犬良逐咋。雄雉受害，为鹰所获。",
        "reason": "补正残损叠字。",
        "source": "维基文库、易学网",
    },
    ("豫", "需"): {
        "text": "毡裘膻国，文礼不饬。跨马控弦，伐我都邑。",
        "reason": "补正缺字与误字。",
        "source": "维基文库、易学网",
    },
    ("蛊", "坤"): {
        "text": "軥軥轠轠，岁暮编敝。宠名弃捐，君襄在位。",
        "reason": "该条原文多处损坏，按在线古籍源整体补正。",
        "source": "易学网",
    },
}

HEX_NAME_PATTERN = "|".join(
    sorted(set(HEX_ORDER + list(HEX_ALIASES.keys()) + ["中"]), key=len, reverse=True)
)
TITLE_RE = re.compile(rf"^(?P<from>{HEX_NAME_PATTERN})之(?P<to>{HEX_NAME_PATTERN})-?$")
COMPACT_RE = re.compile(rf"^(?P<to>{HEX_NAME_PATTERN})\s+(?P<text>.+)$")
PAIR_REF = rf"(?:{HEX_NAME_PATTERN})之(?:{HEX_NAME_PATTERN})"

INLINE_NOTE_PATTERNS = [
    re.compile(r"(?:故|人|九|无|觀|观)?一作[^）]{0,24}）"),
    re.compile(r"(?:又作|一本作|一本无末句|当作|紡當作|此二句疑衍)[^）]{0,24}）?"),
]
TRAILING_NOTE_PATTERNS = [
    re.compile(rf"(?:[（(]?(?:{PAIR_REF})(?:[，、, ]*{PAIR_REF})*）?)$"),
    re.compile(
        r"(?:[（(]?(?:[^。]*?(?:一本|一作|又作|当作|疑衍|此二句|故一作|人一作|九一作|无一作|观又作|觀又作)[^。]*)）?)$"
    ),
]


def normalize_hex_name(name: str) -> str:
    return HEX_ALIASES.get(name, name)


def normalize_raw_text(text: str) -> str:
    text = text.replace("\u3000", " ").strip()
    text = re.sub(r"^[.\s]+", "", text)
    text = re.sub(r"\s+", "", text)
    return text


def strip_notes(text: str) -> tuple[str, list[str]]:
    notes: list[str] = []
    working = text

    while True:
        changed = False
        for pattern in TRAILING_NOTE_PATTERNS:
            match = pattern.search(working)
            if not match:
                continue
            note = match.group(0).strip()
            if not note:
                continue
            notes.append(note)
            working = working[: match.start()].rstrip("，、；： ")
            changed = True
            break
        if not changed:
            break

    for pattern in INLINE_NOTE_PATTERNS:
        working = pattern.sub("", working)

    working = re.sub(r"[（(][^）)]*[）)]", "", working)
    working = working.replace("  ", "")
    working = re.sub(r"([，。！？；：、]){2,}", r"\1", working)
    working = working.strip("，、；： ")

    cleaned_notes = []
    for note in notes:
        note = note.strip("（）() ")
        if note:
            cleaned_notes.append(note)
    return working, cleaned_notes


def clean_entry_text(pair: tuple[str, str], raw_text: str) -> tuple[str, str, list[str], dict | None]:
    raw_text = normalize_raw_text(raw_text)
    correction = CORRECTIONS.get(pair)

    if correction:
        cleaned_text = correction["text"]
        notes = []
    else:
        cleaned_text, notes = strip_notes(raw_text)

    cleaned_text = normalize_raw_text(cleaned_text)
    if cleaned_text and cleaned_text[-1] not in "。！？":
        cleaned_text += "。"
    return raw_text, cleaned_text, notes, correction


def parse_entries(lines: list[str]) -> list[dict]:
    entries: list[dict] = []
    index = 0

    while index < len(lines):
        stripped = lines[index].strip()
        if not stripped:
            index += 1
            continue

        if stripped.startswith("■■■此起为") or stripped.startswith("■■■") and stripped.endswith("■■■"):
            index += 1
            continue

        candidate = TITLE_FIXUPS.get(stripped, stripped)
        title_match = TITLE_RE.match(candidate)
        if title_match and "之" in candidate:
            from_name = normalize_hex_name(title_match.group("from"))
            to_name = normalize_hex_name(title_match.group("to"))
            if index + 1 >= len(lines):
                raise ValueError(f"条目 {candidate} 缺少正文。")
            body = lines[index + 1].strip()
            entries.append({"from": from_name, "to": to_name, "raw": body, "line": index + 1})
            index += 2
            continue

        compact_heading = normalize_hex_name(stripped)
        if "之" not in stripped and compact_heading in HEX_ORDER:
            for offset in range(1, 65):
                compact_line = lines[index + offset].replace("\u3000", " ").lstrip(". ").strip()
                compact_match = COMPACT_RE.match(compact_line)
                if not compact_match:
                    raise ValueError(
                        f"紧凑格式解析失败：第 {index + offset + 1} 行 -> {compact_line!r}"
                    )
                to_name = normalize_hex_name(compact_match.group("to"))
                body = compact_match.group("text")
                entries.append(
                    {"from": compact_heading, "to": to_name, "raw": body, "line": index + offset + 1}
                )
            index += 65
            continue

        index += 1

    return entries


def build_entries() -> list[dict]:
    lines = RAW_TEXT_PATH.read_text(encoding="utf-8").splitlines()
    parsed = parse_entries(lines)
    if len(parsed) != 4096:
        raise ValueError(f"解析结果不是 4096 条，而是 {len(parsed)} 条。")

    seen: set[tuple[str, str]] = set()
    built: list[dict] = []
    for item in parsed:
        pair = (item["from"], item["to"])
        if pair in seen:
            raise ValueError(f"发现重复条目：{pair[0]}之{pair[1]}")
        seen.add(pair)

        raw_text, cleaned_text, notes, correction = clean_entry_text(pair, item["raw"])
        built.append(
            {
                "key": f"{pair[0]}->{pair[1]}",
                "from": pair[0],
                "to": pair[1],
                "rawText": raw_text,
                "text": cleaned_text,
                "notes": notes,
                "corrected": bool(correction),
                "correctionReason": correction["reason"] if correction else "",
                "correctionSource": correction["source"] if correction else "",
                "sourceLine": item["line"],
            }
        )

    missing = [(a, b) for a in HEX_ORDER for b in HEX_ORDER if (a, b) not in seen]
    if missing:
        raise ValueError(f"仍有缺漏条目：{missing[:5]}")

    return built


def write_corrected_text(entries: list[dict]) -> None:
    parts = []
    for entry in entries:
        parts.append(f"{entry['from']}之{entry['to']}\n{entry['text']}")
    CORRECTED_TEXT_PATH.write_text("\n\n".join(parts) + "\n", encoding="utf-8")


def write_data_js(entries: list[dict]) -> None:
    payload = {
        "meta": {
            "title": "焦氏易林卦象检索",
            "entryCount": len(entries),
            "correctionCount": sum(1 for item in entries if item["corrected"]),
            "noteCount": sum(1 for item in entries if item["notes"]),
            "sources": SOURCES,
        },
        "trigrams": TRIGRAMS,
        "hexagrams": HEXAGRAMS,
        "entries": entries,
    }
    DATA_JS_PATH.write_text(
        "window.JIAOSHI_YILIN_DATA = " + json.dumps(payload, ensure_ascii=False, separators=(",", ":")) + ";\n",
        encoding="utf-8",
    )


def main() -> None:
    entries = build_entries()
    write_corrected_text(entries)
    write_data_js(entries)
    print(
        json.dumps(
            {
                "entries": len(entries),
                "corrected": sum(1 for item in entries if item["corrected"]),
                "withNotes": sum(1 for item in entries if item["notes"]),
                "outputText": str(CORRECTED_TEXT_PATH),
                "outputData": str(DATA_JS_PATH),
            },
            ensure_ascii=False,
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
