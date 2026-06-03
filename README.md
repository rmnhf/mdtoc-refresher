# mdtoc-refresher

Keeps the table of contents in a Markdown file in sync with its headings. Add
two marker comments where the list should live, run the command, and everything
between the markers is rebuilt. It is a small learning project: standard library
only, one sqlite file, no surprises.

## Quick start

```console
$ python -m mdtoc README.md --check
README.md: 14 headings, toc is stale
$ python -m mdtoc README.md
README.md: 14 headings, toc refreshed
```

`--check` never writes. It exits with status 1 when a file would change, which
is handy in a pre-commit hook or a CI step.

## Markers

Place the pair anywhere in the document, most often under the title:

```markdown
<!-- toc -->
<!-- /toc -->
```

If a file is missing one of the markers, the tool reports it and exits with
status 2 instead of guessing where the list belongs.

## How it works

1. Read the file and walk it line by line.
2. Skip anything inside ``` or ~~~ fences, so example headings stay out.
3. Collect `#` through `######` headings and build GitHub style anchors
   (lowercase, spaces to hyphens, repeats get `-1`, `-2` suffixes).
4. Indent each entry relative to the shallowest heading in the file.
5. Splice the rendered list between the markers and write the file back.

## Options

| Flag | Default | Meaning |
| --- | --- | --- |
| `files` | required | one or more Markdown paths |
| `--check` | off | report stale files, exit 1, write nothing |
| `--db PATH` | `.mdtoc.sqlite3` | sqlite ledger location |
| `--quiet` | off | print only files that need work |

Exit codes: `0` everything current, `1` stale file found in check mode, `2` bad
input such as a missing file or a missing marker.

## The sqlite ledger

Every run stores the file path, a sha256 of the refreshed text, the heading
count and a timestamp in one table. Nothing depends on it for correctness; it
just makes it easy to see when a page was last touched:

```console
$ sqlite3 .mdtoc.sqlite3 "select path, headings, refreshed_at from refreshes"
README.md|14|2025-03-02 09:14:07
```

## Project layout

```
mdtoc/toc.py     heading parsing, anchors, splicing
mdtoc/store.py   sqlite ledger helpers
mdtoc/cli.py     argument parsing and exit codes
tests/           unittest suite
```

## Development

```console
$ python -m unittest discover -s tests -t . -v
```

Only the standard library is used, so there is nothing to install.

## Limitations

Setext headings (`===` underlines) are not recognised, and HTML headings are
ignored on purpose. The tool rewrites only the marker block, so manual edits
elsewhere survive.

## License

MIT. See LICENSE.
