from pathlib import Path
from html.parser import HTMLParser
import argparse
import json
import re
import subprocess
from weasyprint import HTML

ROOT = Path(__file__).resolve().parent
NAME = 'maxim-brashenko-resume'
LANGUAGES = ('en', 'ru')



def render_body(source, interactive):
    document = json.loads(subprocess.check_output(
        ['pandoc', '--from=commonmark', '--to=json', str(source)], text=True
    ))

    def to_html(blocks):
        return subprocess.check_output(
            ['pandoc', '--from=json', '--to=html5', '--wrap=none'],
            input=json.dumps({**document, 'blocks': blocks}), text=True
        )

    if not interactive:
        return to_html(document['blocks'])

    # Project the contact paragraph as a location and a compact link group.
    # The Markdown and print AST retain full addresses.
    contacts = {
        'mailto:maxim.brashenko+cv@gmail.com': ('Email', '<rect x="3" y="5" width="18" height="14" rx="2"/><path d="m3 7 9 6 9-6"/>'),
        'https://www.linkedin.com/in/j2h4u/': ('LinkedIn', '<rect x="3" y="3" width="18" height="18" rx="2"/><path d="M7 10v7m0-10v.1M11 17v-7m0 3a3 3 0 0 1 6 0v4"/>'),
        'https://github.com/j2h4u': ('GitHub', '<path d="M9 19c-4.3 1.3-4.3-2.2-6-2.7M15 22v-3.3a3 3 0 0 0-.8-2.3c2.7-.3 5.6-1.3 5.6-6A4.7 4.7 0 0 0 18.5 7a4.4 4.4 0 0 0-.1-3.3s-1-.3-3.5 1.3a13.4 13.4 0 0 0-7 0C5.4 3.4 4.4 3.7 4.4 3.7A4.4 4.4 0 0 0 4.3 7 4.7 4.7 0 0 0 3 10.4c0 4.7 2.9 5.7 5.6 6A3 3 0 0 0 8 18.7V22"/>'),
    }
    for index, block in enumerate(document['blocks']):
        if block['t'] == 'Header' and block['c'][0] == 2:
            break
        if block['t'] != 'Para':
            continue
        inlines = block['c']
        links = [inline for inline in inlines if inline['t'] == 'Link']
        if [link['c'][2][0] for link in links] != list(contacts):
            continue
        first_link = next(i for i, inline in enumerate(inlines) if inline['t'] == 'Link')
        location = to_html([{'t': 'Plain', 'c': inlines[:first_link]}]).strip().removesuffix('·').strip()
        rendered_links = []
        for link in links:
            url = link['c'][2][0]
            label, paths = contacts[url]
            icon = f'<svg aria-hidden="true" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">{paths}</svg>'
            rendered_links.append(f'<a href="{url}">{icon}<span>{label}</span></a>')
        contact_html = (
            '<div class="contact-block"><p class="contact-location">'
            + location + '</p><div class="contact-links">'
            + ' '.join(rendered_links) + '</div></div>'
        )
        document['blocks'][index] = {'t': 'RawBlock', 'c': ['html', contact_html]}
        break
    else:
        raise ValueError('Contact paragraph not found')

    # Project level-three headings within the experience section as native
    # disclosure widgets. Keep the canonical Markdown and print AST unchanged.
    output = []
    in_experience = False
    job_open = False
    blocks = document['blocks']
    i = 0
    while i < len(blocks):
        block = blocks[i]
        if block['t'] == 'Header':
            level, _, title = block['c']
            if level <= 3 and job_open:
                output.append({'t': 'RawBlock', 'c': ['html', '</details>']})
                job_open = False
            if level == 2:
                in_experience = bool(title) and title[0]['t'] == 'Str' and title[0]['c'] in ('Selected', 'Опыт')
            if level == 3 and in_experience:
                if i + 1 >= len(blocks) or blocks[i + 1]['t'] != 'Para':
                    raise ValueError('Experience heading must be followed by dates')
                heading = to_html([{'t': 'Plain', 'c': title}]).strip()
                dates = to_html([{'t': 'Plain', 'c': blocks[i + 1]['c']}]).strip()
                summary = (
                    '<details class="experience-item"><summary>'
                    '<span class="experience-label">'
                    f'<span class="experience-title">{heading}</span>'
                    f'<span class="experience-dates">{dates}</span></span>'
                    '</summary>'
                )
                output.append({'t': 'RawBlock', 'c': ['html', summary]})
                job_open = True
                i += 2
                continue
        output.append(block)
        i += 1
    if job_open:
        output.append({'t': 'RawBlock', 'c': ['html', '</details>']})
    return to_html(output)


