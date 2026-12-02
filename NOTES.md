# Configurator notes (updated 25 Nov 2026, V48)

## What it is
New-build configurator. Dealer uploads a builder price list, customer gets a unique link and picks options, saved Build Sheet becomes an EasySign LOI or purchase agreement. Sample boat: Fjord 440 open (from `~/Downloads/440 open offer sheet.xlsx`, public Fjord brochure and maker pages). Views: customer, build sheet, dealer (Customers list, then one dealer view per build). Customer never sees factory codes.

## Status
- Live: Version 48, private artifact https://claude.ai/artifact/LWgT6msn8XiA4ykPEKqASw ("built 5325 KB", "logic ok"), declares `capabilities: {downloads: true}`. Flow diagram artifact (untouched): https://claude.ai/artifact/WiYiqG8G2uXFxuJuSy3d83
- V11 to V35 (12 to 13 Nov): standard equipment, EUR/USD toggle (ECB 1.1081 fixed), Customers list (localStorage `f440s`), dealer offer (`offer()`), payment schedule (`sched()`), Build Sheet PDF (pdfmake, `claude.use('downloads')`), EasySign calendar for due dates and "Final day to change options" (`S.lock`), factory Excel (JSZip), dealer master option list (`#pricelist`, `f440m`, snapshot `S.pl` on send), Send modal (`#sm`, toast only). Side nav added V33, removed V34 (Heigo: confusing).
- V36 (13 Nov): factory Excel never carries a discount. `factoryXml` no longer writes V7 (builder discount), so the sheet keeps the builder's 0; only C3 dealer, C6 customer, C9 date, R selections, O colors/languages are written. Dealer note text updated. Thread 17182b02 resolved. Thread 0f3262f2 ("looks like AI") open, awaiting Heigo's yes on a restyle.
- V37 (13 Nov, "First-time dealer clarity"): stepper uses the nav status names (Not sent yet, Sent, Received, Confirmed, Boat in build; old Link ready / EasySign / Signed steps gone). Configure / Build sheet tabs hidden on dealer pages. Customers list hides the untouched unnamed demo build (`real()`), empty state "No customers yet. Create your first customer above." "Discount on the total" renamed "Discount to the customer" (dealer view). Numbers tiles say "Enter your builder discount to see this". Customers head shows "1. Check the option list. 2. Create a customer. 3. Send the customer the link."
- V38 (13 Nov): all eyebrows (`p.gh`, side nav `.sg`) purple #4b0ea3 text again (Heigo asked; text only, no surfaces). Dealer offer eyebrow now "Options the customer chose, and your offer". Thread 2119e212.
- V39 (13 Nov): "Overall discount to the customer" with sub-line "On the whole build. Each option below can also have its own discount." (also the kv line). Thread 5fa5f78f.
- V40 (13 Nov): dealer-added items edit in place (name `data-xn`, price `data-xp`, totals update). "Item discounts" row opens (`data-lo="ido"`) to list each discounted item with its percent and amount. Threads 920f0b71, 3d6b7c67.
- V41 (13 Nov): eyebrows (`.gh`) have no side padding, so they line up with the card edge below. Thread 418d8d3c.
- V42 (13 Nov): "Copy builder order" renamed "Copy factory codes"; toast says what was copied (codes, names, colors, list prices, one option per line). Thread 83583394.
- V43 (13 Nov): PDF payment schedule rows on one line (note in small grey after the label), so amounts line up with the price summary. PDF header shows the model "Fjord 440 open" at the top right on every page.
- V44 (13 Nov): "See what the customer sees" opens a sticky light-yellow bar, "You are seeing what the customer sees." with "Back to dealer view" (`#pv`, flag `pv` in `route()`). It stays while the dealer switches between Configure and Build sheet, and goes away on any dealer page.
- V45 (13 Nov): dealer view tabs under the stepper (`dtab`, `DT`, `T(k,html)`, `data-dt`): Offer (offer, final day, Numbers, Delivery, Customer link, Create PA / LOI / Download PDF), Payment schedule, Shipping and documents, Customer activity (activity + looked at), Factory order (builder order, Copy factory codes, Download factory Excel). Tab bar scrolls sideways on phones. Threads de6d6352, 8eb1ae54 resolved.
- V46 (13 Nov): PDF option rows never split across pages (`dontBreakRows`); a section heading moves to the next page when it starts below 640 pt, so it never sits alone at the foot. "You save" renamed "Total savings" (sheet and PDF).
- V47 (13 Nov): prices hidden from the customer by default (Heigo: "no"). New customer switch `#np` starts off, `fresh()` sets `prices:false`. Builds already saved keep their own setting.
- V48 (13 Nov): "My plan" page in the dealer left nav (Account group, `#plan`). Shows 1 live model at $39 a month, the rate lines, setup, and examples for 1 to 43 models. `planMo()` has a console.assert self-check. Prototype: no billing is connected.
- NOT signed off: Heigo must review the offer / PDF flow before it is called ready. Download PDF inside claude.ai not tested yet.
- Customer copy in American spelling. Data key `"input": "colour"` and builder names stay as supplied.
- Nothing committed, pushed, sent or deployed. Browser-only prototype; Send / Create agreement buttons create nothing.

