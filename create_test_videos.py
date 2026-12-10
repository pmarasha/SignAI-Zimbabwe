
import os
import numpy as np
import imageio.v2 as imageio
from PIL import Image, ImageDraw, ImageFont

OUTPUT_DIR = r"backend\static\videos"
os.makedirs(OUTPUT_DIR, exist_ok=True)

def create_video(filename, title, subtitle):
    frames = []

    for i in range(45):
        image = Image.new("RGB", (640, 360), (15, 35, 65))
        draw = ImageDraw.Draw(image)

        draw.rounded_rectangle(
            (40, 40, 600, 320),
            radius=25,
            fill=(30, 65, 110),
            outline=(80, 160, 255),
            width=4
        )

        draw.text((180, 115), "SignAI Zimbabwe", fill="white")
        draw.text((220, 175), title, fill=(100, 200, 255))
        draw.text((130, 230), subtitle, fill="white")
        draw.text((210, 285), "PROTOTYPE TEST VIDEO", fill=(255, 210, 80))

        frames.append(np.array(image))

    path = os.path.join(OUTPUT_DIR, filename)

    writer = imageio.get_writer(
        path,
        fps=15,
        codec="libx264",
        pixelformat="yuv420p"
    )

    for frame in frames:
        writer.append_data(frame)

    writer.close()
    print("Created:", path)

create_video("hello.mp4", "HELLO", "Video player test")
create_video("thank_you.mp4", "THANK YOU", "Video player test")

print("Both test videos are ready!")
