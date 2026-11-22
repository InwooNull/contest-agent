"""hwp MCP가 렌더링한 SVG 페이지들을 Edge 헤드리스로 인쇄해 PDF 하나로 만든다.

한글 뷰어 + PDF 프린터 + 키 입력 자동화(SendKeys)는 키보드·한글 입력 환경에 따라 실패하므로,
키 입력 없이 끝나는 이 방식을 기본으로 쓴다.

순서
  1. hwp MCP `render_hwp_all_pages(file_path=<채운.hwpx>, output_dir=<pages폴더>)`
  2. python -I -X utf8 tools/hwp_pages_to_pdf.py <pages폴더> <출력.pdf> [--preview <미리보기폴더>]
  3. 미리보기 PNG를 눈으로 확인 (체크박스 글자, 표 깨짐, 칸 넘침, 쪽수)

- SVG 글자는 벡터로 남아 PDF에서 텍스트 검색·서명 위치 찾기(tools/sign_pdf.py)가 된다.
- 렌더러는 '글자처럼 취급' 표 안에서 쪽을 넘기지 못한다. 쪽수가 중요한 기획서는 한글 뷰어로도 쪽수를 확인한다.
"""
import argparse
import html
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

EDGE_CANDIDATES = [
    r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
    r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
    r"C:\Program Files\Google\Chrome\Application\chrome.exe",
]
CHECK_CHARS = "□■☐☑☒▣◻◼✓✔"


def find_browser():
    for p in EDGE_CANDIDATES:
        if os.path.exists(p):
            return p
    for name in ("msedge", "chrome", "chromium"):
        p = shutil.which(name)
        if p:
            return p
    sys.exit("Edge/Chrome을 찾지 못했습니다. EDGE_CANDIDATES에 경로를 추가하세요.")


def svg_size(text):
    m = re.search(r'<svg[^>]*\bwidth="([\d.]+)"[^>]*\bheight="([\d.]+)"', text)
    if not m:
        sys.exit("SVG 크기를 읽지 못했습니다.")
    return float(m.group(1)), float(m.group(2))


def build_html(pages):
    texts = [p.read_text(encoding="utf-8") for p in pages]
    w, h = svg_size(texts[0])  # 96dpi px

    def mm(px):
        return px * 25.4 / 96

    divs = []
    for t in texts:
        t = re.sub(r"^<\?xml[^>]*>", "", t).strip()
        divs.append(f'<div class="pg">{t}</div>')
    body = "\n".join(divs)
    return f"""<!doctype html><html><head><meta charset="utf-8"><title>{html.escape(pages[0].parent.name)}</title>
<style>
@page {{ size: {mm(w):.2f}mm {mm(h):.2f}mm; margin: 0; }}
html, body {{ margin: 0; padding: 0; background: #fff; }}
.pg {{ width: {w}px; height: {h}px; overflow: hidden; page-break-after: always; break-after: page; }}
.pg:last-child {{ page-break-after: auto; break-after: auto; }}
.pg svg {{ display: block; width: {w}px; height: {h}px; }}
</style></head><body>
{body}
</body></html>"""


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("pages_dir", help="render_hwp_all_pages가 만든 page_001.svg ... 폴더")
    ap.add_argument("out_pdf")
    ap.add_argument("--preview", help="페이지별 PNG를 저장할 폴더 (확인용)")
    a = ap.parse_args()

    pages = sorted(Path(a.pages_dir).glob("page_*.svg"))
    if not pages:
        sys.exit(f"SVG 페이지가 없습니다: {a.pages_dir}")
    out = Path(a.out_pdf).resolve()
    out.parent.mkdir(parents=True, exist_ok=True)
    if out.exists():
        out.unlink()

    with tempfile.TemporaryDirectory() as tmp:
        page_html = Path(tmp) / "doc.html"
        page_html.write_text(build_html(pages), encoding="utf-8")
        cmd = [find_browser(), "--headless", "--disable-gpu", "--no-pdf-header-footer",
               f"--user-data-dir={Path(tmp) / 'profile'}",  # 실행 중인 브라우저 세션과 분리
               f"--print-to-pdf={out}", page_html.as_uri()]
        subprocess.run(cmd, check=False, timeout=120,
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    if not out.exists() or out.stat().st_size < 1000:
        sys.exit("PDF 생성 실패")

    import pymupdf
    doc = pymupdf.open(out)
    print(f"saved {out} ({doc.page_count}쪽, SVG {len(pages)}쪽)")
    if doc.page_count != len(pages):
        print("경고: PDF 쪽수와 SVG 쪽수가 다릅니다. 미리보기로 확인하세요.")
    for i, page in enumerate(doc, 1):
        marks = "".join(c for c in page.get_text() if c in CHECK_CHARS)
        if marks:
            print(f"  p{i} 체크박스 글자: {marks}")
        if a.preview:
            Path(a.preview).mkdir(parents=True, exist_ok=True)
            page.get_pixmap(dpi=110).save(Path(a.preview) / f"p{i}.png")
    if a.preview:
        print(f"preview → {Path(a.preview).resolve()}")


if __name__ == "__main__":
    main()
