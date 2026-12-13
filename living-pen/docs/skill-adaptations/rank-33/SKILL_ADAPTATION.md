# Skill Adaptation — rank 33: ecommerce-store-listings

- **Source skill:** `ecommerce-store-listings` (100 Super Skills #90, v1.2.0) — المتجر الإلكتروني وأوصاف المنتجات
- **Source file:** `SOURCE_SKILL.md` (verbatim fetch from `kosif199022-jpg/100-superskills`, `skills/ecommerce-store-listings/SKILL.md`, branch `main`, SHA `5a1fea5fa3d358b8ae86bdbf91896cb204d52779`)
- **Verdict:** Peripheral / indirect contribution — not a drawing or animation skill, but useful at the point where Living Pen output becomes something to sell or present.

## What the skill does

A production line for selling a product online: identify the product, buyer, and the question the buyer asks before buying; write a platform-optimised title (category + main benefit + specification + use, within the platform's character limit); write a description as 3 benefits, then specifications, then 5 FAQs, in clear Arabic; produce platform-compliant product photos (via `product-photo-mockups`) and comparison-based pricing; add shipping / returns / privacy policies and a post-purchase email sequence. Outputs: `listings.md`, `policies.md`, `post-purchase-emails.md`. Quality gates: no unproven health or safety claims, title within the character limit, accurate specifications. General rules: think first (frame task, audience, success criterion, untrusted inputs), every number computed by code, every claim evidenced, every "done" has a checkable output, external actions (publish/send/pay/delete) stop at the user, Arabic in means Arabic out unless asked otherwise.

## How it adapts to Living Pen (live Arabic-first drawing/animation engine)

1. **Selling what the Pen makes.** Living Pen produces drawings, animations, calligraphy, and illustrated scenes. This skill supplies the commercial wrapper for those artefacts: a listing for a finished artwork, a print, a commissioned illustration, or an animated greeting — title, benefits (e.g. hand-drawn, Arabic-first, print-ready), exact specifications (dimensions, format, resolution, delivery), and FAQs (delivery time, revisions, commercial use).
2. **Product images from Pen output.** The skill's photo/mockup step maps directly onto Living Pen renders: the engine's finished frames become the listing's hero image, detail shots, and mockups (artwork on a wall, on a book cover, on packaging), cropped and sized to each platform's rules (Amazon, Noon, Salla, Shopify).
3. **Searchable Arabic titles for artworks.** The title formula (category + benefit + specification + use) works for discoverability of Pen work in Arabic marketplaces — e.g. "لوحة خط عربي مرسومة يدوياً — طباعة عالية الدقة — هدية" — instead of a bare file name.
4. **Policies and follow-up for commissions.** The policies + post-purchase email pattern adapts to commissioned drawing work: delivery/return (digital vs. print) terms, revision policy, and a follow-up message after delivery (care instructions, request for a review, offer of a matching piece).
5. **Quality gates worth importing.** The three gates transfer cleanly to Pen deliverables: no unproven claims (don't claim "museum quality" or archival permanence without evidence), respect platform limits, and keep specifications accurate (real dimensions, real file formats, real turnaround). The "think first / every claim evidenced / every done has a checkable output" rules are already Living Pen's discipline and should be kept.

## What it does NOT contribute

- No drawing, stroke, calligraphy, animation, timing, or rendering technique.
- No Shopify/Amazon platform integration for Living Pen itself — only the listing-writing pattern.
- Its Atlas sources (Shopify plugins, SEO dungeon, Amazon location service) are e-commerce tooling, not art tooling; do not import their code into the Pen engine.

## Recommendation

Keep as a **supporting skill, not a core engine skill**: invoke it only when the user wants to sell, list, or present Pen-made work (a store, a product page, a commission offer). The core Pen build needs nothing from it; the commercial layer around the Pen does.