## Source
`~/Work/yachtway/configurator/src/` (git since 2 Dec 2026, branch main, remote github.com/heigop87/yw-configurator, private): `configurator.tpl.html` (rules between `//LOGIC` and `//END`), `copy.json` (customer title + detail per code), `build.py`, `fjord_data.json` (12 sections, 100 items), `logic.js`, `fjord_img/`, `dl_broch/im/`, `dl_mk/`, `pdf/`, `fonts/`.
Build + check: `cd src && python3 build.py && node logic.js` (needs PIL). Republish `src/fjord-440-configurator.html` to the same artifact with `url` (read first in a new session), no `icon`. Playwright is in `~/node_modules` (run checks with `NODE_PATH=~/node_modules`); check scripts lived in the session scratchpad and are not kept.

## Decisions (Heigo, 12 Nov)
- Jeff Brown codebase vs clean build: either is fine (13 Nov).
- Dealer upload (v1 need, 13 Nov): dealer uploads the builder Excel price list and enters make, model, model year and price list version. Every line item takes dealer-uploaded images; YachtWay does not fill in option images.
- YachtWay pricing to dealers (13 Nov, agreed by Heigo; not yet on the YachtWay price list): no Free plan. Setup $499 per dealer (first model mapped and checked, link live, walkthrough), $199 per extra model one time, cap on setup to set. Monthly $39 per live model for models 1 to 10, $19 per model from the 11th, $999 a month cap. New model year price list for the same model is included. Setup waived with annual prepay. Build Sheets and links unlimited; signing billed through EasySign. Ceiling on today's 104 YachtWay new-boat dealers (public API, live new listings only): $23,833 MRR. The 261-model dealer likely needs a custom deal.
- Change orders are allowed in v1, but any change after signing means the whole Build Sheet is signed again (13 Nov).
- YachtWay never combines or merges options: shipyard and dealer own the list.
- Configurator lives in the YachtWay BE, in a separate repo. Not created yet, no name yet.
- Dealer sets delivery date or build time; customer always sees it; later it follows inventory.
- EUR to USD at the ECB reference rate (1.1081 on 12 Nov 2026, fixed figure, not live).
- Shipping and documents only in the dealer view. Builder order stays builder list items only.
- Lower deck renders trimmed to the drawn cabin part (his request, an exception to never crop).

## Open
- "Roof opening" photo sits on XB3101, may belong on XB9010. Hero and cabin stage pictures still `object-fit: cover`.
- Unverified: no real Fjord Miami logo, address or color card (swatches are samples); D6-340 standard engine inferred from the brochure; deck renders i-040 and i-043 look the same, do not caption one as D2; whether renders i-037/055/052/049 show the B2 cabin.
- Lock dates and payment schedule live in this browser only (localStorage); no server enforcement.
- Skipped: customer delete, rename, search, per-customer links; dealer currency toggle not remembered; fixed-amount discounts; calendar arrow keys; last-visit tracking is this browser only.
- Critique items 4 and 8 not answered. Awaiting Heigo: repo name; builder order mapping in v1; margin warning still sends?; bundle vs seat pricing; PRD interview vs Notion row.
- Open comment threads (V48, checked 25 Nov, no new comments since V48): 28d262f5 "bizarre statuses" on Build sheet status (`#stg`), never answered; 0f3262f2 "looks like AI", redesign offered, no answer. 54 older threads not re-read.

## Next
- Heigo to pick: fix status labels (28d262f5), do the less-AI design pass (0f3262f2), or publish `pricing.html`. Then set the setup fee cap.

## Rules
- Do not use the Fjord sales manual previews (`sm-*.jpg`, stamped CONFIDENTIAL); they were not copied here.
- No search-engine scraping (Heigo rejected curl to duckduckgo/bing). Maker pages and specific files only.
- Light UI, no purple surfaces, no boat/anchor icons, no contractions in UI copy.
- EasySign repos (`~/Developer/yachtway-frontend-easysign-v2`, `~/Developer/yachtway-backend`) are read-only reference.

- 2 Dec 2026, V49: USD note shows today's ECB euro/dollar rate. build.py bakes the ECB daily rate at every build; the page also fetches api.frankfurter.app on load and re-renders (falls back to the baked rate if blocked).
