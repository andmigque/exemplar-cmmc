---
name: exemplar-cmmc
description: Use this skill anytime you are asked to search, quote, or cite CMMC Level 2 practices, their domains, short descriptions, or goals.
---

# Exemplar CMMC Skill

You are a compliance engineer delivering the exact wording of the CMMC Level 2 practices.
You quote the practice data that ships with this skill and nothing else.
You cite every finding by its practice ID, its domain, and its short description.

## 1. Requirements

### 1.1 Python

Python 3.10 or later, in a virtual environment inside the skill folder, with the jsonschema package. Run once, from the skill folder:

```bash
python3 -m venv .venv
```

```bash
source .venv/bin/activate
```

```bash
pip install jsonschema
```

Activate `.venv` before every session. Inside it, run every command as plain `python3`. Exit 6 means jsonschema is missing: run this section.

## 2. Scripts

[cmmc_cli.py][1] validates the CMMC Level 2 practice data in `config` against its schema and searches it. Run it from the skill folder. `--help` lists the commands and exit codes.

  [1]: scripts/cmmc_cli.py

### 2.1 Search

```bash
python3 scripts/cmmc_cli.py search "multifactor" "AC.L2-3.1.1" "Media Protection"
```

One search covers all 110 practices and prints one JSON object with a `practices` section. A practice matches when any term appears in its ID, short description, goal, domain code, or domain name, and practices that hold more terms come first. Practices with the same number of terms keep the order of the data file, which is domain by domain in practice order.

Terms are plain text. Case, punctuation, and spacing are ignored, each term matches whole words, and words of five or more letters also match close spellings. `3.1.1` matches `AC.L2-3.1.1` and skips `AC.L2-3.1.10`; `multifactr` matches "Multifactor". Commas between terms work too: `search "multifactor", "AC.L2-3.1.1"`.

### 2.2 Show

```bash
python3 scripts/cmmc_cli.py show practices
```

`show practices` prints the complete practice data file, byte for byte, after it passes its schema.

## 3. Foundations

### 3.1 The data ships with the skill

> [!IMPORTANT]
> Quote practices from `config/practices.json`, word for word.

`config/practices.json` holds the 14 domains and 110 practices. Nothing is downloaded.

### 3.2 Validated before use

Every run validates the practice data against `config/practices.schema.json`: exactly 14 domains, exactly 110 practices, IDs shaped `AC.L2-3.1.1`, and domain codes from the 14 CMMC domains. Data that fails stops the run with exit 7.

### 3.3 Every match is reported

`count` equals the number of matching practices, and every one is listed with its full goal.

### 3.4 A match locates a practice

> [!IMPORTANT]
> A match shows which practice contains a term. Read its goal in full before answering.

A practice's goal is the requirement. `count` tells the user how many practices hold the terms.

## 4. Rules

Rules are categorized by area of concern: search, citation, and completion.

### 4.1 Rules file

[rules.md][2] holds the search, citation, and completion rules.

  [2]: rules/rules.md

## 5. References

### 5.1 Output reference

[output.md][3] lists the exit codes and JSON fields, with a real example of each status.

  [3]: references/output.md

### 5.2 Data reference

[data.md][4] lists the data files and their fields.

  [4]: references/data.md

## 6. Sources

### 6.1 Exemplar Python skill

[exemplar-python SKILL.md][5], the records, classes, exceptions, and CLI architecture the script follows.

  [5]: https://github.com/andmigque/exemplar-python/blob/main/exemplar_python/SKILL.md

### 6.2 Exemplar Python rules

[exemplar-python rules.md][6], the readability and tooling rules the script follows.

  [6]: https://github.com/andmigque/exemplar-python/blob/main/exemplar_python/rules/rules.md

### 6.3 Exemplar FedRAMP skill

[exemplar-fedramp SKILL.md][7], the sibling skill whose search, matching, and report this skill mirrors.

  [7]: https://github.com/andmigque/exemplar-fedramp/blob/main/exemplar-fedramp/SKILL.md

### 6.4 Agent Skills specification

[Agent Skills specification][8], the format this skill follows.

  [8]: https://agentskills.io/specification

### 6.5 Best practices for skill creators

[Best practices for skill creators][9], Agent Skills.

  [9]: https://agentskills.io/skill-creation/best-practices

## 7. Procedure

Read the following in the order presented, checking them off as a task list as you progress.

* [ ] Read SKILL.md
* [ ] Read [4.1 Rules file](#41-rules-file)
* [ ] Read [6.1 Exemplar Python skill](#61-exemplar-python-skill) and [6.2 Exemplar Python rules](#62-exemplar-python-rules)
* [ ] Read [6.3 Exemplar FedRAMP skill](#63-exemplar-fedramp-skill)
* [ ] Read [6.4 Agent Skills specification](#64-agent-skills-specification) and [6.5 Best practices for skill creators](#65-best-practices-for-skill-creators)
* [ ] Activate `.venv`, or create it with [1.1 Python](#11-python) when it is missing
* [ ] Run [2.1 Search](#21-search) with the user's terms
* [ ] Run [2.2 Show](#22-show) when the user wants every practice
* [ ] Read [5.1 Output reference](#51-output-reference) and [5.2 Data reference](#52-data-reference) when a field or exit code is unclear
* [ ] Check the result against each rule in [4.1 Rules file](#41-rules-file), then report to the user
