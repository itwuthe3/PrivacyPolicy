#!/usr/bin/env python3
"""KanjiVG の SVG から、小1〜小3の漢字(440字)の書き順データ(画ごとの点の列)を作る。

使い方: python3 -I tools/convert_kanjivg.py <KanjiVG の kanji フォルダ>
        例: KanjiVG のリリース(kanjivg-YYYYMMDD-main.zip)を展開した中の kanji/
入力:   tools/data/kyoiku_kanji.txt(学年別漢字配当表)、tools/data/stroke_fixes.json(書き順の直し。任意)
出力:   App/Resources/kanji_strokes.json

ライセンス: KanjiVG は Ulrich Apel の著作物で、CC BY-SA 3.0 で配布されている(https://kanjivg.tagaini.net)。
出力のデータは KanjiVG を変えたもの(曲線を点の列にした。直した字は stroke_fixes.json に記録)で、
同じ CC BY-SA 3.0 で配布する。アプリのほかの部分(コード・絵・音声)は、このライセンスの対象ではない。
"""
import json
import math
import re
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
KANJI_LIST = ROOT / "tools" / "data" / "kyoiku_kanji.txt"
FIXES = ROOT / "tools" / "data" / "stroke_fixes.json"
OUT = ROOT / "App" / "Resources" / "kanji_strokes.json"
SVG_NS = "{http://www.w3.org/2000/svg}"
STEP = 3.0  # 点の間隔(KanjiVG の 109×109 の座標で)


def grade_lists():
    grades = {}
    for line in KANJI_LIST.read_text(encoding="utf-8").splitlines():
        if line and line[0].isdigit():
            grade, chars = line.split()
            grades[int(grade)] = chars
    return grades


TOKEN = re.compile(r"[MmCcSsLlZzHhVv]|-?(?:\d+\.?\d*|\.\d+)(?:e-?\d+)?")


def cubic(p0, p1, p2, p3, t):
    u = 1 - t
    return (u**3 * p0[0] + 3 * u * u * t * p1[0] + 3 * u * t * t * p2[0] + t**3 * p3[0],
            u**3 * p0[1] + 3 * u * u * t * p1[1] + 3 * u * t * t * p2[1] + t**3 * p3[1])


def path_points(d):
    """SVG のパスを、細かい点の列にする(曲線はベジェを細かく切る)。"""
    tokens = TOKEN.findall(d)
    i = 0
    cmd = None
    cur = (0.0, 0.0)
    last_ctrl = None
    points = []

    def nums(n):
        nonlocal i
        values = [float(tokens[i + k]) for k in range(n)]
        i += n
        return values

    while i < len(tokens):
        if tokens[i].isalpha():
            cmd = tokens[i]
            i += 1
            if cmd in "Zz":
                continue
        rel = cmd.islower()
        c = cmd.upper()
        if c == "M":
            x, y = nums(2)
            cur = (cur[0] + x, cur[1] + y) if rel else (x, y)
            points.append(cur)
            last_ctrl = None
            cmd = "l" if rel else "L"  # M のあとに続く座標は直線
        elif c == "L":
            x, y = nums(2)
            cur = (cur[0] + x, cur[1] + y) if rel else (x, y)
            points.append(cur)
            last_ctrl = None
        elif c in "HV":
            (v,) = nums(1)
            if c == "H":
                cur = (cur[0] + v if rel else v, cur[1])
            else:
                cur = (cur[0], cur[1] + v if rel else v)
            points.append(cur)
            last_ctrl = None
        elif c in "CS":
            if c == "C":
                x1, y1, x2, y2, x, y = nums(6)
                p1 = (cur[0] + x1, cur[1] + y1) if rel else (x1, y1)
            else:
                x2, y2, x, y = nums(4)
                p1 = (2 * cur[0] - last_ctrl[0], 2 * cur[1] - last_ctrl[1]) if last_ctrl else cur
            p2 = (cur[0] + x2, cur[1] + y2) if rel else (x2, y2)
            p3 = (cur[0] + x, cur[1] + y) if rel else (x, y)
            for k in range(1, 17):
                points.append(cubic(cur, p1, p2, p3, k / 16))
            last_ctrl = p2
            cur = p3
        else:
            raise ValueError(f"未対応のパス: {cmd}")
    return points


def resample(points, step=STEP):
    """点の間隔をそろえる(なぞりの判定と、書き順のアニメの速さをそろえるため)。"""
    if len(points) < 2:
        return points
    out = [points[0]]
    carry = 0.0
    for a, b in zip(points, points[1:]):
        seg = math.dist(a, b)
        if seg == 0:
            continue
        t = step - carry
        while t <= seg:
            out.append((a[0] + (b[0] - a[0]) * t / seg, a[1] + (b[1] - a[1]) * t / seg))
            t += step
        carry = seg - (t - step)
    if math.dist(out[-1], points[-1]) > 0.5:
        out.append(points[-1])
    return out


def strokes_of(svg_path):
    tree = ET.parse(svg_path)
    paths = [p for p in tree.iter(f"{SVG_NS}path")]
    paths.sort(key=lambda p: int(p.get("id").rsplit("-s", 1)[1]))
    return [resample(path_points(p.get("d"))) for p in paths]


def main():
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    folder = Path(sys.argv[1])
    fixes = json.loads(FIXES.read_text(encoding="utf-8")) if FIXES.exists() else {}
    chars = {}
    for grade, text in sorted(grade_lists().items()):
        for ch in text:
            strokes = strokes_of(folder / f"{ord(ch):05x}.svg")
            fix = fixes.get(ch)
            if fix and "order" in fix:
                # 書き順の直し: 新しい順番で、KanjiVG の画の番号(1から)を並べる。
                strokes = [strokes[n - 1] for n in fix["order"]]
            # 座標は 0〜109 を10倍した整数にして、ファイルを小さくする。
            chars[ch] = {"grade": grade,
                         "strokes": [[[round(x * 10), round(y * 10)] for x, y in s] for s in strokes]}
    data = {
        "source": "KanjiVG (https://kanjivg.tagaini.net), copyright Ulrich Apel",
        "license": "CC BY-SA 3.0 (https://creativecommons.org/licenses/by-sa/3.0/)",
        "changes": "曲線を点の列にした。書き順を直した字は tools/data/stroke_fixes.json に記録。",
        "size": 1090,
        "chars": chars,
    }
    OUT.write_text(json.dumps(data, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    print(f"{len(chars)}字を書き出した: {OUT} ({OUT.stat().st_size // 1024}KB)")


if __name__ == "__main__":
    main()
