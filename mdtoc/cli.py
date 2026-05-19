'''Command line entry point for the Markdown TOC refresher.'''

import argparse
import sys
from pathlib import Path

from . import store, toc

EXIT_OK = 0
EXIT_STALE = 1
EXIT_ERROR = 2


def build_parser():
    '''Describe the accepted flags once so tests can reuse them.'''
    parser = argparse.ArgumentParser(
        prog='mdtoc',
        description='Insert or refresh a Markdown table of contents between marker comments.',
    )
    parser.add_argument('files', nargs='+', type=Path, help='Markdown files to process')
    parser.add_argument('--check', action='store_true', help='report stale files and exit 1 instead of writing')
    parser.add_argument('--db', type=Path, default=None, help='sqlite ledger path (default: .mdtoc.sqlite3)')
    parser.add_argument('--quiet', action='store_true', help='only print files that need work')
    return parser


def process(path, conn, check, quiet):
    '''Refresh one file and return the exit code for it.'''
    text = path.read_text(encoding='utf-8')
    try:
        updated = toc.refresh(text)
    except ValueError as exc:
        print(f'{path}: {exc}', file=sys.stderr)
        return EXIT_ERROR
    headings = len(toc.parse_headings(text))
    changed = updated != text
    if changed and not check:
        path.write_text(updated, encoding='utf-8')
    store.record(conn, path, updated, headings)
    if changed:
        state = 'stale' if check else 'refreshed'
        print(f'{path}: {headings} headings, toc is {state}')
        return EXIT_STALE if check else EXIT_OK
    if not quiet:
        print(f'{path}: {headings} headings, toc is current')
    return EXIT_OK


def main(argv=None):
    '''Run the command and return a process exit code.'''
    args = build_parser().parse_args(argv)
    db_path = args.db or Path('.mdtoc.sqlite3')
    conn = store.connect(db_path)
    status = EXIT_OK
    try:
        for path in args.files:
            if not path.is_file():
                print(f'{path}: not a file', file=sys.stderr)
                return EXIT_ERROR
            status = max(status, process(path, conn, args.check, args.quiet))
    finally:
        conn.close()
    return status
