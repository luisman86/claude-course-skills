---
name: google-imagen
description: Generate images using Google's Nano Banana 2 AI model (gemini-3.1-flash-image-preview). Use this skill whenever the user asks to generate, create, or make an image using Google AI, Nano Banana, Nano Banana 2, Gemini image generation, or Google's image model. Also trigger when the user says things like "generate an image with Google", "use Nano Banana to create a picture", "make an image using Gemini", or asks to create images and has a GEMINI_API_KEY available. Don't wait for the user to say the exact model name — if the context clearly points to Google image generation, use this skill.
---

Generate images using **Nano Banana 2** (`gemini-3.1-flash-image-preview`) via the Google GenAI SDK. All images are saved to a `generated images/` folder at the root of the current project.

## Setup

### Install dependencies
```bash
pip install google-genai Pillow python-dotenv
```

### Authentication
API keys and other secrets must never be hardcoded. Store the key in a `.env` file at the project root:

```
GEMINI_API_KEY=your-api-key-here
```

The script loads this file automatically via `python-dotenv`. It also falls back to a system environment variable if `.env` is absent. Never write the key into skill files, scripts, or pass it directly to any cloud service.

API keys can be obtained from [Google AI Studio](https://aistudio.google.com/app/apikey).

## Generating Images

Use the bundled script at `scripts/generate_images.py`:

```bash
python scripts/generate_images.py "your prompt here"
```

The script saves images to `<project-root>/generated images/image_YYYYMMDD_HHMMSS.png` (or `_1.png`, `_2.png` when generating multiple).

### Full options

| Flag | Default | Description |
|------|---------|-------------|
| `--aspect-ratio` | `1:1` | Shape of the output image |
| `--resolution` | `1K` | Output resolution |
| `--thinking-level` | `none` | How much reasoning the model applies |
| `--count` | `1` | How many images to generate |
| `--output-dir` | `./generated images` | Override the save location |

**Aspect ratios:** `1:1` `16:9` `9:16` `4:3` `3:4` `3:2` `2:3` `4:5` `5:4` `4:1` `1:4` `8:1` `1:8` `21:9`

**Resolutions:** `512` `1K` `2K` `4K`

**Thinking levels:** `none` `Low` `High` — higher levels produce more carefully composed images at the cost of speed

### Examples

```bash
# Square portrait
python scripts/generate_images.py "a fox reading a book in autumn forest" --aspect-ratio 1:1

# Widescreen with high thinking
python scripts/generate_images.py "futuristic Tokyo skyline at dusk" --aspect-ratio 16:9 --resolution 2K --thinking-level High

# Generate 3 variations
python scripts/generate_images.py "abstract watercolor landscape" --count 3

# Custom save location
python scripts/generate_images.py "logo concept for a coffee brand" --output-dir ./assets/logos
```

## How to run this skill

1. Check that `GEMINI_API_KEY` is set. If not, ask the user to set it.
2. Confirm the user's prompt and any options they want (aspect ratio, resolution, count). Sensible defaults are fine if they don't specify.
3. Run the script from the project root so that `generated images/` is created in the right place.
4. After the script finishes, tell the user exactly where the file(s) were saved.

## Available models

| Model | ID | Speed | Quality |
|-------|----|-------|---------|
| Nano Banana 2 | `gemini-3.1-flash-image-preview` | Fast | High (default) |
| Nano Banana Pro | `gemini-3-pro-image-preview` | Slower | Highest |
| Nano Banana | `gemini-2.5-flash-image` | Fastest | Good |

To use a different model, pass `--model <model-id>` to the script.

## Troubleshooting

- **`google.api_core.exceptions.PermissionDenied`** — API key is invalid or image generation isn't enabled for the key.
- **`ModuleNotFoundError: google`** — run `pip install google-genai`.
- **No image in response** — the model sometimes returns text only when the prompt is ambiguous. Make it more visual and specific.
- **`GEMINI_API_KEY not found`** — add `GEMINI_API_KEY=your-key` to a `.env` file in the project root.
