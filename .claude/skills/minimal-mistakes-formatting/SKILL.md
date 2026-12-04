---
name: minimal-mistakes-formatting
description: Use when writing, editing or formatting blog posts or pages in this Jekyll site (files in _posts/ or _pages/). It covers front matter, notices/callouts, buttons, image alignment, figures with captions, galleries, video embeds, table of contents, header images and overlays, and mermaid diagrams, all done the Minimal Mistakes theme way. Use it whenever adding visual formatting to a post, before writing any raw HTML.
---

# Formatting posts with the Minimal Mistakes theme

This site is a Jekyll blog built on the **Minimal Mistakes** remote theme
(`remote_theme: mmistakes/minimal-mistakes`, kramdown markdown, GitHub Pages).
Theme docs: https://mmistakes.github.io/minimal-mistakes/docs/quick-start-guide/

## The rule: theme features first, raw HTML last

When a post needs formatting beyond plain Markdown, choose in this order:

1. **Plain Markdown**: headings, lists, emphasis, blockquotes, tables, fenced code.
2. **Theme kramdown classes**: a `{: .class}` attribute line after a block, or
   `{: .class}` right after an inline element such as a link or image.
   Examples: `.notice--info`, `.btn .btn--primary`, `.align-center`, `.text-center`.
3. **Theme Liquid helpers**: `{% include figure %}`, `{% include gallery %}`,
   `{% include video %}`, `{% include feature_row %}`.
4. **Theme front matter options**: `toc`, `header.overlay_image`, `classes: wide`, and so on.
5. **Raw HTML, only when 1–4 can't do it.** Even then, reuse the theme's CSS
   classes (for example `<div class="notice--info" markdown="1">`) rather than inline
   `style=""` attributes or new CSS. Tell the user why the theme had no equivalent.

Never add custom CSS or JS, or override theme files in `_includes/`, `_layouts/` or
`_sass/`, just to format a single post. Ask first.

See [reference.md](reference.md) for the full syntax of every feature below.

## Quick lookup: "I want…" → use this

| Want | Use |
|---|---|
| Callout / tip / warning box | Paragraph followed by `{: .notice--info}` (or `--primary`, `--warning`, `--success`, `--danger`, plain `.notice`) |
| Multi-paragraph callout, or one holding lists/code | `<div class="notice--warning" markdown="1">…</div>` (the one accepted HTML pattern) |
| Button-style link | `[Label](url){: .btn .btn--primary}`, plus a size class `.btn--small`/`--large`/`--x-large` if needed |
| Center, left or right image | `![alt](/assets/images/x.jpg){: .align-center}` / `.align-left` / `.align-right` |
| Image wider than the text column | image line followed by `{: .full}` on its own line |
| Image with a caption | `{% include figure image_path="/assets/images/x.jpg" alt="…" caption="…" %}` |
| Several images in a grid | `gallery:` array in front matter + `{% include gallery caption="…" %}` |
| YouTube/Vimeo embed | `{% include video id="…" provider="youtube" %}` |
| Table of contents | front matter `toc: true` (+ `toc_label`, `toc_icon`, `toc_sticky: true`) |
| Big banner image on top | front matter `header.image` or `header.overlay_image` (+ `overlay_filter`, `caption`, `actions`) |
| Thumbnail in archive/related lists | front matter `header.teaser` |
| Wider page without the sidebar | front matter `classes: wide` |
| Centered or justified text | paragraph followed by `{: .text-center}` / `.text-justify` / `.text-right` |
| Diagram | fenced ` ```mermaid ` block (site-specific, see below) |
| Emoji | `:shortcode:` (jemoji plugin is enabled) |
| GitHub gist | `{% gist user/id %}` (jekyll-gist plugin is enabled) |

## Site-specific conventions

- **Post files**: `_posts/YYYY-MM-DD-slug.md`. The slug may be non-ASCII; existing
  posts use Russian slugs.
- **Defaults already set in `_config.yml` for posts**: `layout: single`,
  `author_profile: true`, `read_time: true`, `share: true`, `related: true`,
  `comments: false`. Don't repeat these in front matter unless overriding them.
- **Typical front matter**:
  ```yaml
  ---
  title: "Post title"
  excerpt_separator: "<!--more-->"
  categories:
    - Blog
  tags:
    - Python
  ---
  ```
  Put `<!--more-->` after the intro to control the excerpt on the home page, or set
  `excerpt: "…"` explicitly (better for SEO and listings).
- **Images** live in `/assets/images/`. Always use full paths starting with
  `/assets/images/...`, never bare filenames (Minimal Mistakes v4 requires this).
  Header images should be about 1280px wide.
- **Mermaid diagrams**: the site loads Mermaid 11 and `assets/js/mermaid-init.js`,
  which turns fenced ` ```mermaid ` code blocks into diagrams and follows the light or
  dark skin. Use a fenced block. Don't write `<div class="mermaid">` by hand.
- **Liquid in code samples**: if a code block has to show literal `{% … %}` or
  `{{ … }}`, wrap it in `{% raw %}…{% endraw %}` so Jekyll doesn't run it.

## Gotchas

- A kramdown block attribute (`{: .notice--info}`) must be on the line **directly
  after** the block, with no blank line in between, or it won't attach.
- A block attribute applies to only one paragraph. For more than one paragraph, use the
  `<div class="…" markdown="1">` wrapper. `markdown="1"` is required, or the
  Markdown inside the div won't render.
- Headings must not skip levels (H2 → H4) or `toc: true` produces a broken TOC.
  Don't combine `toc: true` with the deprecated `{% include toc %}`.
- The `splash` layout has no sidebar, author profile or TOC. It is intended
  for landing pages with `feature_row`. Use the default `single` for normal posts.
- `gallery` and `feature_row` read their items from **front matter**. The include
  only places them. For more than one on a page, give each array its own key and pass
  `id="that_key"`.
