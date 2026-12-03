#!/usr/bin/env python3
"""主張の樹形図の形を点検する。

主張ごとに根拠と〔前提〕が1つ以上あるか、※の付いた前提がいくつあるかを数える。
中身の正しさは確かめない。

使い方: python3 check_tree.py <樹形図のファイル>
終了コード: 0=形の問題なし、1=根拠か前提の無い主張がある、2=主張が1つも見つからない
"""
from __future__ import annotations

import re
import sys
from dataclasses import dataclass, field
from pathlib import Path

BRANCH = re.compile(r"^(?P<indent>[│\s]*)[├└]─\s*(?P<body>.*)$")
CLAIM = re.compile(r"^(?P<id>[A-Z]\d+)\s+(?P<text>.+)$")


@dataclass
class Claim:
    cid: str
    text: str
    column: int
    evidence: int = 0
    premises: int = 0
    added: list[str] = field(default_factory=list)


@dataclass
class Result:
    claims: list[Claim]
    top_premises: int
    top_added: list[str]


def _column(line: str) -> int:
    for i, ch in enumerate(line):
        if ch in "├└":
            return i
    return -1


def parse(text: str) -> Result:
    claims: list[Claim] = []
    top_premises = 0
    top_added: list[str] = []
    current: Claim | None = None
    for raw in text.splitlines():
        line = raw.rstrip()
        m = BRANCH.match(line)
        col = _column(line)
        if m:
            body = m.group("body")
            cm = CLAIM.match(body)
            if cm:
                current = Claim(cm.group("id"), cm.group("text"), col)
                claims.append(current)
                continue
            if current is not None and col <= current.column:
                current = None
            if "〔前提〕" in body:
                if current is None:
                    top_premises += 1
                else:
                    current.premises += 1
            if "根拠：" in body and current is not None:
                current.evidence += 1
        # 前提の続きの行（括弧の説明）の行末にある※も拾う
        if line.endswith("※") and "※：" not in line:
            label = line.strip(" │├└─")
            if current is None:
                top_added.append(label)
            else:
                current.added.append(label)
    return Result(claims, top_premises, top_added)


def report(res: Result) -> int:
    if not res.claims:
        print("主張が見つかりません（罫線のあとに A1 のような番号で始まる行が必要です）")
        return 2
    bad = 0
    print(f"結論全体の前提: {res.top_premises}（※ {len(res.top_added)}）")
    for c in res.claims:
        flags = []
        if c.evidence == 0:
            flags.append("根拠なし")
        if c.premises == 0:
            flags.append("前提なし")
        bad += bool(flags)
        note = "、".join(flags) if flags else "OK"
        print(f"{c.cid} 根拠 {c.evidence} / 前提 {c.premises}（※ {len(c.added)}） {note}  {c.text}")
    total_added = len(res.top_added) + sum(len(c.added) for c in res.claims)
    print(f"※の付いた行: {total_added}（レポートに書き足す候補）")
    return 1 if bad else 0


def main(argv: list[str]) -> int:
    if len(argv) != 2:
        print(__doc__)
        return 2
    path = Path(argv[1])
    if not path.is_file():
        print(f"ファイルがありません: {path}")
        return 2
    return report(parse(path.read_text(encoding="utf-8")))


if __name__ == "__main__":
    sys.exit(main(sys.argv))
