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
