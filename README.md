# Pak Official Panel

Brand-owned information and original educational articles on SMM, digital marketing and campaign analytics. Paid services, orders and customer support are available through the official website, https://pakofficialpanel.com/. This GitHub Pages site is informational only and does not process payments or offer services.

Official terms: https://pakofficialpanel.com/privacy-policy

Maintain canonical URLs, metadata and the sitemap when publishing original articles. Do not publish credentials or private customer data.

## Publishing checklist (2027 editorial plan)

- Keep the homepage as the Pakistan SMM panel and social media marketing hub. Each guide answers one distinct, useful question; no duplicate year/country variants or unsupported ranking or service promises.
- New guide: `guides/<unique-slug>/index.html`, exactly one H1, unique natural title and description, self-canonical, matching OG/Twitter metadata, responsive shared stylesheet, actual publication date, and accurate BlogPosting/BreadcrumbList if used.
- Use the shared local brand logo, favicon and header/footer from an existing article. Update the card listing at the `GUIDE_CARD_APPEND` marker in `guides/index.html` and add exactly one sitemap URL. Keep the search filter working; card tags identify the topic.
- Preserve original URLs and genuine article publication dates. Link only when useful to the reader. Do not publish fake engagement claims, credential requests or confidential customer data.
- Before committing, run `python3 scripts/validate_site.py` and `node --check assets/guides.js`; publish code, guide card and sitemap atomically. Verify the public article URL after GitHub Pages deploys. Indexing is a separate result.
