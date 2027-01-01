# M4 milestone review

Reviewer /root/stockmilestone on codex/m4-ingredient-inventory. Integrated range 19804323abd8e74c94346224512d66c3884a7fb8..9858e1e1c6dfa15d5cf76e8a9b569aa037e5979b. Implementation parent 615a04380033ee592832ba492be44cf18cbcefb1. Scope includes stock model, migration, forms, routes, views, catalogue links, inventory templates and styles, browser and Django tests, CI and planning records.

Changes requested. P2 INV-MOBILE-1, F3/M4-4. Independently reproduced using offline Chrome and inspected screenshots, recording, audits, migration, browser and regression logs.

At hops.html:107, grains.html:112 and yeasts.html:111 the Add actions started beyond a 390px viewport. Selenium scrolled sideways on click. Coordinator reproduced before navigation, placed the action beside each name and isolated wide tables in scrollable regions. Awaiting confirmation on correction.

No deferrals. Synthetic data and Chrome emulation only. All changes require current-head reassessment before Pixel handoff.
