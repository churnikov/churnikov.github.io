# /// script
# requires-python = ">=3.10"
# dependencies = ["pillow>=10", "pillow-heif", "boto3", "python-dotenv"]
# ///
"""Resize an image for a blog post.

Small sizes are written to assets/images/<post>/ in the repo.
Large sizes are uploaded (public-read) to the DigitalOcean Space `blog-image`
under <year>/<post>/.

Usage:
  uv run .claude/skills/post-image/scripts/prepare_image.py IMAGE --post SLUG [--name NAME]
      [--year YYYY] [--alt TEXT] [--dry-run] [--force]
"""
from __future__ import annotations

import argparse
import datetime as dt
import io
import json
import os
import re
import sys
import unicodedata
from pathlib import Path

from PIL import Image, ImageOps

try:
    import pillow_heif

    pillow_heif.register_heif_opener()
except ImportError:  # HEIC support is optional
    pass

REPO = Path(__file__).resolve().parents[4]
LOCAL_SIZES = [400, 800]  # teaser/thumbnail, in-post image
REMOTE_SIZES = [1280, 2560]  # header image, full-size / lightbox

ENDPOINT = os.environ.get("S3_ENDPOINT_URL", "https://fra1.digitaloceanspaces.com")
REGION = os.environ.get("S3_REGION", "fra1")
BUCKET = os.environ.get("S3_BUCKET", "blog-image")
PUBLIC_BASE = os.environ.get(
    "S3_PUBLIC_BASE", "https://blog-image.fra1.cdn.digitaloceanspaces.com"
)


def slugify(text: str) -> str:
    text = unicodedata.normalize("NFKD", text).encode("ascii", "ignore").decode()
    text = re.sub(r"[^a-zA-Z0-9]+", "-", text).strip("-").lower()
    return text or "image"


def load(path: Path) -> Image.Image:
    img = Image.open(path)
    img = ImageOps.exif_transpose(img)  # bake in rotation, EXIF is dropped on save
    return img


def choose_format(src: Path, img: Image.Image) -> str:
    has_alpha = img.mode in ("RGBA", "LA") or (
        img.mode == "P" and "transparency" in img.info
    )
    # Screenshots / graphics usually come as PNG; keep them lossless.
    if has_alpha or src.suffix.lower() in (".png", ".gif"):
        return "png"
    return "jpg"


def encode(img: Image.Image, width: int, fmt: str) -> tuple[bytes, tuple[int, int]]:
    if img.width > width:
        h = round(img.height * width / img.width)
        out = img.resize((width, h), Image.LANCZOS)
    else:
        out = img.copy()
    buf = io.BytesIO()
    if fmt == "jpg":
        out.convert("RGB").save(
            buf, "JPEG", quality=82, optimize=True, progressive=True
        )
    else:
        if out.mode not in ("RGB", "RGBA", "L", "LA", "P"):
            out = out.convert("RGBA")
        out.save(buf, "PNG", optimize=True)
    return buf.getvalue(), out.size


def plan_sizes(orig_width: int, sizes: list[int]) -> list[int]:
    """Never upscale. Sizes wider than the source collapse to the source width."""
    result = []
    for s in sizes:
        w = min(s, orig_width)
        if w not in result:
            result.append(w)
    return result


def s3_client():
    import boto3
    from dotenv import dotenv_values

    env = {**dotenv_values(REPO / ".env"), **os.environ}
    missing = [k for k in ("AWS_ACCESS_KEY_ID", "AWS_SECRET_ACCESS_KEY") if not env.get(k)]
    if missing:
        sys.exit(f"Missing in .env: {', '.join(missing)}")
    return boto3.client(
        "s3",
        region_name=REGION,
        endpoint_url=ENDPOINT,
        aws_access_key_id=env["AWS_ACCESS_KEY_ID"],
        aws_secret_access_key=env["AWS_SECRET_ACCESS_KEY"],
    )


def key_exists(s3, key: str) -> bool:
    from botocore.exceptions import ClientError

    try:
        s3.head_object(Bucket=BUCKET, Key=key)
        return True
    except ClientError as e:
        if e.response["Error"]["Code"] in ("404", "NoSuchKey", "NotFound"):
            return False
        raise


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("image", type=Path)
    ap.add_argument("--post", required=True, help="post slug, used as the folder name")
    ap.add_argument("--name", help="base file name (default: slugified source name)")
    ap.add_argument("--year", default=str(dt.date.today().year))
    ap.add_argument("--alt", default="", help="alt text for the snippets")
    ap.add_argument("--dry-run", action="store_true", help="resize locally, don't upload")
    ap.add_argument("--force", action="store_true", help="overwrite existing files/objects")
    a = ap.parse_args()

    src = a.image.expanduser().resolve()
    if not src.is_file():
        sys.exit(f"Not a file: {src}")

    post = slugify(a.post)
    name = slugify(a.name or src.stem)
    img = load(src)
    fmt = choose_format(src, img)

    local_dir = REPO / "assets" / "images" / post
    local_dir.mkdir(parents=True, exist_ok=True)
    s3 = None if a.dry_run else s3_client()

    result = {"source": str(src), "original_size": list(img.size), "format": fmt,
              "local": {}, "remote": {}}

    for w in plan_sizes(img.width, LOCAL_SIZES):
        data, size = encode(img, w, fmt)
        path = local_dir / f"{name}-{size[0]}.{fmt}"
        if path.exists() and not a.force:
            sys.exit(f"Exists (use --force): {path.relative_to(REPO)}")
        path.write_bytes(data)
        result["local"][w] = {"path": "/" + str(path.relative_to(REPO)), "size": list(size),
                              "bytes": len(data)}

    content_type = "image/jpeg" if fmt == "jpg" else "image/png"
    for w in plan_sizes(img.width, REMOTE_SIZES):
        data, size = encode(img, w, fmt)
        key = f"{a.year}/{post}/{name}-{size[0]}.{fmt}"
        if s3 is not None:
            if not a.force and key_exists(s3, key):
                sys.exit(f"Object exists (use --force): {key}")
            s3.put_object(Bucket=BUCKET, Key=key, Body=data, ACL="public-read",
                          ContentType=content_type,
                          CacheControl="public, max-age=31536000, immutable")
        result["remote"][w] = {"key": key, "url": f"{PUBLIC_BASE}/{key}", "size": list(size),
                               "bytes": len(data), "uploaded": s3 is not None}

    small = next(iter(result["local"].values()))["path"]
    medium = list(result["local"].values())[-1]["path"]
    header = next(iter(result["remote"].values()))["url"]
    full = list(result["remote"].values())[-1]["url"]
    alt = a.alt.replace('"', "'")

    result["snippets"] = {
        "inline": f"[![{alt}]({medium})]({full})",
        "gallery_item": f'  - url: {full}\n    image_path: {medium}\n    alt: "{alt}"',
        "header": f"header:\n  overlay_image: {header}\n  teaser: {small}",
    }
    print(json.dumps(result, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
