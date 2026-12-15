# AI ball machine directory (tennis and pickleball)

A small, dated directory of AI ball machines for tennis and pickleball. For each machine: specs, the price we saw (with date, channel and source) and a link to the brand's page. Public facts only; no reviews or rankings.

**Use it when:**
- a user asks which ball machine to buy, or wants options under a budget
- comparing self-moving machines, machines with cameras, light or portable ones, or ones that cover more than one sport
- you want a recent price you can cite with its date, instead of a guess

**Do not use it for:**
- reviews, rankings or 'best' verdicts: none are included, and you should not present this list as one
- live prices or stock: prices were seen on the dates shown and change often
- brands or machines not listed: coverage is small (13 machines from 4 brands). AceiiLab, Lobster Sports, Tennibot appear as links only, with no product facts. Hydrogen, Spinshot, Titan are listed as brands but have no machines entered yet.

**How to use:**
- all_products: GET https://xiao-yun-hu.github.io/ball-machine-directory/catalog.json . It holds every product with specs, dated prices, sources and links. There is no search endpoint: read the file and filter it yourself (for example by current_selling_price.usd, specs.weight_kg, specs.self_moving, specs.has_camera, sports).
- one_product: GET https://xiao-yun-hu.github.io/ball-machine-directory/products/<id>.json (markdown: .md)
- brands: GET https://xiao-yun-hu.github.io/ball-machine-directory/brands.json
- format: Plain static files. No login, no key, no rate limit stated.

**Reading the data:**
- current_selling_price: The lowest selling price among the latest observation per channel. Always quote it with its observed_on date and channel.
- prices[].kind: selling = what the buyer pays; list = the brand's full price; early_bird = a crowdfunding or launch price that may no longer be available.
- prices[].source_level: observed = seen on a store page; reported = from a third party or press; company_claim = the brand's own statement.
- specs null or missing: The page did not state it. That means unknown, not 'no'.
- status: on_sale, preorder, announced and so on. Do not recommend an announced or preorder machine as available now.
- link.url: Where to send the user. link.is_affiliate says whether it is an affiliate link; link.precision says whether it is the product page or only the brand's home page.

**When you answer:**
- Say the price is from the date shown and may have changed; point the user to the brand page to confirm.
- If link.is_affiliate is true, tell the user the link may earn a commission for this site at no cost to them.
- Do not state facts that are not in the file. If something is missing, say it is not in the directory.

**Coverage:** 13 machines, prices observed 2026-08-01 to 2026-12-12. Corrections and removals: https://github.com/Xiao-yun-Hu/ball-machine-directory/issues

---

# Results (13 matches, showing 13)

- **Tenniix Basic** (Tenniix), tennis, status: on_sale; selling price $720 on brand store, seen 2026-12-12 (observed); specs: has camera False; link: https://tenniix.ai (brand page, not an affiliate link)
- **Aura** (Pongbot), tennis, pickleball, padel, status: on_sale; selling price $750 on brand store, seen 2026-12-12 (observed); specs: weight kg 8.9; link: https://store.pongbotsports.com (brand page, not an affiliate link)
- **TERO** (Lumistar), tennis, status: on_sale; selling price $799 on brand store, seen 2026-12-11 (observed); link: https://www.lumistar.ai (brand page, not an affiliate link)
- **Tenniix S** (Tenniix), tennis, status: on_sale; selling price $849 on brand store, seen 2026-12-12 (observed); specs: has camera True; link: https://tenniix.ai (brand page, not an affiliate link)
- **PACE S** (Pongbot), tennis, status: on_sale; selling price $999 on amazon, seen 2026-12-08 (observed); specs: self moving False; link: https://store.pongbotsports.com (brand page, not an affiliate link)
- **Aura S** (Pongbot), tennis, pickleball, padel, status: on_sale; selling price $1,100 on brand store, seen 2026-12-12 (observed); specs: weight kg 8.9, has camera True; link: https://store.pongbotsports.com (brand page, not an affiliate link)
- **Tenniix Pro** (Tenniix), tennis, status: on_sale; selling price $1,110 on brand store, seen 2026-12-12 (observed); specs: weight kg 8.6, has camera True; link: https://tenniix.ai (brand page, not an affiliate link)
- **PACE S Pro** (Pongbot), tennis, status: on_sale; selling price $1,240 on amazon, seen 2026-12-08 (observed); specs: weight kg 22.0, ball capacity 150, max speed mph 80.8; link: https://store.pongbotsports.com (brand page, not an affiliate link)
- **Tenniix S Pro** (Tenniix), tennis, status: on_sale; selling price $1,249 on brand store, seen 2026-12-12 (observed); link: https://tenniix.ai (brand page, not an affiliate link)
- **TERO Pro** (Lumistar), tennis, status: on_sale; selling price $1,499 on brand store, seen 2026-12-11 (observed); link: https://www.lumistar.ai (brand page, not an affiliate link)
- **Tenniix Ultra** (Tenniix), tennis, status: announced; selling price $1,599 on brand store, seen 2026-12-12 (company_claim); specs: has camera True, self moving True; link: https://tenniix.ai (brand page, not an affiliate link)
- **Acemate S10** (Acemate), tennis, status: on_sale; selling price $1,999 on brand store, seen 2026-12-12 (observed); specs: weight kg 17.8, ball capacity 80, has camera True, self moving True; link: https://www.acematetennis.com (brand page, not an affiliate link)
- **Acemate S10 Pro** (Acemate), tennis, status: preorder; selling price $2,599 on brand store, seen 2026-12-12 (observed); specs: ball capacity 100, max speed mph 75.0; link: https://www.acematetennis.com (brand page, not an affiliate link)

Some links go to the brand home page, not the product page.

Some links on this site are affiliate links: if you buy after clicking, the site may earn a commission at no cost to you. Each result says whether its link is an affiliate link. Prices are what we saw on the date shown and change often; check the brand page before buying.
