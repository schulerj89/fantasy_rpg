from __future__ import annotations

import argparse
import base64
import json
import os
from pathlib import Path
from textwrap import dedent

from openai import BadRequestError, OpenAI


REPO_ROOT = Path(__file__).resolve().parents[1]
LOCAL_ROOT = REPO_ROOT / "local"
PROMPT_ROOT = LOCAL_ROOT / "prompts"
NOTES_ROOT = LOCAL_ROOT / "notes"
GENERATED_ROOT = REPO_ROOT / "public" / "generated"
MANIFEST_PATH = GENERATED_ROOT / "manifest.json"

ASSETS = [
    {
        "id": "titleBackdrop",
        "filename": "title-backdrop.png",
        "size": "1536x1024",
        "quality": "low",
        "background": "opaque",
        "prompt": dedent(
            """
            Fantasy RPG title screen backdrop, hand-painted pixel art style, moonlit valley path leading to ruined
            stone arches, warm inn lights in the distance, readable negative space in the center for menu UI,
            dramatic but not cluttered, high contrast silhouettes, rich teal and amber palette, 16-bit inspired,
            no text, no watermark.
            """
        ).strip(),
    },
    {
        "id": "titleLogo",
        "filename": "title-logo.png",
        "size": "1024x1024",
        "quality": "low",
        "background": "transparent",
        "prompt": dedent(
            """
            Fantasy RPG logo emblem with no words, ornate crest, crossed sword and branch motif, polished gold and
            aged copper materials, transparent background, centered composition, pixel-art friendly silhouette,
            crisp edges, no watermark.
            """
        ).strip(),
    },
    {
        "id": "heroIdle1",
        "filename": "hero-idle-1.png",
        "size": "1024x1024",
        "quality": "low",
        "background": "transparent",
        "prompt": dedent(
            """
            Front-facing fantasy ranger hero sprite, idle frame 1, leather coat, teal cloak lining, practical sword,
            pixel-art inspired proportions, full body, transparent background, centered, clean silhouette for RPG
            battle scene, no text, no watermark.
            """
        ).strip(),
    },
    {
        "id": "heroIdle2",
        "filename": "hero-idle-2.png",
        "size": "1024x1024",
        "quality": "low",
        "background": "transparent",
        "prompt": dedent(
            """
            Front-facing fantasy ranger hero sprite, idle frame 2, same character and outfit as frame 1, subtle
            breathing motion and stance shift, pixel-art inspired proportions, full body, transparent background,
            centered, clean silhouette for RPG battle scene, no text, no watermark.
            """
        ).strip(),
    },
    {
        "id": "heroAttack",
        "filename": "hero-attack.png",
        "size": "1024x1024",
        "quality": "low",
        "background": "transparent",
        "prompt": dedent(
            """
            Front-facing fantasy ranger hero sprite attack frame, same character as idle sprite, lunging sword slash,
            dynamic but readable pose, pixel-art inspired proportions, full body, transparent background, centered,
            clean silhouette for RPG battle scene, no text, no watermark.
            """
        ).strip(),
    },
    {
        "id": "slimeIdle1",
        "filename": "slime-idle-1.png",
        "size": "1024x1024",
        "quality": "low",
        "background": "transparent",
        "prompt": dedent(
            """
            Cute but slightly dangerous green swamp slime monster sprite, idle frame 1, glossy gelatin texture,
            centered full body, transparent background, pixel-art inspired silhouette, readable eyes, for fantasy RPG
            battle scene, no text, no watermark.
            """
        ).strip(),
    },
    {
        "id": "slimeIdle2",
        "filename": "slime-idle-2.png",
        "size": "1024x1024",
        "quality": "low",
        "background": "transparent",
        "prompt": dedent(
            """
            Cute but slightly dangerous green swamp slime monster sprite, idle frame 2, same creature as frame 1 with
            a wobble and bounce variation, centered full body, transparent background, pixel-art inspired silhouette,
            readable eyes, for fantasy RPG battle scene, no text, no watermark.
            """
        ).strip(),
    },
    {
        "id": "slash",
        "filename": "slash.png",
        "size": "1024x1024",
        "quality": "low",
        "background": "transparent",
        "prompt": dedent(
            """
            Curved sword slash effect sprite, bright gold and white arc with a few ember particles, transparent
            background, centered, fantasy RPG combat VFX, crisp readable shape, no text, no watermark.
            """
        ).strip(),
    },
]


