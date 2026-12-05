import os
import re
import sys
import json
import subprocess
from concurrent.futures import ThreadPoolExecutor
import imageio_ffmpeg

FFMPEG = imageio_ffmpeg.get_ffmpeg_exe()

def measure_file(path):
    p = subprocess.run(
        [FFMPEG, "-i", path, "-af", "ebur128=framelog=quiet,volumedetect", "-f", "null", "-"],
        capture_output=True, text=True
    )
    lufs = re.findall(r"I:\s+(-?\d+\.\d+)\s+LUFS", p.stderr)
    mx = re.findall(r"max_volume:\s+(-?\d+\.\d+)\s+dB", p.stderr)
    return (float(lufs[-1]) if lufs else None, float(mx[-1]) if mx else None)

def build_file_list():
    with open("sentences.json", "r", encoding="utf-8") as f:
        data = json.load(f)

    files = {}  # path -> role ('user' or 'staff')
    for item in data:
        sid = item["id"]
        role = item.get("speaker_role", "user")
        for suf in ["", "_slow"]:
            p = os.path.join("audio", f"{sid}{suf}.mp3")
            if os.path.exists(p):
                files[p] = role
        for sub in item.get("sub_sentences", []):
            aid = sub["audio_id"]
            for suf in ["", "_slow"]:
                p = os.path.join("audio", f"{aid}{suf}.mp3")
                if os.path.exists(p):
                    files[p] = role
    return files

def measure_summary(files_dict, label):
    items = list(files_dict.items())
    def job(pair):
        path, role = pair
        lufs, mx = measure_file(path)
        return (path, role, lufs, mx)

    with ThreadPoolExecutor(max_workers=8) as ex:
        results = list(ex.map(job, items))

    m = [r for r in results if r[1] == "user" and r[2] is not None]
    f = [r for r in results if r[1] == "staff" and r[2] is not None]
    m_avg = sum(r[2] for r in m) / len(m)
    f_avg = sum(r[2] for r in f) / len(f)
    m_peak = max(r[3] for r in m)
    f_peak = max(r[3] for r in f)
    print(f"\n=== {label} ({len(results)} files) ===")
    print(f"  Male   (Keita,  n={len(m):3d}): avg={m_avg:.2f} LUFS (min={min(r[2] for r in m):.1f}, max={max(r[2] for r in m):.1f}, peak={m_peak:.1f} dB)")
    print(f"  Female (Nanami, n={len(f):3d}): avg={f_avg:.2f} LUFS (min={min(r[2] for r in f):.1f}, max={max(r[2] for r in f):.1f}, peak={f_peak:.1f} dB)")
    print(f"  Delta (Female - Male): {f_avg - m_avg:+.2f} LUFS")
    return m_avg, f_avg

def apply_gain(args):
    path, gain_db = args
    tmp_path = path + ".tmp.mp3"
    # Apply exact linear volume gain + transparent true-peak limiter at -1.0 dBFS to prevent any clipping
    af = f"volume={gain_db:+.2f}dB,alimiter=limit=-1dB:level=false:attack=5:release=50"
    p = subprocess.run(
        [
            FFMPEG, "-y", "-i", path,
            "-af", af,
            "-c:a", "libmp3lame", "-b:a", "48k", "-ar", "24000", "-ac", "1",
            tmp_path
        ],
        capture_output=True, text=True
    )
    if p.returncode != 0 or not os.path.exists(tmp_path) or os.path.getsize(tmp_path) < 500:
        raise RuntimeError(f"FFmpeg failed on {path}: {p.stderr[-300:]}")
    os.replace(tmp_path, path)
    return path

def main():
    dry_run = "--dry-run" in sys.argv
    files = build_file_list()
    print(f"Total audio files mapped: {len(files)}")

    m_avg, f_avg = measure_summary(files, "BEFORE CALIBRATION")

    # Target loudness: midpoint slightly boosted to -18.0 LUFS for crisp mobile listening
    target_lufs = -18.0
    male_gain = round(target_lufs - m_avg, 2)
    female_gain = round(target_lufs - f_avg, 2)
    print(f"\nPlanned uniform speaker calibration -> Target {target_lufs:.1f} LUFS:")
    print(f"  Male   (Keita)  gain: {male_gain:+.2f} dB")
    print(f"  Female (Nanami) gain: {female_gain:+.2f} dB")

    if dry_run:
        print("\nDry run complete. No files modified.")
        return

    jobs = [(p, male_gain if role == "user" else female_gain) for p, role in files.items()]
    with ThreadPoolExecutor(max_workers=8) as ex:
        list(ex.map(apply_gain, jobs))
    print(f"\nProcessed all {len(jobs)} MP3 files!")

    measure_summary(files, "AFTER CALIBRATION")

if __name__ == "__main__":
    main()
