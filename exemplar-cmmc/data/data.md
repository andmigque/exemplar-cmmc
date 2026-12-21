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
| `goal` | The practice requirement, word for word |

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

### 3.1 Practice IDs

The schema lists the 110 IDs in the order printed on pages iii–vii of the U.S. Department of Defense [CMMC Assessment Guide Level 2, version 2.13, September 2024](https://dodcio.defense.gov/Portals/0/Documents/CMMC/AssessmentGuideL2v2.pdf). Each ID was checked against the heading on its listed page in this [archived copy](https://github.com/gamestuf/cairn-corpus/blob/90f6c823ad78589993398ac2053ac3cae324ed91/raw/public/dod-cio/cmmc-assessment-guide-l2/2.13/cmmc-guide/AssessmentGuideL2v2.pdf).

The schema checks each complete ID, including its domain and requirement number. The CLI also checks uniqueness and agreement with the domain fields. Together with the required count, these checks ensure that every listed ID appears once. This verification covers IDs only. See [the source note](../SKILL.md#84-practice-reference) before attributing titles or goals.

## 4. Searched fields

`id`, `short_description`, `goal`, `domain`, and `domain_name`. `fields` in each match names the ones a term hit.
