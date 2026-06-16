import edge_tts
import asyncio
import os

# High-quality free voices
VOICES = {
    "male_us": "en-US-GuyNeural",
    "female_us": "en-US-JennyNeural",
    "male_uk": "en-GB-RyanNeural",
    "female_uk": "en-GB-SoniaNeural",
    "male_au": "en-AU-WilliamNeural",
}

DEFAULT_VOICE = "male_us"


async def generate_section_voiceover(text: str, output_path: str, voice_key: str = DEFAULT_VOICE) -> str:
    voice = VOICES.get(voice_key, VOICES[DEFAULT_VOICE])
    communicate = edge_tts.Communicate(text, voice, rate="+5%")
    await communicate.save(output_path)
    return output_path


async def generate_voiceovers_for_sections(sections: list, job_dir: str, voice_key: str = DEFAULT_VOICE) -> list:
    paths = []
    for i, section in enumerate(sections):
        path = os.path.join(job_dir, f"audio_{i:03d}.mp3")
        paths.append(path)
        await generate_section_voiceover(section["narration"], path, voice_key)

    return paths
