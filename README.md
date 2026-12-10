# The #SciComm Space — scicomm.space

The website for The #SciComm Space (ENGAGE @SalfordUni), rebuilt from Squarespace as a Jekyll site on GitHub Pages.

- 203 diary posts (2015–2026) in `_posts/`
- 32 "Our Archive" posts in `_archive/`
- 48 project, event and programme pages in `_pages/`
- All images in `assets/img/`, so nothing depends on Squarespace any more

Every post and page keeps its old Squarespace address (for example `/diary/2024/5/21/...` or `/visions`), so existing links keep working once the domain moves.

## Add a diary post

Create a file in `_posts/` named `YYYY-MM-DD-short-title.md`, for example `_posts/2027-01-15-famelab-heats.md`:

```markdown
---
title: "FameLab North West heats"
image: /assets/img/famelab-heats.jpg
excerpt: "One sentence that appears in listings."
categories: ["Public Engagement"]
---
Write the post here in Markdown.

![A speaker on stage]({{ site.baseurl }}/assets/img/famelab-heats.jpg)
```

Upload the image to `assets/img/` first. New posts get addresses like `/diary/2027/01/15/famelab-heats` (set `permalink:` to choose your own).

## Edit pages, menu and homepage

- Page text: the files in `_pages/` (HTML).
- Top menu, the "What we do" rows and the footer lists: `_data/site.yml`.
- Homepage layout: `index.html`. Styles: `assets/css/site.css`.

## Switch scicomm.space over to this site

1. In `_config.yml`, set `url: "https://scicomm.space"` and `baseurl: ""`.
2. Add a file called `CNAME` at the top of the repo containing `scicomm.space`.
3. At your domain registrar, point the domain at GitHub Pages: A records for `@` to 185.199.108.153, 185.199.109.153, 185.199.110.153 and 185.199.111.153, and a CNAME for `www` to `profandymiah.github.io`. Remove the Squarespace records.
4. In the repo's Settings → Pages, enter `scicomm.space` as the custom domain and tick "Enforce HTTPS" once it's offered.

Subdomains such as `famelab.scicomm.space` and `usx.scicomm.space` keep their own DNS records and aren't affected.

## Preview locally

```
bundle install
bundle exec jekyll serve
```

`tools/` holds the scripts used to migrate the content from Squarespace.
