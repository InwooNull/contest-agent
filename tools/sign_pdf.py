"""PDF의 서명 자리('(서명)', '(인)' 등)를 글자 좌표로 찾아 서명 이미지를 얹는다.

사용
  python -I -X utf8 tools/sign_pdf.py <입력.pdf> <출력.pdf> --sig <서명.png>
         [--marker "(서명)"] [--near "참가자"] [--which last|first|all] [--pages 1,3]
         [--place left|over] [--scale 2.6] [--preview <폴더>]

- 서명 이미지는 contests/_서명/ 에 둔다(공개 저장소에 올라가지 않음). 사용자가 지정한 파일만 쓴다.
- --near: 같은 줄에 이 글자로 시작하는 단어가 있는 자리만 고른다(예: 참가자, 대표자, 신청인).
  법정대리인·팀원 칸처럼 비워 둘 자리는 --near 로 걸러낸다.
- --which: 조건에 맞는 자리가 여러 개일 때 페이지별로 가장 아래(last)/위(first)/전부(all).
- --place left: 표시 글자 바로 앞(이름과 '(서명)' 사이)에 걸치게, over: 표시 글자 위에 겹치게.
- 텍스트가 없는 PDF(이미지 PDF)는 위치를 못 찾으므로 tools/hwp_pages_to_pdf.py 로 만든 PDF를 쓴다.
- 결과는 반드시 --preview PNG로 눈으로 확인한다.
"""
import argparse
import io
import sys
from pathlib import Path

import pymupdf
from PIL import Image


def load_sig(path):
    """투명/흰 배경 서명을 여백 없이 자르고, 잉크만 남긴 RGBA PNG 바이트와 가로세로비를 돌려준다."""
    im = Image.open(path).convert("RGBA")
    bg = Image.new("RGBA", im.size, (255, 255, 255, 255))
    gray = Image.alpha_composite(bg, im).convert("L")
    box = gray.point(lambda v: 255 if v < 200 else 0).getbbox()
    if box:
        gray = gray.crop(box)
    ink = Image.new("RGBA", gray.size, (20, 20, 20, 255))
    ink.putalpha(gray.point(lambda v: 255 - v))
    buf = io.BytesIO()
    ink.save(buf, "PNG")
    return buf.getvalue(), ink.width / ink.height


def find_spots(page, marker, near):
    """marker 위치(Rect) 목록. 뷰어 PDF는 '(서명)'이 '(' '서명' ')'로 쪼개지는 경우가 있어 둘 다 찾는다."""
    words = page.get_text("words")
    core = marker.strip("()[] ")
    spots = [pymupdf.Rect(w[:4]) for w in words if w[4] in (marker, core)]
    if not spots:  # 공백 없이 다른 글자와 붙어 있는 경우
        spots = list(page.search_for(marker))
    if near:
        anchors = [pymupdf.Rect(w[:4]) for w in words if w[4].startswith(near)]
        spots = [s for s in spots if any(abs(a.y0 - s.y0) < 5 for a in anchors)]
    return sorted(spots, key=lambda r: (r.y0, r.x0)), words


def gap_left(words, r):
    """같은 줄에서 r 바로 왼쪽 단어(이름 등)의 오른쪽 끝 x. 없으면 None."""
    xs = [w[2] for w in words if abs(w[1] - r.y0) < 5 and w[2] <= r.x0 + 1
          and w[4] not in ("(", "(서명)", "서명")]
    return max(xs) if xs else None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("src")
    ap.add_argument("out")
    ap.add_argument("--sig", required=True, help="서명 이미지 (contests/_서명/...png)")
    ap.add_argument("--marker", default="(서명)")
    ap.add_argument("--near", help="같은 줄에 있어야 하는 단어의 시작 글자 (예: 참가자)")
    ap.add_argument("--which", choices=["last", "first", "all"], default="last")
    ap.add_argument("--pages", help="서명할 쪽 번호(1부터), 쉼표 구분. 생략하면 전체")
    ap.add_argument("--place", choices=["left", "over"], default="left")
    ap.add_argument("--scale", type=float, default=2.6, help="서명 높이 = 글자 높이 x scale")
    ap.add_argument("--preview", help="서명한 쪽 PNG를 저장할 폴더")
    a = ap.parse_args()

    sig, ratio = load_sig(a.sig)
    doc = pymupdf.open(a.src)
    want = {int(p) for p in a.pages.split(",")} if a.pages else None
    total = 0
    for no, page in enumerate(doc, 1):
        if want and no not in want:
            continue
        spots, words = find_spots(page, a.marker, a.near)
        if not spots:
            continue
        if a.which == "last":
            spots = [spots[-1]]
        elif a.which == "first":
            spots = [spots[0]]
        for r in spots:
            h = (r.y1 - r.y0) * a.scale
            w = h * ratio
            cy = (r.y0 + r.y1) / 2
            if a.place == "left":
                # 이름과 '(서명)' 사이 빈칸에 들어가게: 빈칸보다 넓으면 줄인다(이름을 덮지 않게)
                left = gap_left(words, r)
                right = r.x0 + (r.x1 - r.x0) * 0.25  # '(' 에 살짝 걸치게
                if left is not None and w > right - left - 4:
                    w = max(right - left - 4, 10)
                    h = w / ratio
                box = pymupdf.Rect(right - w, cy - h / 2, right, cy + h / 2)
            else:
                cx = (r.x0 + r.x1) / 2
                box = pymupdf.Rect(cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2)
            page.insert_image(box, stream=sig, keep_proportion=True, overlay=True)
            total += 1
            print(f"p{no} 서명 @ {[round(v) for v in box]}")
        if a.preview:
            Path(a.preview).mkdir(parents=True, exist_ok=True)
            page.get_pixmap(dpi=110).save(Path(a.preview) / f"signed_p{no}.png")
    if total == 0:
        sys.exit(f"서명 자리를 찾지 못했습니다: marker={a.marker!r} near={a.near!r}")
    Path(a.out).parent.mkdir(parents=True, exist_ok=True)
    doc.save(a.out, garbage=3, deflate=True)
    print(f"saved {a.out} (서명 {total}곳)")


if __name__ == "__main__":
    main()
