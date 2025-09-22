from moviepy import * #VideoFileClip, AudioFileClip, TextClip, CompositeVideoClip, CompositeAudioClip, ImageClip
import os, random
import tempfile

def load_random_file(directory, extensions=None):
    files = [
        f for f in os.listdir(directory)
        if os.path.isfile(os.path.join(directory, f))
    ]

    if extensions:
        files = [f for f in files if os.path.splitext(f)[1].lower() in extensions]

    if not files:
        return None

    return os.path.join(directory, random.choice(files))

def generate_video(
    vid_path: str,
    title: str,
    segments: list[dict],
    audio_path: str,
    thumbnail_path: str = None,
    bg_audio_path: str = None,
    output_path: str = "output_with_subs.mp4"
):
    # --- Configure temp folder ---
    project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    custom_temp_dir = os.path.join(project_root, "data", "temp")
    os.makedirs(custom_temp_dir, exist_ok=True)
    tempfile.tempdir = custom_temp_dir

    # --- Load video and narration audio ---
    video = VideoFileClip(load_random_file(vid_path))
    narration_audio = AudioFileClip(audio_path)



    # --- Prepare background audio if provided ---
    if bg_audio_path:
        bg_audio = (AudioFileClip(bg_audio_path)).with_volume_scaled(0.05)
        # Loop or trim to match narration length

        if bg_audio.duration > narration_audio.duration:
            bg_audio = bg_audio.subclipped(0, narration_audio.duration)

        #NEED TO FIX IF CLIPS ARE TOO SHORT for video and audio
        '''
        if bg_audio.duration < narration_audio.duration:
            bg_audio = bg_audio.fx(lambda clip: clip.loop(duration=narration_audio.duration))
        else:
            bg_audio = bg_audio.subclipped(0, narration_audio.duration)
        '''
        # Combine narration + background
        combined_audio = CompositeAudioClip([bg_audio, narration_audio])
    else:
        combined_audio = narration_audio

    # --- Prepare background video if shorter than audio ---
    if video.duration < narration_audio.duration:
        clips = []
        total_dur = 0
        while total_dur < narration_audio.duration:
            clip = VideoFileClip(load_random_file(vid_path))
            clips.append(clip)
            total_dur += clip.duration
        video = concatenate_videoclips(clips).subclipped(0, narration_audio.duration)
    else:
        video = video.subclipped(0, narration_audio.duration)

    # Attach combined audio to video and trim video to audio duration
    video = video.with_duration(narration_audio.duration).with_audio(combined_audio)

    # --- Collect all clips ---
    all_clips = [video]

    # --- Thumbnail overlay for first n words ---
    n = len(title.split())
    if thumbnail_path and len(segments) >= n:
        start_time = segments[0]["start"]
        end_time = segments[n - 1]["end"]

        thumbnail_clip = (
            ImageClip(thumbnail_path)
            .with_start(start_time)
            .with_duration(end_time - start_time)
            .resized(width=video.w * 0.8)
            .with_position(("center", "center"))
        )
        all_clips.append(thumbnail_clip)

    # --- Add subtitles ---
    for seg in segments[n:]:
        start, end, text = seg["start"], seg["end"], seg["text"]
        subtitle = (
            TextClip(
                text=text + "\n",
                font=r"C:\Windows\Fonts\arialbd.ttf",
                font_size=120,
                color="white",
                stroke_color="black",
                stroke_width=2,
                method="caption",
                size=(int(video.w * 0.8), None)
            )
            .with_start(start)
            .with_duration(end - start)
            .with_position(("center", "center"))
        )
        all_clips.append(subtitle)

    # --- Composite all clips ---
    final = CompositeVideoClip(all_clips, size=video.size)

    # --- Export video ---
    temp_audio_path = os.path.join(custom_temp_dir, "temp-audio.m4a")
    final.write_videofile(
        output_path,
        codec="libx264",
        audio_codec="aac",
        fps=24,
        bitrate="4000k",
        threads=8,
        preset="ultrafast",
        temp_audiofile=temp_audio_path,
        remove_temp=True
    )

    return output_path