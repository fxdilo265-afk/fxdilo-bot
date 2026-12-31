#!/usr/bin/env python3
"""Санҷиши техникии видеои амудӣ: "чашм" (кадрҳо) ва "гӯш" (садо).

Истифода: python3 tools/check_video.py video.mp4 [папкаи_натиҷа]
Код 0: хатои техникӣ нест. 1: ислоҳ лозим. 2: файл хонда нашуд.
Мазмун ва маънои гапро намесанҷад: барои он sheet.jpg ва транскриптро бинед.
"""
import json
import re
import subprocess
import sys
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")


def run(*cmd):
    return subprocess.run(cmd, capture_output=True, encoding="utf-8", errors="replace")


def num(pattern, text):
    found = re.findall(pattern, text)
    return float(found[-1]) if found else None


def main():
    if len(sys.argv) not in (2, 3):
        print(__doc__)
        return 2
    src = str(Path(sys.argv[1]).resolve())
    out = Path(sys.argv[2] if len(sys.argv) == 3 else "check").resolve()
    probe = run("ffprobe", "-v", "error", "-show_streams", "-show_format", "-of", "json", src)
    if probe.returncode:
        print("Файл хонда нашуд:", probe.stderr.strip())
        return 2
    info = json.loads(probe.stdout)
    video = next((s for s in info["streams"] if s["codec_type"] == "video"), None)
    audio = next((s for s in info["streams"] if s["codec_type"] == "audio"), None)
    if not video:
        print("Дар файл тасвир нест")
        return 2
    length = float(info["format"]["duration"])
    w, h = video["width"], video["height"]
    for side in video.get("side_data_list", []):
        if abs(int(side.get("rotation", 0))) % 180 == 90:
            w, h = h, w
    fix, note = [], []

    if abs(w / h - 9 / 16) > 0.02:
        fix.append(f"Андоза {w}x{h}: 9:16 нест")
    elif w < 1080:
        note.append(f"Сифат {w}x{h}: беҳтараш 1080x1920")
    if length > 90:
        note.append(f"Дарозӣ {length:.0f}с: барои Reels дароз аст")

    eye = run("ffmpeg", "-hide_banner", "-i", src, "-an", "-vf",
              "blackdetect=d=0.4:pix_th=0.10,freezedetect=n=-60dB:d=2", "-f", "null", "-")
    if eye.returncode:
        fix.append("Тасвир то охир хонда нашуд: файл вайрон аст")
    for a, b in re.findall(r"black_start:([\d.]+) black_end:([\d.]+)", eye.stderr):
        fix.append(f"Экрани сиёҳ {float(a):.1f}-{float(b):.1f}с")
    for a in re.findall(r"freeze_start: ([\d.]+)", eye.stderr):
        note.append(f"Тасвир аз {float(a):.1f}с шах шудааст")

    lufs = peak = None
    if not audio:
        fix.append("Садо нест")
    else:
        ear = run("ffmpeg", "-hide_banner", "-i", src, "-vn", "-af",
                  "silencedetect=n=-45dB:d=1.5,ebur128=peak=true", "-f", "null", "-")
        lufs = num(r"I:\s+(-?[\d.]+) LUFS", ear.stderr)
        peak = num(r"Peak:\s+(-?[\d.]+) dBFS", ear.stderr)
        if ear.returncode or lufs is None:
            fix.append("Садо чен карда нашуд")
        elif lufs < -20:
            fix.append(f"Садо паст аст: {lufs} LUFS (ҳадаф тақрибан -14)")
        elif lufs > -9:
            fix.append(f"Садо аз ҳад баланд аст: {lufs} LUFS (ҳадаф тақрибан -14)")
        if peak is not None and peak > 0:
            note.append(f"Садо метавонад хир-хир кунад: пик {peak} dBFS")
        for a in re.findall(r"silence_start: (-?[\d.]+)", ear.stderr):
            note.append(f"Хомӯшӣ аз {max(0, float(a)):.1f}с")

    out.mkdir(parents=True, exist_ok=True)
    sheet = out / "sheet.jpg"
    made = run("ffmpeg", "-v", "error", "-y", "-i", src, "-vf",
               f"fps=20/{length},scale=360:-2,tile=5x4", "-frames:v", "1", str(sheet))
    if made.returncode:
        fix.append("sheet.jpg сохта нашуд")

    print(f"{w}x{h}, {length:.1f}с, садо {lufs} LUFS, пик {peak} dBFS")
    for item in fix:
        print("ИСЛОҲ:", item)
    for item in note:
        print("ДИҚҚАТ:", item)
    print("Кадрҳо:", sheet)
    print("НАТИҶА:", "ИСЛОҲ ЛОЗИМ" if fix else "хатои техникӣ нест")
    return 1 if fix else 0


if __name__ == "__main__":
    sys.exit(main())
