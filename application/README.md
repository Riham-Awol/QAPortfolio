# Application kit — Manual QA Tester (Junior), contractor pool

> This folder is for you, not for reviewers. Before you apply, either delete it or make the repo private and share only `projects/`, `tests/` and `templates/`.

| File | Use it for |
|---|---|
| [checklist.md](checklist.md) | Every requirement in the posting, what to prepare, and status |
| [application-answers.md](application-answers.md) | Draft answers for the application form |
| [interview-prep.md](interview-prep.md) | AI video interview and CTO call: likely questions with answers based on this portfolio |
| [trial-task-playbook.md](trial-task-playbook.md) | How to handle the paid 4–6 hour trial task |

## ⚠️ Make the portfolio yours before you submit (about 3–4 hours)
Reviewers and the CTO **will** ask about this work. Make sure every line is something you've done and understood:
1. Replace every `_[Your Name]_` / `_[email]_` placeholder (`grep -rn "Your Name" .`).
2. Run the app (`npm run serve:aut` → http://localhost:7002) and **reproduce all 8 bugs yourself** by hand.
3. Do the manual rows of [the cross-browser matrix](../projects/todomvc/cross-browser-matrix.md) on **your own** laptop and phone. Fill in the results, and add any new bug you find as BUG-009.
4. Run `npm test`. Read `tests/known-bugs.spec.ts` until you can explain what `test.fail()` does.
5. Be ready to explain BUG-001 in your own words (see interview-prep.md).
6. Optional, but strong: test one more real product (a website or a small open-source game) and add `projects/<name>/` with 3–5 bug reports. The role mentions **games**, so one game project would fill that gap.
