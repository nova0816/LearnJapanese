import os
import re
import json
import asyncio
import edge_tts

# Explicit 1-to-1 Chinese splits for the 3 items where Chinese merged the greeting with a comma
CUSTOM_ZH_SPLITS = {
    "rest_02": [
        "明白了。",
        "醬汁會幫您用小碟子分開端上。",
        "請問還有其他不敢吃的食材嗎？"
    ],
    "lego_03": [
        "謝謝您。",
        "太好了，順利過關了呢。",
        "另外，我們有3個大人和2個小孩，一台遊樂設施車廂可以1個大人帶著2個小孩一起坐嗎？"
    ],
    "sci_05": [
        "明白了。",
        "我們也有自備保暖外套。",
        "在實驗集合時間之前，大概需要在何處等候呢？"
    ],
}

def split_jp(text):
    return [p.strip() for p in re.findall(r'[^。！？]+[。！？]?', text) if p.strip()]

def split_ro(text):
    t = text.replace('...', '<<<ELLIPSIS>>>')
    return [p.strip().replace('<<<ELLIPSIS>>>', '...') for p in re.findall(r'[^.!?]+[.!?]?', t) if p.strip()]

async def gen_audio(audio_id, tts_text, speaker_role, audio_dir, sem):
    async with sem:
        voice = "ja-JP-KeitaNeural" if speaker_role == "user" else "ja-JP-NanamiNeural"
        clean_tts = tts_text.lstrip("….").strip()
        normal_file = os.path.join(audio_dir, f"{audio_id}.mp3")
        slow_file = os.path.join(audio_dir, f"{audio_id}_slow.mp3")

        for target_file, rate, label in [
            (normal_file, "+0%", "Normal"),
            (slow_file, "-25%", "Slow"),
        ]:
            if os.path.exists(target_file) and os.path.getsize(target_file) > 1000:
                continue
            for attempt in range(3):
                try:
                    comm = edge_tts.Communicate(text=clean_tts, voice=voice, rate=rate)
                    await comm.save(target_file)
                    if os.path.getsize(target_file) > 500:
                        print(f"[{audio_id}] Generated {label}")
                        break
                except Exception as e:
                    print(f"[{audio_id}] {label} attempt {attempt+1} error: {e}")
                    await asyncio.sleep(1.5)

async def main():
    json_path = "sentences.json"
    audio_dir = "audio"
    os.makedirs(audio_dir, exist_ok=True)

    with open(json_path, "r", encoding="utf-8") as f:
        sentences = json.load(f)

    audio_jobs = []
    total_sub = 0

    for item in sentences:
        sid = item["id"]
        jp_parts = split_jp(item["japanese_raw"])
        ruby_parts = split_jp(item["japanese_ruby"])
        tts_parts = split_jp(item.get("tts_text") or item["japanese_raw"])
        ro_parts = split_ro(item["romaji"])
        zh_parts = CUSTOM_ZH_SPLITS.get(sid, split_jp(item["chinese"]))

        assert len(jp_parts) == len(ruby_parts) == len(tts_parts) == len(ro_parts) == len(zh_parts), (
            f"Mismatch in {sid}: jp={len(jp_parts)}, ruby={len(ruby_parts)}, "
            f"tts={len(tts_parts)}, ro={len(ro_parts)}, zh={len(zh_parts)}"
        )

        subs = []
        for idx in range(len(jp_parts)):
            sub_id = f"{sid}_s{idx+1}"
            audio_id = sid if len(jp_parts) == 1 else sub_id
            sub_obj = {
                "sub_id": sub_id,
                "audio_id": audio_id,
                "japanese_raw": jp_parts[idx],
                "tts_text": tts_parts[idx],
                "japanese_ruby": ruby_parts[idx],
                "romaji": ro_parts[idx],
                "chinese": zh_parts[idx],
            }
            subs.append(sub_obj)
            total_sub += 1
            if len(jp_parts) > 1:
                audio_jobs.append((audio_id, tts_parts[idx], item.get("speaker_role", "user")))

        item["sub_sentences"] = subs

    with open(json_path, "w", encoding="utf-8") as f:
        json.dump(sentences, f, ensure_ascii=False, indent=2)

    print(f"Updated sentences.json: {len(sentences)} turns, {total_sub} sub-sentences.")
    print(f"Generating audio for {len(audio_jobs)} sub-sentences (x2 normal & slow = {len(audio_jobs)*2} files)...")

    sem = asyncio.Semaphore(8)
    tasks = [gen_audio(aid, tts, role, audio_dir, sem) for aid, tts, role in audio_jobs]
    await asyncio.gather(*tasks)

    # Verify all audio files exist and are valid
    missing = []
    for item in sentences:
        for sub in item["sub_sentences"]:
            aid = sub["audio_id"]
            for suffix in ["", "_slow"]:
                fp = os.path.join(audio_dir, f"{aid}{suffix}.mp3")
                if not os.path.exists(fp) or os.path.getsize(fp) < 500:
                    missing.append(fp)

    if missing:
        print(f"WARNING: {len(missing)} missing/empty audio files:", missing[:10])
    else:
        print(f"ALL {total_sub * 2} sub-sentence audio mappings verified successfully!")

if __name__ == "__main__":
    asyncio.run(main())
