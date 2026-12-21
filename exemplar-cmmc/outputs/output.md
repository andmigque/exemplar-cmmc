# Output

## 1. Exit codes

| Exit | `status` | Meaning |
|------|----------|---------|
| 0 | `ok` | Searched or shown |
| 2 | — | Invalid arguments, or no search term; usage on standard error, no JSON |
| 5 | `failed` | The practice data or schema is missing or unreadable |
| 6 | `failed` | jsonschema is not installed; run SKILL.md section 1.5 |
| 7 | `invalid` | The practice data fails validation; nothing quoted |

Failures with exit codes 5, 6 and 7 include an `error` field and write the message to standard error. Exit 2 writes usage information to standard error only. On success, `show` returns the original data file.

## 2. Fields

### 2.1 Info

`info` holds the `title` and `level` of the practice data.

### 2.2 Practices

`terms` lists each distinct search term in input order. Search ignores terms with no words and keeps the first spelling when case, punctuation or spacing differs. For example, `search "AC.L2-3.1.1" "ac l2 3 1 1" "..."` scores and reports only `AC.L2-3.1.1`. If no term contains a letter or number, the command exits 2 and writes usage to standard error only. JSON escapes preserve Unicode text on consoles with limited character sets.

`practices.count` is the number of matching practices. Each match in `practices.matches` holds:

- `id`: the practice ID, such as `AC.L2-3.1.1`.
- `domain`, `domain_name`: the domain code and name, such as `AC` and `Access Control`.
- `short_description`: the practice title.
- `goal`: the practice requirement, word for word.
- `terms`: the terms found in the practice.
- `fields`: the searched fields the terms hit, in the order `id`, `short_description`, `goal`, `domain`, `domain_name`.

Practices that hold more terms come first; ties keep the order of the data file. [data.md](../data/data.md) gives the source of each field.

### 2.3 Order

Fields appear as the run reaches them. A run that stops early carries everything read before it stopped, so `invalid` and `failed` reports have no `info`.

## 3. Examples

Examples use the Linux interpreter path. On Windows, use the interpreter shown in [Quick Start](../SKILL.md#22-windows).

Every value is from a real run; paths are shortened to the skill folder.

### 3.1 ok (search)

```bash
.venv/bin/python scripts/cmmc_cli.py search "multifactor", "AC.L2-3.1.1"
```

```json
{
  "status": "ok",
  "command": "search",
  "info": {
    "title": "CMMC Level 2 Practices",
    "level": 2
  },
  "terms": [
    "multifactor",
    "AC.L2-3.1.1"
  ],
  "practices": {
    "count": 3,
    "matches": [
      {
        "id": "AC.L2-3.1.1",
        "domain": "AC",
        "domain_name": "Access Control",
        "short_description": "Authorized Access Control",
        "goal": "Limit information system access to authorized users, processes acting on behalf of authorized users, or devices (including other information systems).",
        "terms": [
          "AC.L2-3.1.1"
        ],
        "fields": [
          "id"
        ]
      },
      {
        "id": "IA.L2-3.5.3",
        "domain": "IA",
        "domain_name": "Identification and Authentication",
        "short_description": "Multifactor Authentication",
        "goal": "Use multifactor authentication for local and network access to privileged accounts and for network access to non-privileged accounts.",
        "terms": [
          "multifactor"
        ],
        "fields": [
          "short_description",
          "goal"
        ]
      },
      {
        "id": "MA.L2-3.7.5",
        "domain": "MA",
        "domain_name": "Maintenance",
        "short_description": "Nonlocal Maintenance",
        "goal": "Require multifactor authentication to establish nonlocal maintenance sessions via external network connections and terminate such connections when nonlocal maintenance is complete.",
        "terms": [
          "multifactor"
        ],
        "fields": [
          "goal"
        ]
      }
    ]
  }
}
```

### 3.2 ok (search for a number)

```bash
.venv/bin/python scripts/cmmc_cli.py search "3.1.1"
```

`practices` holds one match, `AC.L2-3.1.1`, with `fields` `["id"]`. `AC.L2-3.1.10` through `AC.L2-3.1.19` are skipped, because terms match whole words.

### 3.3 usage

```bash
.venv/bin/python scripts/cmmc_cli.py search ","
```

Exit 2, standard error only:

```text
usage: cmmc_cli.py [-h] {search,show} ...
cmmc_cli.py: error: search needs at least one term
```

### 3.4 failed

```json
{
  "status": "failed",
  "command": "search",
  "error": "Cannot read data/practices.json: [Errno 2] No such file or directory: 'data/practices.json'"
}
```

### 3.5 invalid

From a data file with its first ID changed to `AC-3.1.1` and its last practice removed:

```json
{
  "status": "invalid",
  "command": "search",
  "error": "practices.json has 2 schema violations: practices: fails minItems 110; practices.0.id: 'AC-3.1.1' does not match '^[A-Z]{2}\\\\.L2-3\\\\.[0-9]{1,2}\\\\.[0-9]{1,2}$'"
}
```

### 3.6 missing dependency

```json
{
  "status": "failed",
  "command": "search",
  "error": "Cannot load jsonschema (No module named 'jsonschema'). Follow SKILL.md section 1.5."
}
```
