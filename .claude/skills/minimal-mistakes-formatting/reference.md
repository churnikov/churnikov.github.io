# Minimal Mistakes formatting reference

This is condensed from the theme docs:
- https://mmistakes.github.io/minimal-mistakes/docs/utility-classes/
- https://mmistakes.github.io/minimal-mistakes/docs/helpers/
- https://mmistakes.github.io/minimal-mistakes/docs/layouts/
- https://mmistakes.github.io/minimal-mistakes/docs/posts/

## Contents
1. Utility classes (text, images, buttons, notices)
2. Helpers (figure, gallery, video, feature_row, toc, nav_list)
3. Front matter (layouts, header/overlay, teaser, sidebar, misc)

---

## 1. Utility classes

Kramdown attribute syntax:
- **Block**: put `{: .class}` on the line right after the paragraph, image or list.
- **Inline**: put `{: .class}` right after a span such as a link or image.
- Use multiple classes together: `{: .btn .btn--primary .btn--large}`.

### Text alignment
```markdown
Centered text
{: .text-center}
```
Classes: `.text-left`, `.text-center`, `.text-right`, `.text-justify`, `.text-nowrap`.

### Image alignment
```markdown
![image-center](/assets/images/filename.jpg){: .align-center}
![image-left](/assets/images/filename.jpg){: .align-left}
![image-right](/assets/images/filename.jpg){: .align-right}

![full](/assets/images/filename.jpg)
{: .full}
```
- `.align-left` and `.align-right` float the image so text wraps around it.
- `.full` lets the image extend past the content column on the right. Its attribute
  goes on its own line.

### Buttons
```markdown
[Link Text](#link){: .btn .btn--primary}
```
Type classes, always used with `.btn`:
`.btn--primary`, `.btn--success`, `.btn--warning`, `.btn--danger`,
`.btn--info`, `.btn--inverse`, `.btn--light-outline`.
`.btn` alone gives the default style.

Size classes, added to a type class: `.btn--x-large`, `.btn--large`, `.btn--small`
(no size class means default size).

### Notices (callouts)
Single paragraph:
```markdown
**Watch out!** This paragraph will be shown as an info notice.
{: .notice--info}
```
Classes: `.notice`, `.notice--primary`, `.notice--info`, `.notice--warning`,
`.notice--success`, `.notice--danger`.

Several paragraphs, or lists and code inside. This is the sanctioned HTML wrapper,
and `markdown="1"` is required:
~~~markdown
<div class="notice--warning" markdown="1">
**Heads up**

- point one
- point two

```bash
some command
```
</div>
~~~
Suggested meanings: `--info` for a tip or aside, `--warning` for a caveat,
`--danger` for "this can break things", `--success` for an outcome, and
`--primary` or `.notice` for a neutral highlight.

---

## 2. Helpers (Liquid includes)

### Figure: image with a caption
```liquid
{% include figure popup=true image_path="/assets/images/unsplash-image-10.jpg" alt="this is a placeholder image" caption="This is a figure caption." %}
```
| Param | Req | Notes |
|---|---|---|
| `image_path` | yes | full path (`/assets/images/...`) or absolute URL |
| `alt` | no | alt text |
| `caption` | no | Markdown allowed |
| `popup` | no | `true` opens the image in a Magnific Popup lightbox |

### Gallery
Front matter:
```yaml
gallery:
  - url: /assets/images/gallery-1.jpg          # optional link target (full size)
    image_path: /assets/images/gallery-1-th.jpg # required (thumbnail)
    alt: "placeholder image 1"
    title: "Image 1 title caption"             # shown in the lightbox when url is set
  - url: /assets/images/gallery-2.jpg
    image_path: /assets/images/gallery-2-th.jpg
    alt: "placeholder image 2"
```
Body:
```liquid
{% include gallery caption="This is a sample gallery with **Markdown support**." %}
```
| Param | Notes |
|---|---|
| `id` | front matter key to read from. Default `gallery`. Use it for several galleries: `{% include gallery id="gallery2" %}` |
| `layout` | `half` (2 columns), `third` (3 columns), `''` (1 column). Default: `half` for 2 items, `third` for 3 or more |
| `class` | extra class on the `<figure>` |
| `caption` | Markdown allowed |

