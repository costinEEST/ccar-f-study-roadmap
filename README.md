# CCAR-F study roadmap

A study plan for the **Claude Certified Architect – Foundations** exam (CCAR-F), based on the official exam guide v1.2 (December 2026). It picks the most useful free material, puts it in order, and tracks whether you are ready to book.

This is an unofficial project, not affiliated with Anthropic. It contains no real exam questions.

> **Check first that you can register.** The exam is only open to people whose company is in the Claude Partner Network, using a company email address. See the [eligibility page](https://anthropic-partners.skilljar.com/page/certification-eligibility).

**Open it online: [the roadmap](https://costineest.github.io/ccar-f-study-roadmap/), [the study notes](https://costineest.github.io/ccar-f-study-roadmap/notes.html) and [the practice questions](https://costineest.github.io/ccar-f-study-roadmap/practice.html).**

## What's here

| File                                  | What it is                                                                                                                                   |
| ------------------------------------- | -------------------------------------------------------------------------------------------------------------------------------------------- |
| `index.html`                          | The 5-week plan (about 52 hours, or a 10-day version), all 30 task statements, the six scenarios, a one-page review, and a readiness tracker |
| `practice.html`                       | 26 original questions on guide topics that other practice sets may miss, with a reason for every option                                      |
| `notes.html`                          | Start page for 28 short study notes that cover all 30 tasks, in reading order                                                                |
| `exam-thinking.html`, `hooks.html`, … | The notes, one file for each topic. They share `notes.css`                                                                                   |
| `course-map.html`                     | The lessons of the Packt video course, matched to exam tasks and notes                                                                       |
| `guide.js`                            | Opens your local copy of the exam guide when you study offline                                                                               |
| `offline.js`, `offline.css`, `sw.js`  | The button that saves the online version in your browser, so that it opens without internet                                                  |
| `offline.html`                        | What you see without internet if a page isn't saved                                                                                          |
| `offline-files.json`                  | The files that the button saves. `scripts/build-offline-list.mjs` writes it                                                                  |
| `roadmap.html`                        | Sends old links to `index.html`                                                                                                              |
| `duplicates.md`                       | Which practice sets share questions, so that you don't count the same mock twice                                                             |
| `scripts/setup.sh`                    | Downloads the study repositories and the exam guide                                                                                          |
| `scripts/check_duplicates.py`         | Compares the practice sets and writes `duplicates.md`                                                                                        |

## Offline

- **Online version:** press **Save for offline use** on the [roadmap](https://costineest.github.io/ccar-f-study-roadmap/#offline), and wait until it says that all pages are saved. They then open without internet at the same address. With internet, you always get the newest version, and the button tells you when the saved copy can be updated. "Remove saved copy" deletes only the copy. Clearing the browser's site data also deletes your progress.
- **Local copy:** open `index.html` from the folder. The pages load nothing from the internet.

Links to other websites still need internet. `setup.sh`, below, downloads the exam guide and the study repositories, and links to them in your local copy then work offline too.

## Run it locally

The online version is enough for studying. Get a local copy to run the exercises or read the exam guide and study repositories offline. You need Git, and [uv](https://docs.astral.sh/uv/getting-started/installation/) for anything in Python.

```bash
git clone https://github.com/costinEEST/ccar-f-study-roadmap.git
cd ccar-f-study-roadmap
./scripts/setup.sh
```

Then open `index.html` in a browser. Links to the exam guide and the study repositories now open your downloaded files, so they also work offline.

`setup.sh` puts about 230 MB into `repos/` and `pdfs/`. Git ignores both folders. If a download is interrupted, run it again.

Your progress is saved only in the browser you use, and separately for the online and local versions. Export it from the tracker now and then, or to move it.

## Python

There are two separate setups.

**The exercises** are in dip4k's repository, which has its own environment:

```bash
cd repos/claude_cert_architect_foundation_prep
uv sync
uv run pytest
```

Its README says the tests need no API key. The ten examples that call the Claude API do need one, and calls cost money. The roadmap lists which ones. These commands come from that repository's docs and haven't been tested here yet.

**The duplicate check** uses the environment of this repository. For the full comparison, first save Matthew Purcell's [practice questions](https://www.linkedin.com/posts/purcellmatthew_ccar-f-practice-exam-questions-v2-ugcPost-7491707994921938944-FhH5) as `pdfs/purcell-practice-questions-v2.pdf`; without that file, his set is skipped.

```bash
uv sync
uv run scripts/check_duplicates.py
```

If you change the script, run `uv run ruff check`, `uv run ruff format --check` and `uv run ty check`.

## Change a page

After you change a page, write the list for the offline button again, and commit it together with the page. You need [Node.js](https://nodejs.org/) 22 or newer. For a new page, run `git add` first. Save all files before you run it: an editor that formats on save changes them, and then the list is wrong again.

```bash
node scripts/build-offline-list.mjs
```

If you forget it, the button can't save the changed page. The "Offline list" check on GitHub then fails.

## Sources

The study material belongs to its authors. Only the one-page review is adapted from another project, under its MIT license: see [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md). The study notes use their own words and examples, and are checked against the exam guide and Anthropic's docs. Everything else is only linked. Check each project's own license.

**Official**

- [Certification page](https://anthropic-partners.skilljar.com/claude-certified-architect-foundations-certification), [FAQ](https://anthropic-partners.skilljar.com/page/faq-certifications) and [exam policies](https://anthropic-partners.skilljar.com/page/policies-certifications)
- [Exam guide v1.2 (PDF)](https://cc.sj-cdn.net/instructor/34hhd92iyp94a0gtbr15cy5jk/public/1796944047/Claude+Certified+Architect+-+Foundations+Exam+Guide+%28v1.2%29.pdf)

**Used in the plan**

- [vkorost/claude-certified-architect-guide](https://github.com/vkorost/claude-certified-architect-guide): the main text, also [readable online](https://books.vladimir.org/books/claude-certified-architect/)
- [dip4k/claude_cert_architect_foundation_prep](https://github.com/dip4k/claude_cert_architect_foundation_prep): Python examples and drills
- [utkarsh1agarwal/claude-architect-exam-guide](https://github.com/utkarsh1agarwal/claude-architect-exam-guide): mock exams
- [paullarionov/claude-certified-architect](https://github.com/paullarionov/claude-certified-architect): study guide and a mock exam
- Daniel Vaughan, [The Claude Certified Architect Study Guide](https://www.packtpub.com/en-us/product/the-claude-certified-architect-study-guide-9781808828126) (Packt, 2026), part 1: to learn more
- Karan Gupta, [Claude Certified Architect Foundations](https://www.packtpub.com/en-us/product/claude-certified-architect-foundations-9781809311160) (Packt video course, 2026): a source for the study notes
- [preporato/claude-certification-guide](https://github.com/preporato/claude-certification-guide): the first diagnostic test
- [ilouhmam2/ccar-f-claude-certified-architect-study-guide](https://github.com/ilouhmam2/ccar-f-claude-certified-architect-study-guide): patterns in wrong answers
- [argami/ccarflashcards](https://github.com/argami/ccarflashcards) and [argami/ccarf-rpg](https://github.com/argami/ccarf-rpg): flashcards and a quiz game
- Matthew Purcell: [60 practice questions](https://www.linkedin.com/posts/purcellmatthew_ccar-f-practice-exam-questions-v2-ugcPost-7491707994921938944-FhH5) and a [3-page quick reference](https://www.linkedin.com/posts/purcellmatthew_ccar-f-exam-quick-reference-ugcPost-7491711563893039104-Q1VM)

- [Amey Thakur, CLAUDE-CERTIFICATIONS](https://github.com/Amey-Thakur/CLAUDE-CERTIFICATIONS): the basis of the one-page review, plus 95 practice questions, also [online](https://amey-thakur.github.io/CLAUDE-CERTIFICATIONS/). `setup.sh` downloads only the question file, for the duplicate check
- [AI Cert Guides](https://aicertguides.com/learn): free lessons and build exercises for each task, and paid [mock exams](https://aicertguides.com/mock-exam)

**Not reviewed yet**

- [Study These 10 Topics First](https://www.youtube.com/watch?v=Sj-gkbIDhio), a video by Manifold AI Learning, with a [companion page](https://resources.nachiketh.in/videos/claude-certified-architect-foundations-ccar-f-top-10-topics-december-v1-2-update)
- [Full course, 9+ hours](https://www.youtube.com/watch?v=OVqSHuqN34k), a video by sthithapragna

## How it was made

The pages, questions and scripts were written with Claude Code and reviewed with Codex, against exam guide v1.2 and the public Claude documentation. If something disagrees with the official guide, trust the guide.

## License

[MIT](LICENSE) for the pages, questions and scripts in this repository. The one-page review is adapted from Amey Thakur's work, also under MIT: see [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md). The license doesn't cover the linked repositories, PDFs or the official exam guide, which keep their own terms.
