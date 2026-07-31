#!/usr/bin/env bash
# *.html から PDF（pdf/）と LINE 送信用の分割 PNG（png/）を再生成する
# 使い方: bash build.sh                        … このフォルダの *.html すべて
#         bash build.sh 重複組合せ_基本.html   … 指定分だけ
# 必要なもの: Google Chrome（Windows）, python + Pillow + numpy
set -euo pipefail

cd "$(dirname "$0")"
DIR="$(pwd)"
WINDIR="$(cygpath -w "$DIR")"
CHROME="$LOCALAPPDATA/Google/Chrome/Application/chrome.exe"

# PNG キャプチャの高さ上限（デバイススケール2倍なので実効 2 × CAP px）
WIN_H=20000

mkdir -p pdf png

targets=("$@")
if [ ${#targets[@]} -eq 0 ]; then
  # index.html は一覧ページなので PDF にしない
  targets=()
  for f in *.html; do [ "$f" = "index.html" ] || targets+=("$f"); done
fi

for html in "${targets[@]}"; do
  stem="${html%.html}"
  url=$(WINPATH="$WINDIR\\$html" python -c "import os,pathlib,urllib.parse; print(pathlib.Path(os.environ['WINPATH']).as_uri())")

  "$CHROME" --headless=new --disable-gpu --no-pdf-header-footer \
    --print-to-pdf="$WINDIR\\pdf\\$stem.pdf" "$url"

  "$CHROME" --headless=new --disable-gpu --hide-scrollbars \
    --force-device-scale-factor=2 --window-size=760,$WIN_H \
    --screenshot="$WINDIR\\_full_raw.png" "$url"

  STEM="$stem" WIN_H="$WIN_H" python - <<'PY'
from PIL import Image, ImageChops
import numpy as np, glob, os, sys

stem = os.environ['STEM']
cap = int(os.environ['WIN_H']) * 2   # --force-device-scale-factor=2

for f in glob.glob(f'png/{stem}_*.png'):
    os.remove(f)

im = Image.open('_full_raw.png').convert('RGB')
bbox = ImageChops.difference(im, Image.new('RGB', im.size, (255, 255, 255))).getbbox()
if bbox[3] >= cap - 2:
    sys.exit(f'  !! 内容が {cap}px の上限に達しました。ページが途中で切れています。'
             f'build.sh の WIN_H を増やしてください（現在 {os.environ["WIN_H"]}）。')
im = im.crop((0, 0, im.size[0], bbox[3] + 40))

a = np.asarray(im)
H, W = a.shape[0], a.shape[1]
white = (a > 248).all(axis=2).all(axis=1)   # 全部白の行 = 安全に切れる位置

target, cuts, pos = 2600, [0], 0
while H - pos > target * 1.35:
    t, best = pos + target, None
    for d in range(420):
        for c in (t - d, t + d):
            if 0 < c < H and white[c]:
                best = c
                break
        if best:
            break
    cuts.append(best or t)
    pos = cuts[-1]
cuts.append(H)

for i in range(len(cuts) - 1):
    im.crop((0, cuts[i], W, cuts[i + 1])).save(f'png/{stem}_{i + 1}.png')
    print(f'  png/{stem}_{i + 1}.png  h={cuts[i + 1] - cuts[i]}')
PY
  rm -f "$DIR/_full_raw.png"
done
