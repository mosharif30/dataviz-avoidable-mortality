# Exercise 1 · Personal statement (Learning Agreement)

## 1. What I have read

- [x] I have read the fixed rules of the Learning Agreement.
- [x] I have read the levels of use (Encouraged, Allowed, Restricted) for each phase: Find, Clean, Analyze, Visualize, Present.

## 2. The AI tools I plan to use

| AI tool (and model, if known) | Phase | Task | Level in the Learning Agreement |
|-------------------------------|-------|------|---------------------------------|
| Claude Code (model Claude Opus 5.5, `claude-opus-5-5`) | Find | Querying the Eurostat API, checking the structure and the licence of the datasets | Encouraged. Row: Searching for data with AI tools connected to data portals. Its condition (the source exists, it opens, what its licence is) was done in `docs/feasibility.md`. |
| Claude Code (model Claude Opus 5.5, `claude-opus-5-5`) | Clean | Writing and running the cleaning scripts and the cleaning report | Allowed for the code. Row: Asking AI to suggest cleaning steps, formulas or code. Encouraged for the report. Row: Documenting your transformations with AI. |
| Claude Code (model Claude Opus 5.5, `claude-opus-5-5`) | Analyze | Writing the code that merges the datasets and computes the numbers | Allowed. Row: Asking AI to write the code of your analysis. I will recompute the numbers myself in LibreOffice Calc. |
| Claude Code (model Claude Opus 5.5, `claude-opus-5-5`) | Visualize | Writing the code of the charts | Allowed. Row: Asking AI to write chart code or to help with the layout. |
| Claude Opus 5.5 on claude.ai | All phases | Translating my prompts from Persian into English | Encouraged. Row: Correcting the grammar and making clearer a text that you wrote. The content is my own. |
| Claude Code (model Claude Opus 5.5, `claude-opus-5-5`) | Find, Clean | Reading the structure and at most 5 rows of the Eurostat data files | Restricted. Row: Giving a dataset, or part of it, to an external AI service. |

Added on 2026-12-28, after reading the Learning Agreement.

The condition of the Restricted use was met: the licence was checked before the work (`docs/feasibility.md`; reuse with source acknowledgement is allowed), according to `CLAUDE.md` only the structure and at most 5 rows are read, and the data are public country statistics and contain no personal data.

Plan changed on 2026-12-20: AI also used in the Present phase, declared in Appendix A.

I do not plan to use AI in the Present phase. If my plan changes, I declare what I really do in the appendix of my project work.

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
- Date: 2026-12-19
- Version of the Learning Agreement that I read: Version 1, December 2026
- Link to my repository: https://github.com/mosharif30/dataviz-avoidable-mortality
