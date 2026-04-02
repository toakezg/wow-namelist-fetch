# WoW Name Fetch

Small Python CLI for exporting plain-text World of Warcraft database names.

The tool is intentionally modular:

- `wow_names/sources/wowhead_source.py`
- `wow_names/sources/blizzard_source.py`
- `wow_names/sources/csv_source.py`

Each source returns `list[dict]` records with at least:

```json
{"id": 123, "name": "Example Name"}
```

## Status

This first pass proves the pipeline end to end with a working Wowhead scraper for:

- `spells`
- `npcs`
- `factions`

`zones` and `objects` are wired into the CLI and failure handling, but Wowhead currently serves those pages without the same embedded list payload in the initial HTML response. The tool will continue past those categories during `fetch-all` and report them at the end.

## Requirements

- Python 3.11+
- `requests`
- `beautifulsoup4`

## Install

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

## Usage

Fetch one category as plain text:

```bash
python main.py fetch --category spells --source wowhead --format txt
```

Fetch one category as JSON:

```bash
python main.py fetch --category zones --source blizzard --format json
```

Fetch all categories:

```bash
python main.py fetch-all --source wowhead --format txt
```

Useful flags:

- `--limit 25`
- `--raw-cache raw_cache`
- `--resume`
- `--output-dir output`
- `--log-level DEBUG`

## Output

Files are written to `./output/` by default:

- `zones.txt`
- `objects.txt`
- `npcs.txt`
- `factions.txt`
- `spells.txt`

For text output, each file contains one unique normalized name per line, sorted alphabetically.

For JSON output, each file contains objects shaped like:

```json
[
  {"id": 1, "name": "Example Name"}
]
```

## Notes

- Deduplication is case-insensitive.
- Blank names are ignored.
- Names are normalized with `normalize_name()`.
- Requests use a retry policy, polite user-agent, and small delay.
- Parsing seams and Wowhead-specific selectors live in `wow_names/sources/selectors.py`.

## CSV Source

The CSV adapter expects files like `data/spells.csv` with headers:

```csv
id,name
123,Arcane Missiles
```

## Blizzard Source

The Blizzard adapter is a stub in this first pass. It is included so the source interface is ready for OAuth-backed implementation later.
