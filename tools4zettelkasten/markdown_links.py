"""Locate editable Markdown destinations without re-rendering a note."""

import re
from dataclasses import dataclass
from itertools import accumulate
from urllib.parse import quote, unquote

from markdown_it import MarkdownIt
from markdown_it.rules_block import reference
from markdown_it.rules_inline import link


def note_id(name):
    """Match a whole nine-digit hex ID at the end of a note name."""
    match = re.search(r'(?<![0-9a-f])([0-9a-f]{9})(?:\.md)?\Z', name, re.I)
    return match[1].lower() if match else None


@dataclass(frozen=True)
class Destination:
    label: str
    filename: str
    offset: int
    original: str
    name_start: int
    name_end: int
    shared_image: bool

    def with_filename(self, filename):
        return (self.original[:self.name_start] + quote(filename)
                + self.original[self.name_end:])


def _positioned_link(state, silent):
    """Let CommonMark recognize the link, then record its source span."""
    start, before = state.pos, len(state.tokens)
    if not link(state, silent):
        return False
    if not silent:
        token = next(t for t in state.tokens[before:] if t.type == 'link_open')
        end = state.md.helpers.parseLinkLabel(state, start, True)
        token.meta['label_text'] = state.src[start + 1:end]
        if 'label' not in token.meta:
            pos = end + 2
            while state.src[pos] in ' \t\n':
                pos += 1
            dest = state.md.helpers.parseLinkDestination(
                state.src, pos, state.posMax)
            angle = state.src[pos] == '<'
            token.meta['span'] = (start, state.pos, pos + angle, dest.pos - angle)
    return True


def _reference(state, start_line, end_line, silent):
    # CommonMark has no footnotes and reads "[^1]: [label](note.md)" as a
    # reference definition, which would hide the link inside it.
    pos = state.bMarks[start_line] + state.tShift[start_line]
    if re.match(r'\[\^[^\]\n]+\]:[ \t]*\[', state.src[pos:state.eMarks[start_line]]):
        return False
    return reference(state, start_line, end_line, silent)


def _wiki(state, silent):
    # Run after CommonMark links so [[1]](url) remains a citation.
    if not state.src.startswith('[[', state.pos):
        return False
    end = state.src.find(']]', state.pos + 2, state.posMax)
    if end < 0:
        return False
    if not silent:
        state.push('wiki', '', 0).content = state.src[state.pos:end + 2]
    state.pos = end + 2
    return True


def _source_offset(block, pos, lines, offsets):
    # The inline parser sees the text without list and blockquote prefixes.
    row = block.content.count('\n', 0, pos)
    col = pos - block.content.rfind('\n', 0, pos) - 1
    line = block.map[0] + row
    # A tab used for list indentation can leave spaces in the parser's
    # input. Match the body, then count from the same place on both lines.
    parsed = block.content.split('\n')[row]
    body = parsed.lstrip(' \t')
    prefix = lines[line].replace('\0', '\ufffd').index(body)
    return offsets[line] + prefix + col - (len(parsed) - len(body))


def _references(parser, blocks, text, offsets):
    """Locate first definitions and flag any used by images."""
    images = {t.meta['label'] for b in blocks for t in b.children or []
              if t.type == 'image' and 'label' in t.meta}
    spans = {}
    for block in blocks:
        if block.type != 'definition':
            continue
        key = block.meta['id']
        if key in spans:
            continue
        start, end = (offsets[i] for i in block.map)
        end = min(end, len(text))
        marker = '[' + block.meta['label'] + ']:'
        label = text.find(marker, start, end)
        if label == -1:
            continue
        pos = label + len(marker)
        while pos < end and text[pos].isspace():
            pos += 1
        dest = parser.helpers.parseLinkDestination(text, pos, end)
        if dest.ok:
            angle = text[pos] == '<'
            spans[key] = (label, dest.pos, pos + angle, dest.pos - angle)
    return spans, images


def destinations(text, on_wiki=None):
    """Yield only local note links, with offsets in the original text."""
    parser = MarkdownIt('commonmark', {'store_labels': True,
                                        'inline_definitions': True})
    parser.block.ruler.at('reference', _reference)
    parser.inline.ruler.at('link', _positioned_link)
    parser.inline.ruler.after('link', 'wiki', _wiki)
    lines = text.split('\n')
    offsets = list(accumulate((len(s) + 1 for s in lines), initial=0))
    blocks = parser.parse(text)
    references, images = _references(parser, blocks, text, offsets)
    for block in blocks:
        if block.type != 'inline':
            continue
        for token in block.children:
            if token.type == 'wiki' and on_wiki:
                on_wiki(token.content)
            if 'span' in token.meta:
                start, end, left, right = (
                    _source_offset(block, pos, lines, offsets)
                    for pos in token.meta['span'])
            elif token.type == 'link_open' and token.meta.get('label') in references:
                start, end, left, right = references[token.meta['label']]
            else:
                continue
            # Markdown escapes can hide a URL scheme in the source.
            href = token.attrGet('href')
            if href.startswith('/') or re.match(r'^[a-zA-Z][\w+.-]*:', href):
                continue
            path = re.split(r'[?#]', text[left:right], 1)[0]
            name_start = left + path.rfind('/') + 1
            name_end = left + len(path)
            name = unquote(text[name_start:name_end])
            if not name.lower().endswith('.md') and not note_id(name):
                continue
            yield Destination(token.meta['label_text'], name, start,
                              text[start:end], name_start - start,
                              name_end - start, token.meta.get('label') in images)
