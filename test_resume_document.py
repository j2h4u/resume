from pathlib import Path
from copy import deepcopy
from html.parser import HTMLParser
import unittest
from resume_document import ResumeDocument
from build import render_html, social_metadata

ROOT = Path(__file__).resolve().parent


class MetadataParser(HTMLParser):
    def __init__(self):
        super().__init__()
        self.tags = {}

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == 'meta' and 'content' in attrs:
            self.tags[attrs.get('property', attrs.get('name'))] = attrs['content']


class ResumeTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.docs = {
            lang: ResumeDocument.load(ROOT / f'maxim-brashenko-resume_{lang}.md')
            for lang in ('en', 'ru')
        }

    def test_metadata_matches_source(self):
        for lang, doc in self.docs.items():
            with self.subTest(lang=lang):
                parser = MetadataParser()
                parser.feed(render_html(lang, doc))
                tags = parser.tags
                self.assertEqual(tags['og:title'], doc.title)
                self.assertEqual(tags['og:description'], doc.description)
                self.assertEqual(tags['description'], doc.description)
                self.assertEqual(tags['twitter:title'], doc.title)
                self.assertEqual(tags['twitter:description'], doc.description)
                self.assertEqual(tags['og:url'], 'https://j2h4u.github.io/resume/' + ('ru/' if lang == 'ru' else ''))
                self.assertNotIn('og:image', tags)

    def test_projection_does_not_mutate_source(self):
        for lang, doc in self.docs.items():
            before = deepcopy(doc.ast)
            render_html(lang, doc)
            render_html(lang, doc, interactive=False)
            self.assertEqual(doc.ast, before)

    def test_invalid_header_fails(self):
        ast = deepcopy(self.docs['en'].ast)
        ast['blocks'].pop(1)
        with self.assertRaises(ValueError):
            ResumeDocument.from_ast(ast)

    def test_invalid_role_fails(self):
        ast = deepcopy(self.docs['en'].ast)
        ast['blocks'][1]['c'] = [{'t': 'Str', 'c': 'Role'}]
        with self.assertRaises(ValueError):
            ResumeDocument.from_ast(ast)

    def test_metadata_escapes_attribute_values(self):
        from dataclasses import replace
        doc = replace(self.docs['en'], name='A & "B"')
        parser = MetadataParser()
        parser.feed(social_metadata(doc, 'en', 'https://example.com/'))
        self.assertEqual(parser.tags['og:title'], doc.title)


if __name__ == '__main__':
    unittest.main()
