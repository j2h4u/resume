# Resume

[HTML](https://j2h4u.github.io/resume/) · [PDF](https://j2h4u.github.io/resume/maxim-brashenko-resume.pdf) · [Markdown](https://j2h4u.github.io/resume/maxim-brashenko-resume.md)

Edit only `maxim-brashenko-resume.md` for content and `resume.css` for presentation. HTML and PDF are generated, not manually edited.

## Build

Install Python 3.10+, Pandoc, Poppler (pdfinfo and pdftotext), and WeasyPrint's system dependencies (Pango and suitable fonts, e.g. Liberation Sans).

```sh
python -m pip install -r requirements.txt
python build.py
python build.py --check
```

The build renders Markdown with Pandoc, prints HTML with WeasyPrint (no browser), and verifies that the PDF is one or two pages and contains the same text as the HTML. Local builds are optional; CI generates and commits both artifacts automatically.

Edit the Markdown directly on master (including through the GitHub web editor or API). GitHub Actions builds and verifies both formats, commits the generated files back to master, and explicitly deploys the verified public files to GitHub Pages. Pull requests build and validate without publishing. A manual run is also available from the Actions tab. No intermediate build branch is needed. The workflow uses the repository GITHUB_TOKEN; its generated commits do not recursively trigger the workflow. GitHub Pages supports direct deployment from this workflow on the configured source branch; the recommended Pages source setting is GitHub Actions.

Keep the public PDF and Markdown filenames stable so shared links remain valid.

## Design tokens

`resume.css` defines semantic type, spacing, layout, and color tokens. The document elements consume these tokens; print overrides token values independently from the screen. Light is the first-visit default, with optional system and dark modes. Keep Markdown free of styling and presentation markup.

## Experience projections

The web renderer uses Pandoc's document AST to project experience headings and their dates into native, initially collapsed `details` elements. The PDF renders the unmodified document AST, with all experience visible. Both projections are checked for matching text. No HTML markup is needed in Markdown.
