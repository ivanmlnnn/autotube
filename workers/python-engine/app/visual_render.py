from __future__ import annotations

import textwrap
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont


WIDTH = 720
HEIGHT = 1280


def _font(size: int) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    candidates = [
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
        "/usr/share/fonts/truetype/liberation2/LiberationSans-Bold.ttf",
    ]
    for candidate in candidates:
        if Path(candidate).is_file():
            return ImageFont.truetype(candidate, size=size)
    return ImageFont.load_default()


def _wrapped(draw: ImageDraw.ImageDraw, text: str, font, max_width: int) -> list[str]:
    words = text.split()
    lines: list[str] = []
    current = ""
    for word in words:
        candidate = f"{current} {word}".strip()
        if draw.textbbox((0, 0), candidate, font=font)[2] <= max_width:
            current = candidate
        else:
            if current:
                lines.append(current)
            current = word
    if current:
        lines.append(current)
    return lines


def render_scene_card(path: Path, title: str, caption: str, scene_number: int, total_scenes: int) -> None:
    image = Image.new("RGB", (WIDTH, HEIGHT), (9, 25, 34))
    draw = ImageDraw.Draw(image)

    # Original, procedural stickman illustration. This is not AI-generated footage.
    draw.ellipse((48, 235, 672, 860), fill=(14, 48, 58), outline=(34, 110, 116), width=4)
    draw.ellipse((270, 335, 450, 515), fill=(12, 32, 40), outline=(92, 229, 205), width=10)
    draw.line((360, 515, 360, 720), fill=(92, 229, 205), width=16)
    draw.line((360, 565, 245, 665), fill=(92, 229, 205), width=14)
    draw.line((360, 565, 475, 665), fill=(92, 229, 205), width=14)
    draw.line((360, 720, 275, 835), fill=(92, 229, 205), width=14)
    draw.line((360, 720, 445, 835), fill=(92, 229, 205), width=14)
    draw.ellipse((326, 388, 345, 407), fill=(235, 255, 250))
    draw.ellipse((375, 388, 394, 407), fill=(235, 255, 250))

    eyebrow = _font(24)
    heading = _font(42)
    body = _font(36)
    draw.text((54, 70), "IVTECH  /  STICKMAN STORIES", font=eyebrow, fill=(92, 229, 205))
    draw.text((54, 125), f"SCENE {scene_number:02d}  /  {total_scenes:02d}", font=eyebrow, fill=(164, 190, 198))

    title_lines = _wrapped(draw, title, heading, 610)[:3]
    y = 900
    for line in title_lines:
        draw.text((54, y), line, font=heading, fill=(245, 250, 250))
        y += 56

    caption_lines = _wrapped(draw, caption, body, 610)[:4]
    y = max(y + 26, 1080)
    for line in caption_lines:
        if y > 1220:
            break
        draw.text((54, y), line, font=body, fill=(180, 211, 214))
        y += 44

    draw.rounded_rectangle((54, 1230, 666, 1242), radius=6, fill=(34, 74, 82))
    draw.rounded_rectangle((54, 1230, 54 + int(612 * scene_number / max(total_scenes, 1)), 1242), radius=6, fill=(92, 229, 205))
    image.save(path, format="PNG", optimize=True)


def create_storyboard_frames(job_dir: Path, title: str, scenes: list[dict]) -> list[Path]:
    if not 1 <= len(scenes) <= 12:
        raise ValueError("A storyboard must contain between 1 and 12 scenes.")
    paths: list[Path] = []
    for index, scene in enumerate(scenes, start=1):
        caption = str(scene.get("caption") or scene.get("narration") or scene.get("action") or "").strip()
        if not caption:
            caption = "A new chapter begins."
        caption = " ".join(caption.split())[:240]
        path = job_dir / f"scene-{index:02d}.png"
        render_scene_card(path, title[:120], caption, index, len(scenes))
        paths.append(path)
    return paths