### Responsive video
```liquid
{% include video id="-PVofD2A9t8" provider="youtube" %}
{% include video id="212731897" provider="vimeo" %}
{% include video id="1u41lIbMLbV53PvMbyYc9HzvBug5lNWaO" provider="google-drive" %}
{% include video id="BV1E7411e7hC" provider="bilibili" %}
```
- `provider`: `youtube`, `vimeo`, `google-drive` or `bilibili`. YouTube and
  Vimeo use their privacy-enhanced embeds.
- To start YouTube at a timestamp, append it to the id: `id="-PVofD2A9t8?start=110"`.
- Video as the page header, in front matter:
  ```yaml
  header:
    video:
      id: -PVofD2A9t8
      provider: youtube
  ```

### Feature row (mainly for `layout: splash`)
Front matter:
```yaml
feature_row:
  - image_path: /assets/images/feature-1.jpg   # required
    image_caption: "Caption, **Markdown** ok"
    alt: "alt text"
    title: "Placeholder 1"
    excerpt: "Text with **Markdown**."
    url: "#test-link"                          # renders a button
    btn_label: "Read More"
    btn_class: "btn--primary"                  # default: btn
```
Body:
```liquid
{% include feature_row %}
{% include feature_row id="feature_row2" type="left" %}
```
`type`: `left`, `center` or `right` (image beside the text, or centered).

### Table of contents
Prefer the front matter method:
```yaml
toc: true
toc_label: "Contents"
toc_icon: "cog"      # any Font Awesome icon name; default file-alt
toc_sticky: true     # stick the TOC while scrolling
```
- Heading levels must not skip.
- `{% include toc %}` is deprecated. Don't combine it with `toc: true`.
- With `classes: wide`, the TOC moves into the main column under the title.

### Navigation list
Define the list in `_data/navigation.yml` under a key, then:
```yaml
sidebar:
  nav: "foo"
```
or in the body: `{% include nav_list nav="foo" %}`.

---

## 3. Front matter

### Layouts
- `single`: the default for posts on this site. Sidebar, TOC, share, related posts.
- `splash`: full-width landing page, no sidebar. Used with header overlays and `feature_row`.
- `archive`, `posts`, `categories`, `tags`, `category`, `tag`, `collection`, `home`,
  `search`: listing pages, rarely relevant to a single post.

Other page-level keys:
```yaml
classes: wide                # wider content column (or a list of custom body classes)
excerpt: "One-line summary for listings and the meta description."
canonical_url: "https://example.com/original"   # when cross-posting
search: false                # exclude from site search
author_profile: false        # hide the author sidebar on this page
share: false
related: false
read_time: false
```

### Header image
```yaml
header:
  image: /assets/images/header.jpg            # ~1280px wide recommended
  image_description: "Alt text for the header"
  caption: "Photo credit: [**Unsplash**](https://unsplash.com)"
  teaser: /assets/images/header-th.jpg        # thumbnail for archive/related lists
  og_image: /assets/images/social.jpg         # social card override
  og_image_alt: "Description"
```

### Header overlay (text and buttons over the image)
```yaml
excerpt: "Shown over the image, **Markdown** allowed."
header:
  overlay_image: /assets/images/header.jpg
  overlay_filter: 0.5        # black at 50% opacity
  # overlay_filter: rgba(255, 0, 0, 0.5)
  # overlay_filter: linear-gradient(rgba(255, 0, 0, 0.5), rgba(0, 255, 255, 0.5))
  caption: "Photo credit: [**Unsplash**](https://unsplash.com)"
  tagline: "Overrides the excerpt in the overlay only"
  show_overlay_excerpt: true
  actions:
    - label: "More Info"
      url: "https://unsplash.com"
```
For a solid colour instead of an image, use `header: { overlay_color: "#333" }`.

### Custom sidebar blocks
```yaml
sidebar:
  - title: "Title"
    image: /assets/images/side.jpg
    image_alt: "image"
    text: "Some **Markdown** text."
```
