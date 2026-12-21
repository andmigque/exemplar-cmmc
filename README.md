<picture>
  <source type="image/svg+xml" srcset="exemplar-banner.svg">
  <img src="exemplar-banner.jpg" alt="Exemplar CMMC Level 2. Practice counts by domain are available in the data guide." width="100%">
</picture>

# Exemplar CMMC

Search **110 Level 2 practices** across [14 domains](exemplar-cmmc/data/data.md#3-counts) of the Cybersecurity Maturity Model Certification (CMMC) program. Use the [agent skill](exemplar-cmmc/SKILL.md) or the Python CLI to look up an ID, title, domain or phrase. After setup, both work offline.

> [!IMPORTANT]
> Cite the [bundled data](exemplar-cmmc/data/practices.json) when quoting a goal. The original bundle had [14 differences from the September 2024 Level 2 guide](https://github.com/andmigque/exemplar-cmmc/issues/4). Check the [data guide](exemplar-cmmc/data/data.md) for the revision you have and verify the applicable publication before attributing wording to it. A search result cannot establish compliance.

## Run your first search

Start at the repository root with **Python 3.12 or 3.13** and `venv` installed. Choose the commands for your platform and adjust the Python version to match your [installation](exemplar-cmmc/SKILL.md#1-prerequisites). Both examples install `jsonschema` in the skill’s virtual environment.

### Linux

```bash
cd exemplar-cmmc
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install jsonschema
python -m unittest
```

### Windows PowerShell

```powershell
cd exemplar-cmmc
py -3.13 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install jsonschema
python -m unittest
```

### Look up a practice

After the tests pass, stay in the skill folder with the environment active. Run this command on either platform.

```text
python scripts/cmmc_cli.py search 3.1.1
```

Expect one match, `AC.L2-3.1.1` (Authorized Access Control). The JSON report gives the count in `practices.count` and the results in `practices.matches`. Each match includes the domain, title, full goal, matched terms and fields.

## Find practices

| Command | Expected result |
| --- | --- |
| `python scripts/cmmc_cli.py search IA.L2-3.5.3` | One practice by ID |
| `python scripts/cmmc_cli.py search "Media Protection"` | Nine matches for the phrase |
| `python scripts/cmmc_cli.py search multifactr` | The typo still finds `IA.L2-3.5.3` and `MA.L2-3.7.5` |
| `python scripts/cmmc_cli.py search multifactor maintenance` | Seven matches, with `MA.L2-3.7.5` first |
| `python scripts/cmmc_cli.py show practices` | The original JSON document |

### Check why a practice matched

Search returns a practice if **any term** matches. Quote a phrase to keep its words together. Practices matching more terms come first. Ties keep the order of the data file.

For example, `search AT` returns ten practices because the word “at” also appears in other domains. Run `python scripts/cmmc_cli.py search "Awareness and Training"` to find the three practices in that domain. Check each result’s `domain` for the code and `fields` to see where the term matched.

Use each term once and include a letter or number in every term. In versions before the [search correction](https://github.com/andmigque/exemplar-cmmc/pull/16), repeating a term with different capitalization could change the order and punctuation alone could match all 110 practices.

### Verify a citation

For the `3.1.1` search, cite **AC.L2-3.1.1 — Access Control — Authorized Access Control**. Copy the full `goal` from the matching entry when quoting the bundle. Check the ID and wording against the applicable publication before using them in an assessment.

Both commands validate the bundle against its [schema](exemplar-cmmc/schema/practices.schema.json) and check domain consistency. A search with zero matches succeeds. If validation fails, stop before quoting a practice. See the [output guide](exemplar-cmmc/outputs/output.md#1-exit-codes) for exit codes and examples.

## Use the skill and evaluate results

Keep the entire [skill folder](exemplar-cmmc/) together. Follow the [lookup procedure](exemplar-cmmc/SKILL.md#61-cmmc-lookup) and [citation rules](exemplar-cmmc/rules/search.md#2-citation). For example, ask “Find `3.1.1`, report the count and quote the full goal from the bundle.”

The [evaluation cases](exemplar-cmmc/evals/evals.json) cover two lookup answers and one independent CLI implementation. Run the [developer evaluation](exemplar-cmmc/SKILL.md#7-evaluation) in a disposable copy.

## Project guidance

The project uses the [Exemplar Python](https://github.com/andmigque/exemplar-python) template. See the [repository specification](SPEC.md), [engineering rules](exemplar-cmmc/rules/rules.md) and [contribution policy](CONTRIBUTING.md).

Use public practice IDs or synthetic queries in [bug reports](https://github.com/andmigque/exemplar-cmmc/issues/new?template=bug_report.md). Follow the [security policy](SECURITY.md) for private reports.

## License

[GPL-3.0](LICENSE)
