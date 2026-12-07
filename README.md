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

The build renders Markdown with Pandoc, prints HTML with WeasyPrint (no browser), and verifies that the PDF is one page and contains the same text as the HTML. Commit the source and generated formats together.

CI checks committed artifacts on master and pull requests. Pushing a branch under `build/` also regenerates and commits the outputs; review and merge that branch into master to publish. GitHub Pages serves the root directory, with Jekyll disabled to preserve raw Markdown.

Keep the public PDF and Markdown filenames stable so shared links remain valid.
