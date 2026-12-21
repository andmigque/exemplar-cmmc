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

#### 3.2.2 On exit 5, report the error. A file is missing or unreadable, or the schema definition is invalid.

#### 3.2.3 On exit 6, run SKILL.md section 1.5, rerun the tests and retry after they pass.
