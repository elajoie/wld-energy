# wld-energy.de

Static website for WLD GmbH, Kempten. Plain HTML, CSS and a small script: no CMS, no cookies, no tracking, no third-party requests.

## Edit and build

| What | Where |
|---|---|
| Page text | `content/<path>.html` |
| Title, description, header image | `pages.json` |
| Phone, opening hours, menu, holiday notice, redirects | `site.json` |
| Layout, forms | `build.py` |
| Styles, script, images | `docs/assets/` |

```sh
python3 build.py    # writes the finished site to docs/ (Python 3.8+, no packages)
python3 check.py    # checks links, titles, headings, alt texts
python3 -m http.server -d docs 8000   # preview at http://localhost:8000
```

Preview at lajoie.de/wld: `./deploy-preview.sh` builds a marked, noindex draft and uploads it with `lftp` (it asks for the password).
The normal lajoie.de upload uses `mirror --delete`, which would remove `/wld`. Add `--exclude ^wld/` to it:

```sh
lftp -p 22 -u lajoie sftp://www304.your-server.de -e "mirror -R --delete --exclude ^wld/ --verbose _site/ public_html/; bye"
```

Never edit HTML in `docs/` directly, the next build overwrites it. Upload the contents of `docs/` to any web server.
Set the server's 404 page to `/404.html`.

## Before going live

- [ ] **Emergency number:** the holiday notice says WLD can be reached in urgent cases. Enter the number as `emergency_phone` in `site.json`.
- [ ] **Forms:** they prepare an e-mail in the visitor's mail program. To send directly, enter a form service or own script as `form_endpoint` in `site.json` and update sections 5 and 14 of the privacy policy.
- [ ] **Privacy policy:** sections on cookies, Adobe Analytics, PostHog and the configurators were removed or shortened because this version doesn't use them. Have it checked legally. Same for the imprint.
- [ ] **Subsidy page:** figures as of December 2026. Check them against kfw.de/458, especially from 1 February 2027.
- [ ] **Jobs:** both postings expire on 31 December 2026 (`validThrough` in `pages.json`). The fitter's posting said "Berlin und Umgebung"; it now says "Kempten und im Allgäu". Please confirm.
- [ ] **Image rights:** check that stock and manufacturer images may be used outside the previous agency platform and be stored in this repository.
- [ ] **References:** the two reference pages were empty and now redirect. Add real projects with photos, then remove the redirects from `site.json`.

## Changed compared with the previous site

- Tracking, cookie banner and pop-up removed. The holiday notice is now a bar that shows and hides itself by date.
- Homepage with a fixed header, enquiry and phone buttons; call/enquire bar on phones.
- Subsidy page: 70 % / 80 % limits explained, KfW as the responsible body, contract with funding condition before applying, reductions from February 2027. The statement on 50 % funding for energy consultants was removed because it was unverified.
- Job pages: link to another company's application form removed, wrong heading and wrong job title in the structured data corrected.
- Repair form works again; order form, 3D planner page and duplicate pages redirect. The 3D planner card on the homepage opens Geberit's planner.
- Unique titles and descriptions, `HVACBusiness` data with opening hours and service area, simple `robots.txt`, new sitemap.
- Commercial pages are linked in the menu; the two photovoltaic pages are merged.
- Image descriptions corrected, broken manufacturer links repaired, consent-gated manufacturer videos removed.

## Licences

Open Sans (OFL) and Font Awesome Free icons (CC BY 4.0), see `licenses/`. Texts, logos and photos belong to WLD GmbH or their respective owners.