def write_prompt_files() -> None:
    PROMPT_ROOT.mkdir(parents=True, exist_ok=True)

    for asset in ASSETS:
        prompt_path = PROMPT_ROOT / f"{asset['id']}.md"
        prompt_path.write_text(
            dedent(
                f"""
                # {asset['id']}

                - model: gpt-image-1.5
                - size: {asset['size']}
                - quality: {asset['quality']}
                - background: {asset['background']}

                ## Prompt

                {asset['prompt']}
                """
            ).strip()
            + "\n",
            encoding="utf-8",
        )


def write_route_note() -> None:
    NOTES_ROOT.mkdir(parents=True, exist_ok=True)
    decision_path = NOTES_ROOT / "web-route-decision.md"
    decision_path.write_text(
        dedent(
            """
            # Web Route Decision

            Chosen route: Vite + TypeScript SPA with a local Python asset pipeline.

            Why this route:

            - The repository started empty, so a lightweight SPA gets to a visible MVP faster than introducing a full
              server framework.
            - The requested image workflow is local-first and artifact-heavy, which fits a Python script that writes
              prompt docs, generated PNGs, and a manifest into gitignored folders.
            - The frontend only needs to read a static manifest from `public/generated/manifest.json`, so it stays
              easy to host while preserving a clean fallback path when art has not been generated yet.

            Rejected for MVP:

            - Phaser or Pixi: stronger long-term for gameplay, but more setup than needed for a title screen and debug
              fight scene.
            - Full-stack React framework: unnecessary until the project needs persistence, auth, or server rendering.
            """
        ).strip()
        + "\n",
        encoding="utf-8",
    )


def generate_assets(force: bool, asset_ids: set[str] | None, model: str) -> None:
    GENERATED_ROOT.mkdir(parents=True, exist_ok=True)
    client = OpenAI()
    manifest: dict[str, str] = {}

    for asset in ASSETS:
        if asset_ids and asset["id"] not in asset_ids:
            continue

        output_path = GENERATED_ROOT / asset["filename"]

        if output_path.exists() and not force:
            manifest[asset["id"]] = f"/generated/{asset['filename']}"
            print(f"Skipping existing asset: {asset['id']}")
            continue

        print(f"Generating {asset['id']} with {model}...")

        try:
            response = client.images.generate(
                model=model,
                prompt=asset["prompt"],
                size=asset["size"],
                quality=asset["quality"],
                background=asset["background"],
                output_format="png",
            )
        except BadRequestError:
            if model != "gpt-image-1":
                print(f"Falling back to gpt-image-1 for {asset['id']}...")
                response = client.images.generate(
                    model="gpt-image-1",
                    prompt=asset["prompt"],
                    size=asset["size"],
                    quality=asset["quality"],
                    background=asset["background"],
                    output_format="png",
                )
            else:
                raise

        image_base64 = response.data[0].b64_json
        output_path.write_bytes(base64.b64decode(image_base64))
        manifest[asset["id"]] = f"/generated/{asset['filename']}"

    MANIFEST_PATH.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    print(f"Wrote manifest: {MANIFEST_PATH}")


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate local fantasy RPG prototype assets with GPT Image.")
    parser.add_argument("--force", action="store_true", help="Regenerate assets even if they already exist.")
    parser.add_argument(
        "--prompts-only",
        action="store_true",
        help="Write prompt docs and route notes without calling the API.",
    )
    parser.add_argument(
        "--asset",
        action="append",
        dest="assets",
        help="Generate only the named asset id. Repeat the flag to include more than one asset.",
    )
    parser.add_argument(
        "--model",
        default=os.environ.get("OPENAI_IMAGE_MODEL", "gpt-image-1.5"),
        help="Preferred image model. Falls back to gpt-image-1 if the request is rejected.",
    )
    args = parser.parse_args()

    if not os.environ.get("OPENAI_API_KEY") and not args.prompts_only:
        raise RuntimeError("OPENAI_API_KEY must be set to generate images.")

    write_prompt_files()
    write_route_note()

    if not args.prompts_only:
        generate_assets(force=args.force, asset_ids=set(args.assets or []), model=args.model)


if __name__ == "__main__":
    main()
