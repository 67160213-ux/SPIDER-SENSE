#!/usr/bin/env python3
"""
scan_ai_text.py - สแกนไฟล์เว็บหา "ข้อความที่มีลักษณะเหมือนเขียนด้วย AI"

หมายเหตุ: ไม่มีวิธีพิสูจน์ได้ 100% ว่าข้อความมาจาก AI สคริปต์นี้จับ
"สัญญาณ" (artifact ที่หลุดมา, สำนวนคลีเช่, โครงสร้างซ้ำๆ) แล้วให้คะแนน
ผลลัพธ์ต้องให้คนตรวจซ้ำก่อนแก้เสมอ

ใช้งาน:
  python scan_ai_text.py <path> [--format text|json] [--min-score 2] [--apply-report out.json]
"""
import argparse
import json
import re
import sys
from pathlib import Path

EXTS = {".html", ".htm", ".jsx", ".tsx", ".js", ".ts", ".vue", ".svelte",
        ".astro", ".md", ".mdx", ".php", ".njk", ".liquid", ".hbs", ".json"}
SKIP_DIRS = {"node_modules", ".git", "dist", "build", ".next", ".nuxt",
             "vendor", ".agent", "__pycache__", "coverage"}

# (regex, weight, category, label)
# weight 3 = หลักฐานชัด (artifact), 2 = สำนวนคลีเช่, 1 = สัญญาณอ่อน
PATTERNS = [
    # --- artifact ที่หลุดมาจากแชท AI ---
    (r"as an ai (language )?model", 3, "artifact", "As an AI language model"),
    (r"ในฐานะ\s*(ai|เอไอ|โมเดลภาษา|ปัญญาประดิษฐ์)", 3, "artifact", "ในฐานะ AI"),
    (r"\bi hope this (helps|email finds you)", 3, "artifact", "I hope this helps"),
    (r"\b(certainly|sure|absolutely)[!,]\s+here('s| is| are)", 3, "artifact", "Certainly! Here's"),
    (r"\bhere('s| is) (a|an|the) (revised|updated|rewritten|draft)", 3, "artifact", "Here's a revised..."),
    (r"หวังว่าข้อมูลนี้จะเป็นประโยชน์", 3, "artifact", "หวังว่าข้อมูลนี้จะเป็นประโยชน์"),
    (r"\[(your|company|brand|insert)[^\]]{0,30}\]", 3, "artifact", "placeholder [Your ...]"),
    (r"lorem ipsum", 2, "placeholder", "Lorem ipsum"),
    # --- สำนวนคลีเช่ภาษาอังกฤษ ---
    (r"in today'?s (fast[- ]paced|digital|ever[- ]changing|modern) (world|age|landscape)", 2, "cliche", "In today's fast-paced world"),
    (r"in the ever[- ](evolving|changing|growing)", 2, "cliche", "In the ever-evolving..."),
    (r"\bdelve[sd]?\b", 2, "cliche", "delve"),
    (r"\bunlock (the )?(power|potential|full)", 2, "cliche", "unlock the power/potential"),
    (r"\belevate your\b", 2, "cliche", "elevate your"),
    (r"take your .{1,40} to the next level", 2, "cliche", "to the next level"),
    (r"\bgame[- ]chang(er|ing)\b", 2, "cliche", "game-changer"),
    (r"\bseamless(ly)?\b", 1, "cliche", "seamless"),
    (r"\b(cutting[- ]edge|state[- ]of[- ]the[- ]art)\b", 1, "cliche", "cutting-edge"),
    (r"\b(tapestry|testament to|navigate the complexit)", 2, "cliche", "tapestry / testament to"),
    (r"it'?s (important|worth) (to note|noting)", 2, "cliche", "it's worth noting"),
    (r"look no further", 2, "cliche", "look no further"),
    (r"whether you'?re an? .{1,40} or an? ", 2, "cliche", "Whether you're a ... or a ..."),
    (r"\b(revolutioni[sz]e|supercharge|unleash|empower)\b", 1, "cliche", "revolutionize/unleash/empower"),
    (r"\b(holistic|robust|comprehensive) (solution|approach|suite)", 1, "cliche", "robust/holistic solution"),
    (r"\bin conclusion\b", 1, "cliche", "In conclusion"),
    # --- สำนวนคลีเช่ภาษาไทยแบบ AI/แปลตรง ---
    (r"ในยุคที่.{0,30}(เปลี่ยนแปลง|ก้าวหน้า|ดิจิทัล)", 2, "cliche", "ในยุคที่...เปลี่ยนแปลงอย่างรวดเร็ว"),
    (r"ในโลกที่.{0,20}(เปลี่ยนแปลง|หมุนเร็ว|ดิจิทัล)", 2, "cliche", "ในโลกที่เปลี่ยนแปลง..."),
    (r"ยกระดับ(ธุรกิจ|ประสบการณ์|คุณ)", 2, "cliche", "ยกระดับ..."),
    (r"ปลดล็อก(ศักยภาพ|พลัง|ความสามารถ)", 2, "cliche", "ปลดล็อกศักยภาพ"),
    (r"(เปลี่ยนเกม|ไร้รอยต่อ|ล้ำสมัย|ครบวงจรที่สุด)", 1, "cliche", "เปลี่ยนเกม/ไร้รอยต่อ/ล้ำสมัย"),
    (r"ไม่ว่าคุณจะเป็น.{1,40}หรือ", 2, "cliche", "ไม่ว่าคุณจะเป็น...หรือ..."),
    (r"สัมผัสประสบการณ์(ใหม่|ที่เหนือ|อันยอดเยี่ยม)", 1, "cliche", "สัมผัสประสบการณ์..."),
    (r"ก้าวสู่(ระดับ|ขั้น)ถัดไป", 2, "cliche", "ก้าวสู่ระดับถัดไป"),
    (r"ตอบโจทย์(ทุก|ความต้องการ)", 1, "cliche", "ตอบโจทย์ทุก..."),
]

