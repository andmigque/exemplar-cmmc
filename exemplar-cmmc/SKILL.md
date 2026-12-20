---
name: exemplar-cmmc
description: Search, quote and cite the bundled CMMC Level 2 practices by ID, domain, short description or wording. Use this skill for individual lookups and full practice listings.
compatibility: Requires Python 3.12 or 3.13 and jsonschema. Runs locally on Linux or Windows with the bundled data.
---

# Exemplar CMMC Skill

Use the bundled data to answer questions about CMMC Level 2 practices. Give the practice ID, domain name, short description and exact goal for each finding. A text match locates a practice. Read the full goal before drawing a conclusion.

## 1. Prerequisites

Start in the skill folder containing `SKILL.md` and `scripts/`. Follow the setup for your platform once, then install the dependency in [1.5](#15-python-dependency).

### 1.1 Debian 13

```bash
sudo apt install python3.13 python3.13-venv
```

```bash
python3.13 -m venv .venv
```

### 1.2 Ubuntu 24.04

```bash
sudo apt install python3.12 python3.12-venv
```

```bash
python3.12 -m venv .venv
```

### 1.3 Rocky Linux 9

```bash
sudo dnf install python3.12
```

```bash
python3.12 -m venv .venv
```

### 1.4 Windows

```powershell
winget install --id Python.Python.3.13 --exact
```

```powershell
py -3.13 -m venv .venv
```

### 1.5 Python dependency

The CLI requires `jsonschema`. Python’s standard library parses JSON but lacks a JSON Schema Draft 2020-12 validator. Under [SPEC 3.4.1](../SPEC.md#34-development), reuse this implementation to validate the bundled practice data. A missing validator produces exit 6.

Linux

```bash
.venv/bin/python -m pip install jsonschema
```

Windows PowerShell

```powershell
.venv\Scripts\python.exe -m pip install jsonschema
```

## 2. Quick Start

Activate the environment at the start of each session. Run the tests first. If a test fails, stop and report the failure. After the tests pass, choose either search or display. No host audit or elevated privileges are required for either operation.

### 2.1 Linux

```bash
source .venv/bin/activate
.venv/bin/python -m unittest
```

Search by term or ID.

```bash
.venv/bin/python scripts/cmmc_cli.py search "multifactor" "AC.L2-3.1.1" "Media Protection"
```

Display all practices.

```bash
.venv/bin/python scripts/cmmc_cli.py show practices
```

### 2.2 Windows

```powershell
.venv\Scripts\Activate.ps1
.venv\Scripts\python.exe -m unittest
```

Search by term or ID.

```powershell
.venv\Scripts\python.exe scripts\cmmc_cli.py search "multifactor" "AC.L2-3.1.1" "Media Protection"
```

Display all practices.

```powershell
.venv\Scripts\python.exe scripts\cmmc_cli.py show practices
```

### 2.3 Search and display

Search matches any supplied term in the ID, short description, goal, domain code or domain name. Separate terms with spaces or commas. Quote a phrase to treat it as one term. Practices matching more terms appear first. Ties retain file order.

Matching ignores case, normalizes punctuation and spacing, and uses whole words. Words of five or more characters permit close spellings. For example, `3.1.1` matches `AC.L2-3.1.1` and excludes `AC.L2-3.1.10`. The query `multifactr` also matches “multifactor”.

A successful search returns one JSON report. A successful display returns the validated data file byte for byte.

## 3. Architecture

The [CLI implementation](scripts/cmmc_cli.py) keeps four roles in one file. Group related declarations together when changing it.

### 3.1 Records

Frozen dataclasses carry command arguments, document information, practice matches and the result count. Add fields to the corresponding record.

### 3.2 Classes

`PracticeData` loads JSON. `SchemaValidator` checks its structure and consistency. `TermMatcher` normalizes and matches terms. `PracticeSearch` collects and ranks results.

### 3.3 Exceptions

`DataError` reports unreadable or malformed documents. `SchemaError` reports invalid practice data. Both stop the command before any practice is quoted.

### 3.4 CLIs

`CommandLine` parses the arguments. The single entry point, `main()`, coordinates validation and output, writes diagnostics to standard error and returns an exit status.

## 4. Foundations

### 4.1 Never set None

Never assign `None`. See [engineering rule 1.7.1](rules/rules.md#171-never-assign-none).

### 4.2 Bundled data

The [practice file](data/practices.json) holds 14 domains and 110 practices. Searches use only this local file. Use [the data guide](data/data.md) to interpret its fields.

### 4.3 Validation

Both commands validate the data against the [schema](schema/practices.schema.json). They also check that domain codes and practice IDs are unique and that each ID, domain code and domain name agree. On exit 7, report the error and quote nothing.

### 4.4 Citation and scope

Keep the goal wording intact. The match count describes the returned practices. It says nothing about whether an organization satisfies them. For zero matches, report the search terms and the count.

## 5. Rules

### 5.1 Engineering rules

Apply the [readability and tooling rules](rules/rules.md) when editing the implementation.

### 5.2 Search rules

Follow the [search, citation and completion rules](rules/search.md). The [output guide](outputs/output.md) describes each exit code and report field.

## 6. Procedure

* [ ] Complete [prerequisites](#1-prerequisites) when needed.
* [ ] Review the [search rules](#52-search-rules).
* [ ] Activate the environment and run the tests for [Linux](#21-linux) or [Windows](#22-windows). Continue only on success.
* [ ] Use search for the requested terms or display for the complete document.
* [ ] Check the exit status. On failure, follow the [failure instructions](rules/search.md#32-failures) and the [validation rule](rules/search.md#12-validation).
* [ ] For a search, compare `practices.count` with the number of matches, read each goal and cite the relevant practices. For display, return the requested document.
* [ ] When changing code, read [Architecture](#3-architecture) and the [engineering rules](#51-engineering-rules), inspect the script, make the change and rerun tests.

## 7. Evaluation

Use the [evaluation cases](evals/evals.json) to assess a person or agent.

* [ ] Choose a case. Keep the expected result and assertions private.
* [ ] Start a fresh session with the skill, the case prompt and the files listed in the case. The evaluator runs the tests and provides access to the working CLI.
* [ ] Collect the response. Compare the IDs and quoted goals with the bundled data.
* [ ] Record PASS or FAIL for each assertion before starting another case.

## 8. Sources

### 8.1 Practice reference

The U.S. Department of Defense [CMMC Assessment Guide – Level 2, version 2.13](https://dodcio.defense.gov/Portals/0/Documents/CMMC/AssessmentGuideL2v2.pdf) is a reference for checking practice IDs and wording. The bundled file does not identify the edition originally used to compile it. Attribute quotations to the bundled data unless independently verified.

### 8.2 Engineering references

The [Exemplar Python skill](https://github.com/andmigque/exemplar-python/blob/main/exemplar-python/SKILL.md) and [engineering rules](https://github.com/andmigque/exemplar-python/blob/main/exemplar-python/rules/rules.md) define the implementation conventions. The [Exemplar FedRAMP skill](https://github.com/andmigque/exemplar-fedramp/blob/main/exemplar-fedramp/SKILL.md) provides the related search and reporting pattern.

### 8.3 Skill format

[Agent Skills specification](https://agentskills.io/specification) and [best practices for skill creators](https://agentskills.io/skill-creation/best-practices).
