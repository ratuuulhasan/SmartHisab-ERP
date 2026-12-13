# Public website editing · Phase 14.2

P14-10 · SEO title and description feed HTML and Open Graph. Check /sitemap.xml after publishing and withdrawing blog posts and reviewed policies. Test ?lang=bn for Bangla. The homepage uses WebSite microdata and a published hero image or logo when available. Preview, form and search-result pages stay outside the sitemap.

P14-09 · Create a guide in each supported language to populate /help/. Supply title, plain body and position. Only published guides enter help search. Existing FAQ visibility and announcement and maintenance slots continue to apply.

## Operator workflow

1. Sign in with an active platform superuser and choose **Platform administration → Website content** at /platform/website/. A staff flag or tenant owner role alone grants no access.
2. Choose English or বাংলা. The language controls content only. Both libraries are independent. Existing routes have editable starter copy. A saved revision replaces that slot only in its own language.
3. Open a library item or choose an item type and a short unique slug such as winter-hours. Reusing a slug within the same language and type opens the existing item. Keep identifiers stable once shared.
4. Edit the fields, save a draft, then inspect its plain text, metadata and any normalized image. The preview shows the saved fields. Unsaved edits are excluded from publication. Use a private browser window to confirm the live site is unchanged.
5. Publish the saved draft. Legal pages and testimonials require explicit attestation. Obtain actual approval outside the tool first. Do not publish invented reviews, internal prices, customer details or unreviewed policies.
6. Check the anonymous page in the chosen language on desktop and mobile. Confirm navigation, image appearance, contact links and actual package terms. If another operator changed the slot, reload and reconcile edits before retrying.
7. Discard removes a pending draft from the editing view. Withdraw archives the live version, restoring built-in defaults or removing custom items. A separate draft remains private. To correct an earlier publication, save and publish corrected copy. The editor lists the most recent ten revisions. Publication events are recorded separately.

## What goes where

|Type|Use|
|---|---|
|Brand, logo, favicon|Public site name and dark accent, logo and icon. Without overrides the existing platform name and colour apply. Public overrides never configure the business app.|
|Hero, section, heading, label|Homepage banner with optional artwork, additional ordered sections, heading visibility and interface wording. System notices about illustrative data stay fixed.|
|Page, feature, industry|Edit the existing public routes, including contact details, pricing descriptions, steps, page title and meta description. These fields cannot change billing amounts, grants or trial duration.|
|Navigation, footer|Select an existing public page, link text and position. Lower positions sort first with slug as tie breaker. Hide built-in links by publishing their hidden option. Login and language controls stay available.|
|FAQ, testimonial|Question and answer pairs or attributed quotations with permission. Hide a built-in FAQ by publishing its hidden option.|
|Notice|Announcement appears globally. Maintenance text only appears while maintenance is enabled in the existing platform settings.|
|Social|HTTPS social or WhatsApp support links in the footer and contact page. Verify the final destination independently.|
|Category, post|Publish a category first. Use its exact slug on the post. Articles appear at /blog/{slug}/. Filter the ten-per-page index by category. Move or withdraw associated posts before withdrawing a category. Switching languages from an article returns to the target language index.|

## Data handling

Only plain text is accepted. Use line breaks for paragraphs. Use a still PNG or JPEG up to 1 MiB, two megapixels and 2048 pixels per side. The server creates a metadata-free PNG with longest edge up to 64 pixels for favicons, 320 for logos and 1200 for hero art. Encoded output is limited to 2 MiB. Blank upload keeps the current image. Use the hero removal checkbox or withdraw the logo or icon to revert.

Content, including archived images, resides in PostgreSQL. Follow RECOVERY.md. Archive growth and retention require operator review. Withdrawal closes the application URL but cannot recall downstream copies. Do not cache the editor, image responses or personalized pages at a proxy. Never expose the database or the application directory as public media.
