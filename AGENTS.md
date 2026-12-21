# Exemplar CMMC

The [contribution policy](CONTRIBUTING.md) still applies. This repository does not currently accept contributions. These instructions cover work by the maintainer and agents acting on the maintainer’s behalf.

## 1. Commits

Use a review branch. Start the commit message with a complete, one-line description of the change and its target. If the reason or impact needs explanation, leave a blank line and add a short paragraph.

```text
Run the CMMC tests from the skill directory

Test discovery from the repository root misses the nested suite.
```

## 2. Pull requests

Put the whole title in the title field. Keep both headings from the [pull request template](.github/PULL_REQUEST_TEMPLATE.md) in order and replace each placeholder.

1. Under **Summary**, explain what changed and why. Include the commands, working directory, operating system, Python version and results. Report test counts and explain any failures, skips or unverified behavior.
2. Under **Related issues**, use `Closes #10` for a complete fix or `Refs #10` for related work. Write `None` when no issue applies.

The [workflow](.github/workflows/pull-request.yml) checks the title and sections when a pull request opens, changes, reopens or receives new commits. Review the accuracy of the test evidence and issue links before merging.

## 3. Verification

Follow the [skill setup](exemplar-cmmc/SKILL.md#1-prerequisites). With the environment active, start at the repository root.

```bash
python -m unittest discover -s .github/checks -v
cd exemplar-cmmc
python -m unittest -v
```

The first command tests the description checker. The last command runs the skill suite. The workflow runs that suite on Linux and Windows with Python 3.12 and 3.13. On both versions, zero discovered tests produces exit 5 and fails the job. Check the reported count before recording the result.
