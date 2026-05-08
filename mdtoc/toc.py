'''Parse Markdown headings and render them as a nested bullet list.'''

import re
from dataclasses import dataclass

START_MARKER = '<!-- toc -->'
END_MARKER = '<!-- /toc -->'

_FENCE = re.compile(r'^\s*(```|~~~)')
_HEADING = re.compile(r'^(#{1,6})\s+(.*?)\s*#*\s*$')
_UNSAFE = re.compile(r'[^a-z0-9 _-]')


@dataclass(frozen=True)
class Heading:
    '''A single ATX heading with its level and cleaned text.'''

    level: int
    text: str


def parse_headings(text):
    '''Return headings that live outside fenced code blocks.'''
    headings = []
    in_fence = False
    for line in text.splitlines():
        if _FENCE.match(line):
            in_fence = not in_fence
            continue
        if in_fence:
            continue
        match = _HEADING.match(line)
        if match:
            headings.append(Heading(len(match.group(1)), match.group(2).strip()))
    return headings


def slugify(heading):
    '''Turn one heading into a GitHub style anchor fragment.'''
    cleaned = _UNSAFE.sub('', heading.text.strip().lower())
    return cleaned.replace(' ', '-')


def anchors(headings):
    '''Anchor fragments for every heading, de-duplicated in document order.'''
    seen = {}
    result = []
    for heading in headings:
        base = slugify(heading)
        count = seen.get(base, 0)
        seen[base] = count + 1
        result.append(base if count == 0 else f'{base}-{count}')
    return result


def render_toc(headings):
    '''Render the bullet list, indented relative to the shallowest heading.'''
    if not headings:
        return ''
    base = min(heading.level for heading in headings)
    lines = []
    for heading, anchor in zip(headings, anchors(headings)):
        indent = '  ' * (heading.level - base)
        lines.append(f'{indent}- [{heading.text}](#{anchor})')
    return '\n'.join(lines)
