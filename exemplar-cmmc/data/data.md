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

## 4. Searched fields

`id`, `short_description`, `goal`, `domain`, and `domain_name`. `fields` in each match names the ones a term hit.

## 5. Practice sources

The baseline for the 110 goals is the U.S. Department of Defense [CMMC Assessment Guide – Level 2, version 2.13](https://dodcio.defense.gov/Portals/0/Documents/CMMC/AssessmentGuideL2v2.pdf), September 2024. The [archived edition](https://github.com/gamestuf/cairn-corpus/blob/90f6c823ad78589993398ac2053ac3cae324ed91/raw/public/dod-cio/cmmc-assessment-guide-l2/2.13/cmmc-guide/AssessmentGuideL2v2.pdf) preserves the copy used for this comparison. The original bundle's source edition remains unknown. Check the applicable edition before citing a requirement in an assessment.

### 5.1 Printed pages

Find the ID prefix in the table. The final number in the ID selects the page, counting from one. For example, `MP.L2-3.8.3` is the third entry in the MP row, on printed page 161. Add eight for the PDF page number.

| ID prefix | Printed pages in practice order |
|---|---|
| AC.L2-3.1 | 14, 17, 19, 22, 24, 27, 29, 32, 34, 36, 38, 40, 43, 45, 47, 50, 52, 54, 56, 58, 61, 63 |
| AT.L2-3.2 | 65, 68, 70 |
| AU.L2-3.3 | 72, 75, 77, 79, 81, 83, 85, 87, 89 |
| CM.L2-3.4 | 91, 94, 96, 98, 100, 103, 105, 108, 110 |
| IA.L2-3.5 | 112, 114, 117, 120, 122, 124, 126, 128, 130, 132, 134 |
| IR.L2-3.6 | 136, 139, 142 |
| MA.L2-3.7 | 144, 146, 148, 150, 152, 155 |
| MP.L2-3.8 | 157, 159, 161, 163, 165, 167, 169, 171, 173 |
| PS.L2-3.9 | 175, 177 |
| PE.L2-3.10 | 180, 182, 184, 186, 188, 190 |
| RA.L2-3.11 | 192, 195, 198 |
| CA.L2-3.12 | 200, 203, 206, 208 |
| SC.L2-3.13 | 211, 214, 217, 219, 221, 223, 225, 227, 229, 231, 234, 236, 238, 240, 242, 244 |
| SI.L2-3.14 | 246, 249, 252, 254, 256, 258, 261 |

### 5.2 Transcription

Each `goal` reproduces the requirement between the practice heading and **Assessment Objectives**. Join wrapped lines with spaces and retain the wording and punctuation. For example, both `AC.L2-3.1.22` (page 63) and `MP.L2-3.8.3` (page 161) explicitly name CUI.

The `short_description` field uses the titles in the table of contents on pages iii–vii. It omits the separate `[CUI Data]` label and normalizes three titles for display.

| Practice | Printed title | Display title |
|---|---|---|
| MP.L2-3.8.7 | Removeable Media | Removable Media |
| RA.L2-3.11.1 | RIsk Assessments | Risk Assessments |
| CA.L2-3.12.2 | operational Plan of Action | Operational Plan of Action |
