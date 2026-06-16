import os
from moviepy import VideoFileClip, AudioFileClip, concatenate_videoclips


def assemble_video(clip_paths: list, audio_paths: list, output_path: str,
                   on_progress=None) -> str:
    clips = []

    for i, (cp, ap) in enumerate(zip(clip_paths, audio_paths)):
        if not os.path.exists(cp) or not os.path.exists(ap):
            continue
        video = VideoFileClip(cp)
        audio = AudioFileClip(ap)
        # Trim video to audio length if needed
        if video.duration > audio.duration:
            video = video.subclipped(0, audio.duration)
        clip = video.with_audio(audio)
        clips.append(clip)
        if on_progress:
            on_progress(i + 1, len(clip_paths))

    if not clips:
        raise ValueError("No valid clips to assemble")

    final = concatenate_videoclips(clips, method="compose")
    final.write_videofile(
        output_path,
        fps=24,
        codec="libx264",
        audio_codec="aac",
        temp_audiofile=output_path + ".temp_audio.m4a",
        remove_temp=True,
        logger=None,
    )
    final.close()
    for c in clips:
        c.close()

    return output_path
