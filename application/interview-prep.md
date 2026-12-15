# Interview prep — AI video interview and CTO call

Answer out loud in **60–90 seconds**: situation → what you did → result. Use examples from this portfolio. Don't memorise word for word; memorise the points.

## About you
**Tell me about yourself.**
→ Who you are, how you got into QA, what this portfolio shows (a full test cycle on a real app, 8 bugs, automation in CI), and what you want next (more products, including games).

**Why QA / why this role?**
→ You like turning "it's broken sometimes" into exact steps. Contract work suits you because each task has a clear scope.

## Core skills
**What makes a good bug report?**
→ One problem per report. A title you understand without opening it (what + where + when). Numbered steps from a known starting state. Expected result *with its source*. Actual result. Environment and build. Evidence. How often it reproduces. Example: BUG-003 includes the console error, the screenshot, and the fact that the "All" filter is wrongly highlighted.

**Severity vs priority?**
→ Severity is the impact on the user, and the tester sets it. Priority is how soon to fix, and the product owner sets it. Example: BUG-006 has medium severity, but its priority needs a product decision because the spec itself asks for hover.

**Walk me through your best bug.** (BUG-001)
1. In an exploratory session on unusual text, `it'd rain` showed up as `itɽ rain`.
2. I narrowed it down: `'s`, `'t` and `'ll` were fine, but `'d`, `'80s` and `'F` were broken. So it only happened when the apostrophe was followed by a hex digit (0–9, a–f).
3. That pointed to HTML escaping. In `template.js`, the apostrophe becomes `&#x27` **without a semicolon**, so the browser reads `&#x27d` as one character.
4. I also found that editing looks correct until you change filter, which is why users would find it confusing.
5. I wrote an automated test that fails while the bug exists and will pass once it's fixed.

**How do you write test cases from requirements?**
→ Turn every "should" in the spec into a checkable expected result, then add negative and edge cases: equivalence partitions (empty / spaces / valid / special characters), boundaries (0, 1, 2 items for "item/items"), and state changes (active ↔ completed ↔ editing).

**Exploratory vs scripted testing?**
→ Scripted testing confirms what the spec promises. Exploratory testing finds what nobody wrote down. I use time-boxed charters, e.g. *"Explore navigation with URLs and history to find state problems"*, which found BUG-003.

**What is regression testing? How do you choose what to re-run?**
→ Re-checking that things which worked still work after a change. First the smoke tests (core flows), then the area that changed and the areas around it, then the high-risk areas. See regression-checklist.md, and automate the stable, repetitive checks.

**How do you test on different browsers and devices?**
→ A matrix of the browsers and devices real users have. Real devices where possible; emulation (DevTools / Playwright) for breadth, clearly labelled as emulation. Mobile-specific checks include the on-screen keyboard, double-tap zoom, hover-only controls (BUG-006), autocorrect quotes, and rotation.

**You can't reproduce a bug a developer says is fixed / a developer says "works on my machine". What do you do?**
→ Compare the environment and build. Retry from a clean state (incognito, cache cleared). Record a video. Check the console and network. Note the reproduction rate (e.g. 3/10). Stay factual and friendly; the goal is the same fix.

**How would you test a game?**
→ Core loop and controls, win/lose conditions, score and save/load, pause/resume, alt-tab or phone call interruptions, different resolutions and aspect ratios, frame rate on low-end devices, audio settings, edge cases (spamming buttons, going out of map bounds), and soft-locks. Bug reports need a video and the exact level and position.

**How do you test an API / login form / payment form?** (be ready for a quick live scenario)
→ Login: valid and invalid credentials, empty fields, password masking, error messages that don't reveal which field was wrong, lockout, "remember me", session timeout, the Back button after logout. Payment: use test cards only; decline and 3-D Secure flows; double-clicking Pay.

## Automation
**What does your Playwright suite do?**
→ It uses the Page Object pattern (`tests/todo-page.ts`) and runs 31 checks of working features plus 8 known-bug tests on desktop and mobile. `test.fail()` marks open bugs, so the suite stays green and tells us when a bug is fixed. It uses web-first assertions and no fixed sleeps, so it isn't flaky. GitHub Actions runs Chromium, Firefox and WebKit on every push.

## Working as a contractor
**How do you handle an unclear brief?** → I ask specific questions early, write down my assumptions, and confirm the scope before starting.
**How do you report progress?** → A short update at agreed checkpoints: what's done, what's blocked, and the time left against the estimate.
**You find a critical bug two hours into a six-hour task.** → I report it immediately with the evidence instead of waiting for the final report, then carry on with the rest of the scope.
**Confidentiality?** → I don't share client details or screenshots, I keep NDA work out of my public portfolio, and I use 2FA on all work accounts.

## Questions to ask the CTO (choose 2–3)
- What kinds of products come through most often: web, mobile apps or games?
- What bug tracker and test management tools do clients use?
- How is a task's acceptance decided, and who reviews my deliverables?
- What does a great first task look like to you?
