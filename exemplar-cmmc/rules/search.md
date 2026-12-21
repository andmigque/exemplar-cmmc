# Rules

## 1. Search

### 1.1 Read-only

#### 1.1.1 Search and show read `data/practices.json` and `schema/practices.schema.json` and write nothing.

#### 1.1.2 Change the practice data only when the user asks, and validate it against the schema after the change.

### 1.2 Validation

#### 1.2.1 Validate the practice data against its schema before every search and show.

#### 1.2.2 On exit 7, report the violations to the user and quote nothing from the data.

### 1.3 Every match

#### 1.3.1 `count` equals the number of matching practices, and every match is listed.

### 1.4 Matching terms

#### 1.4.1 Build the vocabulary

Apply Python `str.casefold()` to each query term and each searchable field. Replace every run of punctuation, underscores or whitespace with one space. The vocabulary is the sorted set of resulting words across all IDs, short descriptions, goals, domain codes and domain names.

#### 1.4.2 Match whole words

Always accept the original normalized word. For a query word of at least five characters, also accept the words returned by `difflib.get_close_matches(word, vocabulary, n=10, cutoff=0.85)`. For example, `multifactr` matches “multifactor” and `protect` excludes “protection”. A phrase must match consecutive words in one field.

#### 1.4.3 Rank the matches

Count each matching term once per practice, even when it occurs in several fields. List matching terms in query order and fields in [report order](../outputs/output.md#22-practices). Rank by descending term count. Preserve practice file order within each tie.

## 2. Citation

### 2.1 Practices

#### 2.1.1 Cite the practice ID, the domain name, and the short description of every finding.

#### 2.1.2 Quote the goal word for word from the report.

### 2.2 Scope

#### 2.2.1 Answer from the 110 Level 2 practices; the data holds nothing else.

#### 2.2.2 A match locates a practice; read its goal in full before answering.

## 3. Completion

### 3.1 Done

#### 3.1.1 The task is complete when the script exits 0 and the user has the count, and every practice that answers the question.

### 3.2 Failures

#### 3.2.1 On exit 2, correct the command: give at least one term, or `show practices`.

#### 3.2.2 On exit 5, give the user the error; the practice data or schema is missing or unreadable.

#### 3.2.3 On exit 6, run SKILL.md section 1.5, rerun the tests and retry after they pass.
