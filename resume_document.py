"""Validated semantic view of the canonical Pandoc document."""
from dataclasses import dataclass
from pathlib import Path
from urllib.parse import urlsplit
from typing import Any
import json
import re
import subprocess

AstNode = dict[str, Any]


def inline_text(nodes: list[AstNode]) -> str:
    parts = []
    for node in nodes:
        kind = node['t']
        if kind == 'Str':
            parts.append(node['c'])
        elif kind in ('Space', 'SoftBreak', 'LineBreak'):
            parts.append(' ')
        elif kind in ('Strong', 'Emph', 'Strikeout'):
            parts.append(inline_text(node['c']))
        elif kind == 'Link':
            parts.append(inline_text(node['c'][1]))
        else:
            raise ValueError(f'Unsupported header inline: {kind}')
    return ''.join(parts)


@dataclass(frozen=True)
class Contact:
    kind: str
    label: str
    url: str


def contact_kind(url: str) -> str:
    parsed = urlsplit(url)
    if parsed.scheme == 'mailto' and parsed.path:
        return 'Email'
    if parsed.scheme == 'https':
        if parsed.hostname in ('linkedin.com', 'www.linkedin.com'):
            return 'LinkedIn'
        if parsed.hostname == 'github.com':
            return 'GitHub'
    raise ValueError(f'Unsupported contact URL: {url}')


@dataclass(frozen=True)
class ResumeDocument:
    name: str
    role: str
    specializations: str
    location: str
    contacts: tuple[Contact, ...]
    profile: str
    ast: AstNode

    @classmethod
    def load(cls, source: Path) -> 'ResumeDocument':
        ast = json.loads(subprocess.check_output(
            ['pandoc', '--from=commonmark', '--to=json', str(source)], text=True
        ))
        try:
            return cls.from_ast(ast)
        except ValueError as exc:
            raise ValueError(f'{source.name}: {exc}') from exc

    @classmethod
    def from_ast(cls, ast: AstNode) -> 'ResumeDocument':
        blocks = ast['blocks']
        if len(blocks) < 6 or [b['t'] for b in blocks[:6]] != [
            'Header', 'Para', 'Para', 'Para', 'Para', 'Header'
        ] or blocks[0]['c'][0] != 1 or blocks[5]['c'][0] != 2:
            raise ValueError('Expected H1, role, specializations, contacts, profile, H2')
        role = blocks[1]['c']
        if len(role) != 1 or role[0]['t'] != 'Strong':
            raise ValueError('Role must be a bold paragraph')
        nodes = blocks[3]['c']
        links = [i for i, n in enumerate(nodes) if n['t'] == 'Link']
        if len(links) != 3:
            raise ValueError('Expected three contact links')
        location = inline_text(nodes[:links[0]]).strip()
        if not location.endswith('·'):
            raise ValueError('Expected location separator')
        location = location.removesuffix('·').strip()
        for a, b in zip(links, links[1:]):
            if inline_text(nodes[a + 1:b]).strip() != '·':
                raise ValueError('Expected contact separator')
        if nodes[links[-1] + 1:]:
            raise ValueError('Unexpected text after contact links')
        contacts = tuple(
            Contact(contact_kind(nodes[i]['c'][2][0]),
                    inline_text(nodes[i]['c'][1]), nodes[i]['c'][2][0])
            for i in links
        )
        if tuple(c.kind for c in contacts) != ('Email', 'LinkedIn', 'GitHub'):
            raise ValueError('Expected Email, LinkedIn, GitHub in order')
        name = inline_text(blocks[0]['c'][2])
        specializations = inline_text(blocks[2]['c'])
        profile = inline_text(blocks[4]['c'])
        role_text = inline_text(role)
        if not all(s.strip() for s in (name, role_text, specializations, location, profile, *(c.label for c in contacts))):
            raise ValueError('Empty resume header field')
        return cls(name, role_text, specializations, location, contacts, profile, ast)

    @property
    def title(self) -> str:
        return f'{self.name} — {self.role}'

    @property
    def description(self) -> str:
        first_sentence = re.split(r'(?<=[.!?])\s+', self.profile, maxsplit=1)[0]
        return f'{first_sentence} {self.specializations}'

    @property
    def print_contacts(self) -> str:
        return ' · '.join((self.location, *(c.label for c in self.contacts)))

    @property
    def web_contacts(self) -> str:
        return ' '.join((self.location, *(c.kind for c in self.contacts)))
