import tempfile
import unittest
from pathlib import Path

from mdtoc import cli, store, toc

SAMPLE = '''# Notes

<!-- toc -->
<!-- /toc -->

## Setup

text

## Usage

more text
'''


class TocTest(unittest.TestCase):
    def test_parse_headings(self):
        headings = toc.parse_headings(SAMPLE)
        self.assertEqual([h.text for h in headings], ['Notes', 'Setup', 'Usage'])

    def test_render_uses_relative_indent(self):
        rendered = toc.render_toc(toc.parse_headings(SAMPLE))
        self.assertIn('- [Notes](#notes)', rendered)
        self.assertIn('  - [Setup](#setup)', rendered)

    def test_refresh_fills_markers(self):
        updated = toc.refresh(SAMPLE)
        self.assertIn('- [Usage](#usage)', updated)
        self.assertTrue(updated.startswith('# Notes'))

    def test_refresh_requires_markers(self):
        with self.assertRaises(ValueError):
            toc.refresh('# Notes\n')

    def test_duplicate_headings_get_suffixes(self):
        text = '## Same\n\n## Same\n'
        self.assertEqual(toc.anchors(toc.parse_headings(text)), ['same', 'same-1'])


class FenceTest(unittest.TestCase):
    def test_headings_inside_fences_are_skipped(self):
        text = '# Top\n\n```markdown\n## Not a heading\n```\n\n## Real\n'
        self.assertEqual([h.text for h in toc.parse_headings(text)], ['Top', 'Real'])

    def test_unclosed_fence_hides_the_rest(self):
        text = '# Top\n\n~~~\n## Hidden\n'
        self.assertEqual([h.text for h in toc.parse_headings(text)], ['Top'])


class StoreTest(unittest.TestCase):
    def test_record_and_read_back(self):
        with tempfile.TemporaryDirectory() as tmp:
            conn = store.connect(Path(tmp) / 'ledger.sqlite3')
            store.record(conn, Path('README.md'), 'text', 3)
            row = store.last_seen(conn, Path('README.md'))
            self.assertEqual(row['headings'], 3)
            self.assertIsNone(store.last_seen(conn, Path('missing.md')))
            conn.close()


class CliTest(unittest.TestCase):
    def test_check_flags_stale_file(self):
        with tempfile.TemporaryDirectory() as tmp:
            page = Path(tmp) / 'README.md'
            page.write_text(SAMPLE, encoding='utf-8')
            code = cli.main([str(page), '--check', '--db', str(Path(tmp) / 'l.db')])
            self.assertEqual(code, 1)

    def test_write_then_check_is_clean(self):
        with tempfile.TemporaryDirectory() as tmp:
            page = Path(tmp) / 'README.md'
            page.write_text(SAMPLE, encoding='utf-8')
            db = str(Path(tmp) / 'l.db')
            self.assertEqual(cli.main([str(page), '--db', db]), 0)
            self.assertEqual(cli.main([str(page), '--check', '--db', db]), 0)

    def test_missing_file_exits_two(self):
        with tempfile.TemporaryDirectory() as tmp:
            code = cli.main([str(Path(tmp) / 'nope.md'), '--db', str(Path(tmp) / 'l.db')])
            self.assertEqual(code, 2)


if __name__ == '__main__':
    unittest.main()
