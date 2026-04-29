#!/usr/bin/env python3
"""Generate images using Google's Nano Banana 2 (gemini-3.1-flash-image-preview)."""

import argparse
import os
import sys
from datetime import datetime
from pathlib import Path

try:
    from dotenv import load_dotenv
    load_dotenv()  # loads .env from cwd or any parent directory
except ImportError:
    print("Warning: python-dotenv not installed. Run: pip install python-dotenv")
    print("         Falling back to system environment variables only.")

try:
    from google import genai
    from google.genai import types
except ImportError:
    print("Error: google-genai not installed. Run: pip install google-genai")
    sys.exit(1)

try:
    from PIL import Image  # noqa: F401 — confirms Pillow is available
except ImportError:
    print("Error: Pillow not installed. Run: pip install Pillow")
    sys.exit(1)

ASPECT_RATIOS = [
    "1:1", "1:4", "1:8", "2:3", "3:2", "3:4",
    "4:1", "4:3", "4:5", "5:4", "8:1", "9:16", "16:9", "21:9",
]
RESOLUTIONS = ["512", "1K", "2K", "4K"]
THINKING_LEVELS = ["none", "Low", "High"]
DEFAULT_MODEL = "gemini-3.1-flash-image-preview"


def build_config(aspect_ratio: str, resolution: str, thinking_level: str) -> types.GenerateContentConfig:
    kwargs: dict = {
        "response_modalities": ["TEXT", "IMAGE"],
        "image_config": types.ImageConfig(
            aspect_ratio=aspect_ratio,
            image_size=resolution,
        ),
    }
    if thinking_level.lower() != "none":
        kwargs["thinking_config"] = types.ThinkingConfig(
            thinking_level=thinking_level,
            include_thoughts=False,
        )
    return types.GenerateContentConfig(**kwargs)


def generate_one(client: genai.Client, prompt: str, model: str, config: types.GenerateContentConfig, output_path: Path) -> bool:
    """Generate a single image and save it to output_path. Returns True if an image was saved."""
    response = client.models.generate_content(
        model=model,
        contents=prompt,
        config=config,
    )

    for part in response.parts:
        if getattr(part, "thought", False):
            continue
        if part.text:
            print(f"  Model note: {part.text.strip()}")
        elif image := part.as_image():
            output_path.parent.mkdir(parents=True, exist_ok=True)
            image.save(str(output_path))
            return True

    return False


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Generate images with Google Nano Banana 2",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
examples:
  python generate_images.py "a fox reading a book in an autumn forest"
  python generate_images.py "Tokyo skyline at dusk" --aspect-ratio 16:9 --resolution 2K
  python generate_images.py "abstract watercolor" --count 3 --thinking-level High
        """,
    )
    parser.add_argument("prompt", help="Description of the image to generate")
    parser.add_argument(
        "--model", default=DEFAULT_MODEL,
        help=f"Model ID (default: {DEFAULT_MODEL})",
    )
    parser.add_argument(
        "--aspect-ratio", default="1:1", choices=ASPECT_RATIOS,
        metavar="RATIO", help=f"Aspect ratio. Options: {', '.join(ASPECT_RATIOS)}",
    )
    parser.add_argument(
        "--resolution", default="1K", choices=RESOLUTIONS,
        help=f"Output resolution. Options: {', '.join(RESOLUTIONS)}",
    )
    parser.add_argument(
        "--thinking-level", default="none", choices=THINKING_LEVELS,
        metavar="LEVEL", help="Reasoning depth: none, Low, or High",
    )
    parser.add_argument(
        "--count", type=int, default=1,
        help="Number of images to generate (default: 1)",
    )
    parser.add_argument(
        "--output-dir", default=None,
        help="Save directory (default: 'generated images' in current working directory)",
    )

    args = parser.parse_args()

    api_key = os.environ.get("GEMINI_API_KEY")
    if not api_key:
        print("Error: GEMINI_API_KEY not found.")
        print("Add it to a .env file in your project root:")
        print("  GEMINI_API_KEY=your-key")
        print("Or export it as an environment variable.")
        print("Get a key at https://aistudio.google.com/app/apikey")
        sys.exit(1)

    output_dir = Path(args.output_dir) if args.output_dir else Path.cwd() / "generated images"
    output_dir.mkdir(parents=True, exist_ok=True)

    client = genai.Client(api_key=api_key)
    config = build_config(args.aspect_ratio, args.resolution, args.thinking_level)

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    saved = 0

    for i in range(args.count):
        suffix = f"_{i + 1}" if args.count > 1 else ""
        output_path = output_dir / f"image_{timestamp}{suffix}.png"

        print(f"Generating image {i + 1}/{args.count}...")
        ok = generate_one(client, args.prompt, args.model, config, output_path)
        if ok:
            print(f"  Saved → {output_path}")
            saved += 1
        else:
            print(f"  Warning: no image returned for attempt {i + 1}")

    print(f"\nDone. {saved}/{args.count} image(s) saved to: {output_dir}")


if __name__ == "__main__":
    main()