EMOJI_RE = re.compile("[\U0001F300-\U0001FAFF\u2600-\u27BF]")
TAG_RE = re.compile(r"<[^>]+>")
COMPILED = [(re.compile(p, re.I), w, c, l) for p, w, c, l in PATTERNS]


def visible_text(line: str) -> str:
    """ตัด tag ออก เหลือข้อความที่คนเห็นเป็นหลัก (ประมาณการ)"""
    return TAG_RE.sub(" ", line).strip()


def scan_line(line: str):
    text = visible_text(line)
    if len(text) < 8:
        return []
    hits = []
    for rx, weight, cat, label in COMPILED:
        m = rx.search(text)
        if m:
            hits.append({"label": label, "category": cat,
                         "weight": weight, "match": m.group(0)})
    # สัญญาณเชิงโครงสร้างแบบอ่อน
    if text.count("—") >= 2:
        hits.append({"label": "em dash หนาแน่น", "category": "style",
                     "weight": 1, "match": "—"})
    if EMOJI_RE.match(text) and len(text) > 20:
        hits.append({"label": "ขึ้นต้นประโยคด้วย emoji", "category": "style",
                     "weight": 1, "match": text[:2]})
    return hits


def iter_files(root: Path):
    if root.is_file():
        yield root
        return
    for p in root.rglob("*"):
        if p.is_file() and p.suffix.lower() in EXTS \
                and not (set(p.parts) & SKIP_DIRS):
            yield p


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("path")
    ap.add_argument("--format", choices=["text", "json"], default="text")
    ap.add_argument("--min-score", type=int, default=2,
                    help="คะแนนรวมต่อบรรทัดขั้นต่ำที่จะรายงาน (default 2)")
    args = ap.parse_args()

    findings = []
    for f in iter_files(Path(args.path)):
        try:
            lines = f.read_text(encoding="utf-8").splitlines()
        except (UnicodeDecodeError, OSError):
            continue
        for i, line in enumerate(lines, 1):
            hits = scan_line(line)
            score = sum(h["weight"] for h in hits)
            if score >= args.min_score:
                findings.append({
                    "file": str(f), "line": i, "score": score,
                    "severity": "high" if score >= 3 else "medium",
                    "signals": [h["label"] for h in hits],
                    "text": line.strip()[:240],
                })

    findings.sort(key=lambda x: (-x["score"], x["file"], x["line"]))

    if args.format == "json":
        json.dump(findings, sys.stdout, ensure_ascii=False, indent=2)
        return

    if not findings:
        print("ไม่พบสัญญาณข้อความสไตล์ AI ที่ผ่านเกณฑ์")
        return
    print(f"พบ {len(findings)} บรรทัดที่น่าสงสัย\n")
    for r in findings:
        print(f"[{r['severity'].upper()} score={r['score']}] {r['file']}:{r['line']}")
        print(f"   สัญญาณ: {', '.join(r['signals'])}")
        print(f"   ข้อความ: {r['text']}\n")


if __name__ == "__main__":
    main()