def render_html(lang, interactive=True):
    name = f'{NAME}_{lang}'
    prefix = '../' if lang == 'ru' else ''
    body = render_body(ROOT / f'{name}.md', interactive)
    title = 'Максим Бращенко — Резюме' if lang == 'ru' else 'Maxim Brashenko — Resume'
    current = 'Актуальная версия:' if lang == 'ru' else 'Current version:'
    canonical = 'https://j2h4u.github.io/resume/' + ('ru/' if lang == 'ru' else '')
    en_href, ru_href = ('../', './') if lang == 'ru' else ('./', 'ru/')
    en_active = ' aria-current="page"' if lang == 'en' else ''
    ru_active = ' aria-current="page"' if lang == 'ru' else ''
    language_nav = f'<div class="language-switch" role="group" aria-label="Language"><a href="{en_href}" hreflang="en" lang="en"{en_active}>EN</a><a href="{ru_href}" hreflang="ru" lang="ru"{ru_active}>RU</a></div>'
    language_label = 'Язык резюме' if lang == 'ru' else 'Resume language'
    language_dropdown = f'<div class="language-dropdown"><label><svg aria-hidden="true" viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" stroke-width="1.8"><circle cx="12" cy="12" r="9"/><path d="M3 12h18M12 3a15 15 0 0 1 0 18 15 15 0 0 1 0-18Z"/></svg><select aria-label="{language_label}" id="resume-language"><option value="{en_href}"{" selected" if lang == "en" else ""}>EN</option><option value="{ru_href}"{" selected" if lang == "ru" else ""}>RU</option></select></label></div>'
    style = (ROOT / 'resume.css').read_text(encoding='utf-8')
    theme_script = "(() => {\n  const root = document.documentElement;\n  const modes = ['light', 'system', 'dark'];\n  let mode = 'light';\n  try { const saved = localStorage.getItem('resume-theme'); if (modes.includes(saved)) mode = saved; } catch (_) {}\n  function apply() {\n    root.dataset.theme = mode;\n    document.querySelectorAll('[data-theme-choice]').forEach(button => {\n      button.setAttribute('aria-pressed', String(button.dataset.themeChoice === mode));\n    });\n  }\n  apply();\n  document.addEventListener('DOMContentLoaded', () => {\n    apply();\n    document.querySelectorAll('[data-theme-choice]').forEach(button => {\n      button.addEventListener('click', () => {\n        mode = button.dataset.themeChoice;\n        try { localStorage.setItem('resume-theme', mode); } catch (_) {}\n        apply();\n      });\n    });\n    root.classList.add('theme-ready');\n  });\n})();"
    theme_script = theme_script.replace("root.classList.add('theme-ready');", "root.classList.add('theme-ready'); const select = document.getElementById('resume-language'); if (select) { select.addEventListener('change', () => { window.location.href = select.value; }); }")
    return f'''<!doctype html>
<html lang="{lang}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>{title}</title><link rel="icon" href="{prefix}favicon.svg"><link rel="alternate" type="text/markdown" href="{prefix}{name}.md"><style>{style}</style><script>{theme_script}</script></head>
<body><nav class="toolbar" aria-label="Resume controls"><div class="downloads"><a href="{prefix}{name}.pdf" download><svg aria-hidden="true" viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="M12 3v12m-5-5 5 5 5-5M4 16v4h16v-4"/></svg><span>PDF</span></a> <a href="{prefix}{name}.md" download aria-label="Download Markdown"><svg aria-hidden="true" viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="M12 3v12m-5-5 5 5 5-5M4 16v4h16v-4"/></svg><span class="format-long">Markdown</span><span class="format-short" aria-hidden="true">MD</span></a></div>{language_nav}{language_dropdown}<div class="theme-switch desktop-theme" role="group" aria-label="Color theme"><button type="button" data-theme-choice="light" title="Light theme" aria-label="Light theme" aria-pressed="true"><svg aria-hidden="true" viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="4"/><path d="M12 2v2m0 16v2M2 12h2m16 0h2M5 5l1.5 1.5m11 11L19 19M5 19l1.5-1.5m11-11L19 5"/></svg></button><button type="button" data-theme-choice="system" title="System theme" aria-label="System theme" aria-pressed="false"><svg aria-hidden="true" viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><rect x="3" y="4" width="18" height="13" rx="2"/><path d="M8 21h8m-4-4v4"/></svg></button><button type="button" data-theme-choice="dark" title="Dark theme" aria-label="Dark theme" aria-pressed="false"><svg aria-hidden="true" viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="M20.9 13.35A9 9 0 0 1 10.65 3.1 9 9 0 1 0 20.9 13.35Z"/></svg></button></div></nav><main>{body}<footer>{current} <a href="{canonical}">{canonical.removeprefix("https://")}</a></footer><div class="mobile-appearance"><div class="theme-switch" role="group" aria-label="Color theme"><button type="button" data-theme-choice="light" title="Light theme" aria-label="Light theme" aria-pressed="true"><svg aria-hidden="true" viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="4"/><path d="M12 2v2m0 16v2M2 12h2m16 0h2M5 5l1.5 1.5m11 11L19 19M5 19l1.5-1.5m11-11L19 5"/></svg></button><button type="button" data-theme-choice="system" title="System theme" aria-label="System theme" aria-pressed="false"><svg aria-hidden="true" viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><rect x="3" y="4" width="18" height="13" rx="2"/><path d="M8 21h8m-4-4v4"/></svg></button><button type="button" data-theme-choice="dark" title="Dark theme" aria-label="Dark theme" aria-pressed="false"><svg aria-hidden="true" viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="M20.9 13.35A9 9 0 0 1 10.65 3.1 9 9 0 1 0 20.9 13.35Z"/></svg></button></div></div></main></body></html>
'''


