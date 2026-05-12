'''Tiny SQLite ledger that remembers the last refresh of each file.'''

import hashlib
import sqlite3

SCHEMA = '''
CREATE TABLE IF NOT EXISTS refreshes (
    path TEXT PRIMARY KEY,
    digest TEXT NOT NULL,
    headings INTEGER NOT NULL,
    refreshed_at TEXT NOT NULL DEFAULT (datetime('now'))
)
'''


def connect(db_path):
    '''Open the ledger, creating the table on first use.'''
    conn = sqlite3.connect(str(db_path))
    conn.row_factory = sqlite3.Row
    conn.executescript(SCHEMA)
    return conn


def digest(text):
    '''Stable fingerprint of the refreshed page text.'''
    return hashlib.sha256(text.encode('utf-8')).hexdigest()


def record(conn, path, text, headings):
    '''Insert or update the ledger row for one file.'''
    conn.execute(
        'INSERT INTO refreshes (path, digest, headings, refreshed_at)'
        ' VALUES (?, ?, ?, datetime(\'now\'))'
        ' ON CONFLICT(path) DO UPDATE SET'
        ' digest = excluded.digest,'
        ' headings = excluded.headings,'
        ' refreshed_at = excluded.refreshed_at',
        (str(path), digest(text), headings),
    )
    conn.commit()


def last_seen(conn, path):
    '''Return the stored row for a file, or None when it was never seen.'''
    row = conn.execute(
        'SELECT path, digest, headings, refreshed_at FROM refreshes WHERE path = ?',
        (str(path),),
    ).fetchone()
    return dict(row) if row is not None else None
