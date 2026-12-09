# Resume

[English](https://j2h4u.github.io/resume/) · [Русский](https://j2h4u.github.io/resume/ru/)

The English Markdown (`maxim-brashenko-resume_en.md`) is the canonical content. Maintain the Russian translation (`maxim-brashenko-resume_ru.md`) alongside it. Translation is an editorial task, never an automatic CI operation.

Each language has its own generated HTML and PDF. Download buttons link to the current language's files. The shared stylesheet defines semantic screen and print design tokens. Experience uses native collapsed disclosures on the web and fully expanded content in print.

## Build

Install Python 3.10+, Pandoc, Poppler, and WeasyPrint system dependencies (Pango and Liberation fonts).

```sh
python -m pip install -r requirements.txt
python build.py
python build.py --check
```

GitHub Actions builds both languages, validates PDF page counts and text parity, commits generated files, and deploys the public files to Pages. Edit the Markdown directly on master; no intermediate branch is required. Pull requests build without publishing. No legacy download aliases are maintained.

## Browser behavior

The build embeds independent classic scripts from `js/language.js` and `js/theme.js` in the web pages only. The language script checks the saved manual choice, then the primary browser language; Russian locales select Russian, everything else falls back to English. Direct Russian links stay Russian. Manual selection wins even when storage is blocked. The theme script independently manages appearance. Test language routing with `node --test js/*.test.cjs` (Node.js 20+); CI runs these tests before rendering.

## Semantic document contract

`resume_document.py` parses each Markdown once into a validated, typed header view over its Pandoc AST. The opening blocks must be H1 name, bold role, specializations, location and three links (Email, LinkedIn, GitHub), profile paragraph, then H2. HTML and PDF share the same AST; the web projection does not mutate it. Page title, Open Graph and Twitter metadata derive from name, role, first profile sentence and specializations. No image is generated and no metadata is duplicated in Markdown. Run `python -m unittest test_resume_document` to validate the contract and projections.

## Release verification

Build quality gates fail closed. The build creates an immutable SHA-256 manifest of the staged public files and uploads it as a workflow artifact. Pages deployment and public verification run independently after build; verification polls canonical EN/RU URLs and all downloads without cache-busting, for up to 24 minutes. A failed Pages action is advisory, but failed public verification is fatal. The final release job reports both outcomes. Pages still controls CDN invalidation and its official action may cancel on timeout; we do not bypass that behavior. The old deployment-ID-specific cancellation workaround has been removed. Run verifier unit tests with `python -m unittest discover -s ci -p 'test_*.py'`.