class MainText(HTMLParser):
    def __init__(self):
        super().__init__()
        self.inside = False
        self.parts = []

    def handle_starttag(self, tag, attrs):
        if tag == 'main':
            self.inside = True

    def handle_endtag(self, tag):
        if tag == 'main':
            self.inside = False

    def handle_data(self, data):
        if self.inside:
            self.parts.append(data)


def validate(rendered, page, pdf, print_rendered):
    if page.read_text(encoding='utf-8') != rendered:
        raise SystemExit('HTML is out of date; run python build.py')
    info = subprocess.check_output(['pdfinfo', str(pdf)], text=True)
    if not re.search(r'^Pages:\s+[12][ \t]*$', info, re.M):
        raise SystemExit('Expected a one- or two-page PDF')
    parser = MainText()
    parser.feed(print_rendered)
    actual = subprocess.check_output(['pdftotext', '-raw', str(pdf), '-'], text=True)
    def normalize(value):
        return re.sub(r'\s+|•', '', value).casefold()
    web_parser = MainText()
    web_parser.feed(rendered)
    web_text = ' '.join(web_parser.parts)
    full_text = ' '.join(parser.parts)
    # The only intentional text difference is the contact presentation.
    full_text, replacements = re.subn(
        r'\s*·\s*maxim\.brashenko\+cv@gmail\.com\s*·\s*linkedin\.com/in/j2h4u\s*·\s*github\.com/j2h4u',
        ' Email LinkedIn GitHub',
        full_text, count=1
    )
    if replacements != 1:
        raise SystemExit('Expected full contact addresses in print')
    if normalize(web_text) != normalize(full_text):
        raise SystemExit('Web and print content differs beyond contact labels')
    if normalize(' '.join(parser.parts)) != normalize(actual):
        raise SystemExit('PDF text differs from HTML')
    print('Verified: current HTML, one- or two-page PDF, matching text')


def main():
    cli = argparse.ArgumentParser()
    cli.add_argument('--check', action='store_true', help='Validate committed artifacts without rebuilding')
    args = cli.parse_args()
    for lang in LANGUAGES:
        page = ROOT / ('index.html' if lang == 'en' else 'ru/index.html')
        pdf = ROOT / f'{NAME}_{lang}.pdf'
        rendered = render_html(lang)
        print_rendered = render_html(lang, interactive=False)
        if not args.check:
            page.parent.mkdir(parents=True, exist_ok=True)
            page.write_text(rendered, encoding='utf-8')
            HTML(string=print_rendered, base_url=str(page.parent)).write_pdf(str(pdf))
        validate(rendered, page, pdf, print_rendered)
        print(f'Validated {lang}')


if __name__ == '__main__':
    main()
