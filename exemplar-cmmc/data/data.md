# Data

## 1. Files

| File | Holds |
|---|---|
| `data/practices.json` | The 14 domains and 110 practices |
| `schema/practices.schema.json` | The JSON Schema (Draft 2020-12) every run validates against |

Both ship with the skill. Nothing is downloaded.

## 2. Fields

### 2.1 info

| Field | Value |
|---|---|
| `title` | `CMMC Level 2 Practices` |
| `level` | `2` |

### 2.2 domains

| Field | Value |
|---|---|
| `code` | The two-letter domain code, such as `AC` |
| `name` | The domain name, such as `Access Control` |

### 2.3 practices

| Field | Value |
|---|---|
| `id` | The practice ID: domain code, level, and requirement number, such as `AC.L2-3.1.1` |
| `domain` | The domain code the ID starts with |
| `domain_name` | That domain's name |
| `short_description` | The practice's short name |
| `goal` | The wording stored in this bundle. See [citation and scope](../SKILL.md#44-citation-and-scope) before quoting it. |

## 3. Counts

| Domain | Practices |
|---|---|
| AC Access Control | 22 |
| AT Awareness and Training | 3 |
| AU Audit and Accountability | 9 |
| CA Security Assessment | 4 |
| CM Configuration Management | 9 |
| IA Identification and Authentication | 11 |
| IR Incident Response | 3 |
| MA Maintenance | 6 |
| MP Media Protection | 9 |
| PE Physical Protection | 6 |
| PS Personnel Security | 2 |
| RA Risk Assessment | 3 |
| SC System and Communications Protection | 16 |
| SI System and Information Integrity | 7 |
| Total | 110 |

## 4. Searched fields

`id`, `short_description`, `goal`, `domain`, and `domain_name`. `fields` in each match names the ones a term hit.
