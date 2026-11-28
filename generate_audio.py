import os
import json
import asyncio
import edge_tts

async def generate_sentence_audio(item, audio_dir, sem):
    async with sem:
        s_id = item["id"]
        text = item.get("tts_text") or item["japanese_raw"]
        speaker_role = item.get("speaker_role", "user")
        
        # Speaker A (User/Traveler/Customer): Keita (Male)
        # Speaker B (Staff/Clerk/Receptionist): Nanami (Female)
        voice = "ja-JP-KeitaNeural" if speaker_role == "user" else "ja-JP-NanamiNeural"
        
        normal_file = os.path.join(audio_dir, f"{s_id}.mp3")
        slow_file = os.path.join(audio_dir, f"{s_id}_slow.mp3")
        
        # 1. Normal Speed
        if not os.path.exists(normal_file):
            try:
                communicate = edge_tts.Communicate(text=text, voice=voice, rate="+0%")
                await communicate.save(normal_file)
                print(f"[{s_id}] Generated Normal ({voice})")
            except Exception as e:
                print(f"[{s_id}] Error generating normal: {e}")
        
        # 2. Slow Speed (-25% rate)
        if not os.path.exists(slow_file):
            try:
                communicate_slow = edge_tts.Communicate(text=text, voice=voice, rate="-25%")
                await communicate_slow.save(slow_file)
                print(f"[{s_id}] Generated Slow ({voice})")
            except Exception as e:
                print(f"[{s_id}] Error generating slow: {e}")

async def main():
    json_path = "sentences.json"
    audio_dir = "audio"
    os.makedirs(audio_dir, exist_ok=True)
    
    with open(json_path, "r", encoding="utf-8") as f:
        sentences = json.load(f)
        
    print(f"Generating audio for {len(sentences)} sentences...")
    sem = asyncio.Semaphore(5) # limit concurrent requests
    tasks = [generate_sentence_audio(item, audio_dir, sem) for item in sentences]
    await asyncio.gather(*tasks)
    print("All audio generation finished!")

if __name__ == "__main__":
    asyncio.run(main())
