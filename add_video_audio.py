
import os
import subprocess
import pyttsx3
import imageio_ffmpeg

VIDEO_DIR = r"backend\static\videos"
FFMPEG = imageio_ffmpeg.get_ffmpeg_exe()

clips = [
    ("hello.mp4", "Hello! Welcome to SignAI Zimbabwe."),
    ("thank_you.mp4", "Thank you. This is a SignAI Zimbabwe demonstration.")
]

engine = pyttsx3.init()
engine.setProperty("rate", 145)
engine.setProperty("volume", 1.0)

for filename, narration in clips:
    video_path = os.path.join(VIDEO_DIR, filename)
    audio_path = os.path.join(VIDEO_DIR, filename.replace(".mp4", ".wav"))
    output_path = os.path.join(VIDEO_DIR, filename.replace(".mp4", "_audio.mp4"))

    print("Creating narration for:", filename)

    engine.save_to_file(narration, audio_path)
    engine.runAndWait()

    command = [
        FFMPEG, "-y",
        "-stream_loop", "-1",
        "-i", video_path,
        "-i", audio_path,
        "-map", "0:v:0",
        "-map", "1:a:0",
        "-c:v", "libx264",
        "-pix_fmt", "yuv420p",
        "-c:a", "aac",
        "-shortest",
        output_path
    ]

    subprocess.run(command, check=True)
    print("Created narrated video:", output_path)

print("Both narrated test videos are ready!")
