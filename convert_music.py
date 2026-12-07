from pathlib import Path
from PIL import Image
import struct
import math

ROOT = Path(__file__).resolve().parent
SOURCE_DIR = ROOT / "mp3"
OUTPUT_DIR = ROOT / "music_png"

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

# 今回変換する3曲
TRACKS = [
    "禁書目録",
    "アポカリプス",
    "クリムゾンカーニバル",
]

success = 0
failed = 0

for title in TRACKS:
    source = SOURCE_DIR / f"{title}.mp3"
    output = OUTPUT_DIR / f"{title}.png"
    temp = OUTPUT_DIR / f"{title}.tmp.png"

    try:
        # MP3データを読み込む
        data = source.read_bytes()

        # 先頭4バイトに音源サイズを格納
        header = struct.pack(">I", len(data))
        payload = header + data

        # 画像サイズを計算
        width = 1024
        height = math.ceil(len(payload) / (width * 3))

        # 不足分をゼロで埋める
        capacity = width * height * 3
        payload += bytes(capacity - len(payload))

        # 一時PNGを生成
        image = Image.frombytes(
            "RGB", (width, height), payload
        )
        image.save(temp, format="PNG")

        # 復元データを検証
        with Image.open(temp) as image:
            raw = image.convert("RGB").tobytes()

        audio_size = struct.unpack(">I", raw[:4])[0]
        restored = raw[4:4 + audio_size]

        if restored != data:
            raise ValueError("復元データ不一致")

        # 検証成功後に既存PNGを上書き
        temp.replace(output)

        success += 1
        print(f"[成功] {source.name} → {output.name}")
        print(f"       {output.stat().st_size:,} bytes")

    except Exception as error:
        failed += 1

        if temp.exists():
            temp.unlink()

        print(f"[失敗] {title}: {error}")

print()
print("=" * 40)
print(f"対象曲数: {len(TRACKS)}")
print(f"変換成功: {success}")
print(f"変換失敗: {failed}")
print(f"出力先: {OUTPUT_DIR}")
print("=" * 40)