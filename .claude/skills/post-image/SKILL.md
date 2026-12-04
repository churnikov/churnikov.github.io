---
name: post-image
description: Prepare an image for a blog post. Resizes it into several sizes, stores the small ones in assets/images/<post>/ and uploads the large ones to the DigitalOcean Space (S3) `blog-image`, then returns ready-to-paste Markdown/front matter. Use when the user sends or points to an image (photo, screenshot, HEIC) to add to a post, or asks to prepare, resize, optimise or upload images for the blog.
---

# Preparing images for a post

One command does the work:

```bash
uv run .claude/skills/post-image/scripts/prepare_image.py <IMAGE_PATH> --post <post-slug> [--name <base-name>] [--alt "<alt text>"]
```

Run it from the repo root. `uv` installs Pillow, pillow-heif and boto3 on the fly.

## What it produces

| Size (px wide) | Where | Used for |
|---|---|---|
| 400 | `assets/images/<post>/<name>-400.<ext>` (committed with the repo) | `header.teaser`, thumbnails |
| 800 | `assets/images/<post>/<name>-800.<ext>` | the image shown inside the post |
| 1280 | `https://blog-image.fra1.cdn.digitaloceanspaces.com/<year>/<post>/<name>-1280.<ext>` | `header.overlay_image` / `header.image` |
| 2560 | same place, `-2560` | full size, opened when the reader clicks the image |

- It never upscales. If the source is smaller than a size, that size becomes the
  source width, and duplicate widths are skipped. The output filenames carry the
  **actual** width, so always use the paths from the script's JSON output and don't guess.
- EXIF orientation is applied and **all metadata is stripped**, including GPS location.
- Photos (JPEG, HEIC…) become JPEG at quality 82. PNG/GIF sources or images with
  transparency stay PNG, which suits screenshots.
- Uploads are `public-read`, with long cache headers. Links use the **CDN** host,
  matching existing posts.
- It refuses to overwrite an existing local file or S3 object unless you pass `--force`.
  `--dry-run` resizes locally and skips the upload.

Config: the credentials come from `.env` (`AWS_ACCESS_KEY_ID`, `AWS_SECRET_ACCESS_KEY`,
which are DigitalOcean Spaces keys). Endpoint, bucket and public URL default to
`fra1.digitaloceanspaces.com`, `blog-image` and the CDN URL. Override them with
the env vars `S3_ENDPOINT_URL`, `S3_REGION`, `S3_BUCKET` or `S3_PUBLIC_BASE`. Never
print or echo the credential values.

## Workflow

1. **Get a file path.** A pasted image in chat has no file you can resize. If the
   user didn't give a path, ask them to drop the file into the terminal, or for its
   path (for example `~/Downloads/IMG_1234.HEIC`).
2. **Choose `--post`.** Use the slug of the post being worked on: the part after the
   date in the `_posts/` filename. If the slug is non-ASCII, use a short ASCII
   version, since the script slugifies anyway. If it's unclear which post, ask.
3. **Choose `--name`.** Use a short, descriptive kebab-case name (`stockholm-venue`
   rather than `IMG_1234`). Write `--alt` text that describes the image.
4. Run the script. Several images can be processed in one loop.
5. **Insert the image into the post**, following the `minimal-mistakes-formatting`
   skill: use theme features, not raw HTML. Pick the snippet that fits:
   - Single image in the text: the `inline` snippet. It shows the 800px version
     and links to the 2560px one.
     `[![alt](/assets/images/post/name-800.jpg)](https://…cdn…/name-2560.jpg)`.
     Add `{: .align-center}` after the image, inside the link, if wanted.
   - Image with a caption: `{% include figure image_path="<800 path>" alt="…" caption="…" %}`.
   - Several images: put `gallery_item` entries in the front matter `gallery:` list and add
     `{% include gallery caption="…" %}`. This is the pattern existing posts use,
     for example `_posts/2025-02-24-three-years.md`.
   - Banner or archive thumbnail: the `header` snippet (`overlay_image` = 1280,
     `teaser` = 400).
6. Tell the user what was uploaded (the URLs) and which local files were added. Don't
   commit unless asked.
