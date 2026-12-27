# /// script
# requires-python = ">=3.12"
# dependencies = [
#     "pypdfium2",
#     "pillow",
# ]
# ///

"""
PDF をページごとの PNG にする（pdftoppm・pdfinfo の代わり。Linux・macOS・Windows で動く）。

使い方:
  uv run pdf2png.py %{SOURCE_NAME}.pdf -o %{EXAM_DIR}/intermediates/images        (200dpi、page-1.png, page-2.png …)
  uv run pdf2png.py solutions.pdf -o %{OUT_DIR} --dpi 70 --sheet                    (確認用。全ページを並べた画像も作り、余白の多いページを表示する)
  uv run pdf2png.py solutions.pdf --info                                          (ページ数だけ表示)
  uv run pdf2png.py %{SOURCE_NAME}.pdf -o %{OUT_DIR} --pages 1 --rotate 180       (上下逆さまのページを回して書き出す)
  uv run pdf2png.py %{SOURCE_NAME}.pdf -o %{OUT_DIR} --pages 1 --crop 0.1 0.5 0.9 0.9 --dpi 250   (一部を拡大して読む)
"""

import argparse
import sys
from pathlib import Path

import pypdfium2 as pdfium


def utf8_console():
    for s in (sys.stdout, sys.stderr):
        if hasattr(s, "reconfigure"):
            s.reconfigure(encoding="utf-8", errors="replace")


def convert(
    pdf: Path,
    outdir: Path,
    dpi: int,
    prefix: str,
    pages: list[int] | None,
    rotate: int = 0,
    crop: list[float] | None = None,
) -> list[Path]:
    outdir.mkdir(parents=True, exist_ok=True)
    doc = pdfium.PdfDocument(pdf)
    outs = []
    for n in pages or range(1, len(doc) + 1):
        img = doc[n - 1].render(scale=dpi / 72).to_pil()
        if rotate:
            img = img.rotate(-rotate, expand=True)  # 時計回りに回す
        if crop:
            x0, y0, x1, y1 = crop
            img = img.crop((int(img.width * x0), int(img.height * y0), int(img.width * x1), int(img.height * y1)))
        out = outdir / f"{prefix}-{n}.png"
        img.save(out)
        outs.append(out)
        print(f"保存しました: {out}（{img.width}×{img.height}）")
    return outs


SHEET_PAGES = 12  # 一覧画像 1 枚に並べるページ数。多すぎると、縮んで読めなくなる
SPARSE = 0.5  # 内容がページの高さのこの割合より上で終わっていたら、余白の多いページとして表示する


def sheets(images: list[Path], outdir: Path, prefix: str) -> list[Path]:
    """一覧画像を作る。SHEET_PAGES ページを超えるときは、-sheet-1.png、-sheet-2.png … に分ける。"""
    for old in [outdir / f"{prefix}-sheet.png", *outdir.glob(f"{prefix}-sheet-[0-9]*.png")]:
        old.unlink(missing_ok=True)  # 前回の一覧が残ると、古いページを見てしまう
    groups = [images[i : i + SHEET_PAGES] for i in range(0, len(images), SHEET_PAGES)]
    if len(groups) == 1:
        return [sheet(groups[0], outdir / f"{prefix}-sheet.png")]
    return [sheet(g, outdir / f"{prefix}-sheet-{k}.png") for k, g in enumerate(groups, 1)]


def report_sparse(images: list[Path], numbers: list[int]):
    """下の余白が多いページを表示する（章の末尾の数行だけが、次のページに溢れたときに気づくため）。"""
    from PIL import Image

    found = []
    for n, p in zip(numbers, images):
        im = Image.open(p).convert("L")
        box = im.point(lambda v: 255 if v < 245 else 0).getbbox()  # 白以外の範囲
        bottom = box[3] / im.height if box else 0
        if bottom < SPARSE:
            found.append(f"{n} ページ（上から {bottom:.0%} まで）")
    print("余白の多いページ: " + ("、".join(found) if found else "なし"))


def sheet(images: list[Path], out: Path, cols: int = 4) -> Path:
    """ページ画像を格子状に並べた 1 枚を作る（全体の崩れを一度に見るため）。"""
    from PIL import Image

    ims = [Image.open(p) for p in images]
    w = max(i.width for i in ims)
    h = max(i.height for i in ims)
    cols = min(cols, len(ims))
    rows = -(-len(ims) // cols)
    gap = 10
    canvas = Image.new("RGB", (cols * w + (cols + 1) * gap, rows * h + (rows + 1) * gap), (160, 160, 160))
    for k, im in enumerate(ims):
        r, c = divmod(k, cols)
        canvas.paste(im, (gap + c * (w + gap), gap + r * (h + gap)))
    canvas.save(out)
    print(f"一覧画像: {out}")
    return out


if __name__ == "__main__":
    utf8_console()
    ap = argparse.ArgumentParser(description="PDF をページごとの PNG にする")
    ap.add_argument("pdf", type=Path)
    ap.add_argument("-o", "--outdir", type=Path, help="出力先（なければ作る）")
    ap.add_argument("--dpi", type=int, default=200, help="解像度（既定 200。読むだけなら 120、ODT の確認は 70 以上）")
    ap.add_argument("--prefix", default="page", help="ファイル名の頭（既定 page → page-1.png）")
    ap.add_argument("--pages", type=int, nargs="+", help="書き出すページ（1 始まり）。省くとすべて")
    ap.add_argument("--rotate", type=int, choices=[90, 180, 270], help="時計回りに回す角度。逆さまにスキャンされたページ用")
    ap.add_argument(
        "--crop",
        type=float,
        nargs=4,
        metavar=("X0", "Y0", "X1", "Y1"),
        help="書き出す範囲。左上と右下を 0〜1 の割合で指定する（回転のあとの画像に対して）。手書きを拡大して読むときに使う",
    )
    ap.add_argument("--sheet", action="store_true", help=f"全ページを並べた一覧画像も作り、余白の多いページを表示する（{SHEET_PAGES} ページごとに 1 枚）")
    ap.add_argument("--info", action="store_true", help="ページ数を表示するだけ")
    args = ap.parse_args()

    if args.info:
        print(f"ページ数: {len(pdfium.PdfDocument(args.pdf))}")
        sys.exit()
    if not args.outdir:
        ap.error("-o で出力先を指定してください")
    if args.crop and not (0 <= args.crop[0] < args.crop[2] <= 1 and 0 <= args.crop[1] < args.crop[3] <= 1):
        ap.error("--crop は X0 < X1、Y0 < Y1 で、すべて 0〜1 の範囲にしてください")
    outs = convert(args.pdf, args.outdir, args.dpi, args.prefix, args.pages, args.rotate or 0, args.crop)
    if args.sheet:
        sheets(outs, args.outdir, args.prefix)
        report_sparse(outs, args.pages or list(range(1, len(outs) + 1)))
