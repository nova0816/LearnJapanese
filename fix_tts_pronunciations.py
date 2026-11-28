import os
import json
import asyncio
import edge_tts

# Map of (turn_id) -> list of (old_substr, new_substr) to apply to tts_text
TTS_FIXES = {
    "dine_01": [("今すぐ入れそうな", "今すぐハイれそうな"), ("今すぐはいれそうな", "今すぐハイれそうな")],
    "date_04": [("はい、1日は「ついたち」", "はい、ついたちは「ついたち」")],
    "date_05": [("営業時間は何時から何時まででしょうか", "営業時間は、なんじからなんじまででしょうか")],
    "trans_05": [("乗り場のホームは何番線になりますか", "乗り場のホームは、なんばんせんになりますか")],
    "suzu_05": [("顔写真の撮影にはどれくらい時間がかかりますか", "顔写真の撮影には、どれくらい時間がかかりますか")],
    "lego_06": [("大人の方がいらっしゃいましたら", "大人のかたがいらっしゃいましたら")],
    "shop_04": [("お取り置き（保留）の手配", "お取り置きの手配")],
}

def apply_fixes(text, rules):
    out = text
    for old, new in rules:
        out = out.replace(old, new)
    return out

async def gen_pair(audio_id, tts_text, speaker_role, audio_dir):
    voice = "ja-JP-KeitaNeural" if speaker_role == "user" else "ja-JP-NanamiNeural"
    clean_tts = tts_text.lstrip("….").strip()
    for suffix, rate, label in [("", "+0%", "Normal"), ("_slow", "-25%", "Slow")]:
        out_path = os.path.join(audio_dir, f"{audio_id}{suffix}.mp3")
        for attempt in range(3):
            try:
                comm = edge_tts.Communicate(text=clean_tts, voice=voice, rate=rate)
                await comm.save(out_path)
                if os.path.getsize(out_path) > 500:
                    print(f"[{audio_id}{suffix}] Regenerated {label} -> {clean_tts[:45]}...")
                    break
            except Exception as e:
                print(f"[{audio_id}{suffix}] Error attempt {attempt+1}: {e}")
                await asyncio.sleep(1.5)

async def main():
    json_path = "sentences.json"
    audio_dir = "audio"

    with open(json_path, "r", encoding="utf-8") as f:
        sentences = json.load(f)

    jobs = []

    for item in sentences:
        sid = item["id"]
        if sid not in TTS_FIXES:
            continue
        rules = TTS_FIXES[sid]
        old_tts = item.get("tts_text") or item["japanese_raw"]
        new_tts = apply_fixes(old_tts, rules)
        if new_tts != old_tts:
            item["tts_text"] = new_tts
            role = item.get("speaker_role", "user")
            jobs.append((sid, new_tts, role))

            for sub in item.get("sub_sentences", []):
                old_sub_tts = sub.get("tts_text") or sub["japanese_raw"]
                new_sub_tts = apply_fixes(old_sub_tts, rules)
                if new_sub_tts != old_sub_tts:
                    sub["tts_text"] = new_sub_tts
                    if sub["audio_id"] != sid:
                        jobs.append((sub["audio_id"], new_sub_tts, role))

    with open(json_path, "w", encoding="utf-8") as f:
        json.dump(sentences, f, ensure_ascii=False, indent=2)
    print(f"Updated sentences.json. Regenerating {len(jobs)} audio pairs ({len(jobs)*2} MP3 files)...")

    await asyncio.gather(*(gen_pair(aid, tts, role, audio_dir) for aid, tts, role in jobs))

    # Re-embed sentences.json into index.html
    with open("index.html", "r", encoding="utf-8") as f:
        html = f.read()

    start_marker = "const DEFAULT_SENTENCES = ["
    end_marker = "\n    // ==========================================\n    // APPLICATION STATE"
    s_idx = html.index(start_marker)
    e_idx = html.index(end_marker, s_idx)
    new_block = "const DEFAULT_SENTENCES = " + json.dumps(sentences, ensure_ascii=False, indent=2) + ";\n"
    html = html[:s_idx] + new_block + html[e_idx:]

    with open("index.html", "w", encoding="utf-8") as f:
        f.write(html)
    print("Re-embedded updated DEFAULT_SENTENCES into index.html!")

if __name__ == "__main__":
    asyncio.run(main())
