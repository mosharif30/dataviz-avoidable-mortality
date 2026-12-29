# Exercise 1 · Personal statement (Learning Agreement)

## 1. What I have read

- [x] I have read the fixed rules of the Learning Agreement.
- [x] I have read the levels of use (Encouraged, Allowed, Restricted) for each phase: Find, Clean, Analyze, Visualize, Present.

## 2. The AI tools I plan to use

| AI tool (and model, if known) | Phase | Task | Level in the Learning Agreement |
|-------------------------------|-------|------|---------------------------------|
| Claude Code (Claude Opus 5.5, and Claude Opus 5.6 from 2026-12-28 (after the Claude Code update)) | Find | Querying the Eurostat API, checking the structure and the licence of the datasets | Encouraged. Row: Searching for data with AI tools connected to data portals. Its condition (the source exists, it opens, what its licence is) was done in `docs/feasibility.md`. |
| Claude Code (Claude Opus 5.5, and Claude Opus 5.6 from 2026-12-28 (after the Claude Code update)) | Clean | Writing and running the cleaning scripts and the cleaning report | Allowed for the code. Row: Asking AI to suggest cleaning steps, formulas or code. Encouraged for the report. Row: Documenting your transformations with AI. |
| Claude Code (Claude Opus 5.5, and Claude Opus 5.6 from 2026-12-28 (after the Claude Code update)) | Analyze | Writing the code that merges the datasets and computes the numbers | Allowed. Row: Asking AI to write the code of your analysis. I recomputed the highest and the lowest rate of 2023 and the rho of question 1 myself in LibreOffice Calc: [`docs/independent_checks/README.md`](../docs/independent_checks/README.md). |
| Claude Code (Claude Opus 5.5, and Claude Opus 5.6 from 2026-12-28 (after the Claude Code update)) | Analyze | Running the analysis code and reporting the numbers | Restricted. Row: Using numbers computed by AI. |
| Claude Code (Claude Opus 5.5, and Claude Opus 5.6 from 2026-12-28 (after the Claude Code update)) | Visualize | Writing the code of the charts | Allowed. Row: Asking AI to write chart code or to help with the layout. |
| Claude Opus 5.5 on claude.ai | All phases | Translating my prompts from Persian into English | Allowed |
| Claude Code (Claude Opus 5.5, and Claude Opus 5.6 from 2026-12-28 (after the Claude Code update)) | Find, Clean | Reading the structure and at most 5 rows of the Eurostat data files | Restricted. Row: Giving a dataset, or part of it, to an external AI service. |

Added on 2026-12-28, after reading the Learning Agreement.

The condition of the Restricted use "Giving a dataset, or part of it, to an external AI service" was met: the licence was checked before the work (`docs/feasibility.md`; reuse with source acknowledgement is allowed), according to `CLAUDE.md` only the structure and at most 5 rows are read, and the data are public country statistics and contain no personal data.

Exception: on 2026-12-28, while preparing a search script, Claude Code printed the first 300 characters of both raw JSON files (10 values of `hlth_cd_apr` and 11 of `hlth_sha11_hf`). Tables of results computed from the data (the 27-country ranking, the 13-year EU series) were also shown in full. A second exception: on 2026-12-29, while recording my independent checks, Claude Code opened my two LibreOffice Calc screenshots (`docs/independent_checks/`), which show the 2023 values of most countries, more than 5 rows. On the same day, during the review of the repository, it opened the same two screenshots again. All of them are public aggregate statistics with no personal data. This is declared in `ai-usage/AI_LOG.md` and in decision D20 (`docs/decisions_detail.md`).

The condition of the Restricted use "Using numbers computed by AI": every number in the report comes from a script in the repository, and I recomputed the highest and the lowest treatable mortality rate of 2023 and the rho of question 1 myself in LibreOffice Calc; they were equal ([`docs/independent_checks/README.md`](../docs/independent_checks/README.md)).

Level of the translation: the Learning Agreement has no row for translation. "Correcting the grammar and making clearer a text that you wrote" is about my own text, so I use the default level (AI is allowed in every phase).

Plan changed on 2026-12-20: AI also used in the Present phase, declared in Appendix A.

Added on 2026-12-28:

| AI tool (and model, if known) | Phase | Task | Level in the Learning Agreement |
|-------------------------------|-------|------|---------------------------------|
| Claude Code (Claude Opus 5.5, and Claude Opus 5.6 from 2026-12-28 (after the Claude Code update)) | Present | Building the slides and the PDF, structuring the report, and writing its factual texts (data, method, findings with numbers) from the files of the repository. I write the interpretations, the answers and the title myself. (Corrected on 2026-12-29: before, this row said "from my texts".) | Allowed. Row: Asking AI to write or structure your texts. |

Added on 2026-12-29 (uses that were already in `ai-usage/AI_LOG.md` but not in this statement, and the review of the draft):

| AI tool (and model, if known) | Phase | Task | Level in the Learning Agreement |
|-------------------------------|-------|------|---------------------------------|
| Claude Code (Claude Opus 5.6) | Clean | Finding, summarising and comparing Eurostat's quality documents (Exercise 5). Added on 2026-12-29. | Allowed. Row: Asking AI to summarise or compare published documents on data quality. |
| Claude Code (Claude Opus 5.5, and Claude Opus 5.6 from 2026-12-28 (after the Claude Code update)) | Visualize | Accessibility checks of the charts with code (Exercise 11) and check of the Datawrapper chart. Added on 2026-12-29. | Encouraged. Closest row: Asking AI to critique your finished charts. |
| Claude Code (Claude Opus 5.5, and Claude Opus 5.6 from 2026-12-28 (after the Claude Code update)) | Present | Writing the alternative texts of the charts (Exercise 11). Added on 2026-12-29. | Allowed. Row: Asking AI to write the alternative text of a chart. |
| Claude Code (Claude Opus 5.6) | Present | Reviewing the whole repository before the upload of the draft, and making the corrections that I chose. Added on 2026-12-29. | Allowed. Closest row: Asking AI to write or structure your texts. |

My first plan, of 2026-12-19, said: "I do not plan to use AI in the Present phase. If my plan changes, I declare what I really do in the appendix of my project work." This plan changed on 2026-12-20 (see above).

## 3. How I will keep track of my conversations

- [x] As links to the conversations: the translation chat on claude.ai, https://claude.ai/share/90d092cf-9ef3-4153-8e14-8f423f325d19
- [x] As exports saved in my repository
- Where in my repository: the folder `ai-usage/sessions`, one file for each Claude Code session, created automatically by the hooks.

## 4. What I commit to

- [x] I will declare every use of AI in the Generative AI Usage appendix of my project work.
- [x] I understand that the appendix is mandatory, even if I use no generative AI.
- [x] I understand that the Learning Agreement may be revised during the course.

## 5. Comments on the levels (optional)

No comments.

## Date and version

- Name: Mohammadreza Sharifkhani
- Date: 2026-12-19 (last change: 2026-12-29)
- Version of the Learning Agreement that I read: Version 1, December 2026
- Link to my repository: https://github.com/mosharif30/dataviz-avoidable-mortality
