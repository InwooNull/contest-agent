"""폼에 넣은 글이 원문과 글자 하나까지 같은지 대조한다.

브라우저 자동 입력으로 한글을 넣으면 글자가 바뀌는 일이 있다(예: 컬러 → 컨러).
입력 후 페이지에서 읽어 온 값을 파일로 저장하고 원문 파일과 비교한다.

사용
  python -I -X utf8 tools/text_check.py <원문.txt> <입력된값.txt> [--ignore-space]
결과: 같으면 "OK", 다르면 다른 위치마다 앞뒤 문맥을 보여 주고 종료코드 1
"""
import argparse
import difflib
import sys
import unicodedata
from pathlib import Path


def norm(s, ignore_space):
    s = unicodedata.normalize("NFC", s.replace("\r\n", "\n").strip())
    return "".join(s.split()) if ignore_space else s


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("expected")
    ap.add_argument("actual")
    ap.add_argument("--ignore-space", action="store_true", help="공백·줄바꿈 차이는 무시")
    a = ap.parse_args()
    e = norm(Path(a.expected).read_text(encoding="utf-8"), a.ignore_space)
    t = norm(Path(a.actual).read_text(encoding="utf-8"), a.ignore_space)
    if e == t:
        print(f"OK ({len(e)}자 일치)")
        return
    sm = difflib.SequenceMatcher(None, e, t, autojunk=False)
    n = 0
    for op, i1, i2, j1, j2 in sm.get_opcodes():
        if op == "equal":
            continue
        n += 1
        ctx = e[max(0, i1 - 8):i1]
        print(f"[{n}] {op} @원문 {i1}: …{ctx}[{e[i1:i2]}] → [{t[j1:j2]}]")
    print(f"다름 {n}곳 (원문 {len(e)}자 / 입력 {len(t)}자)")
    sys.exit(1)


if __name__ == "__main__":
    main()
