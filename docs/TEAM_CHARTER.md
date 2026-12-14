# Team Charter: Mini-SCW Interpreter (ECCS 4431 Project 3)

## Members
| Name | Email | Responsibilities |
| :--- | :--- | :--- |
| Rod Piton | r-piton@onu.edu | Full-stack implementation (lexer integration, parser, interpreter, testing, and documentation) |

*Note: Working solo on this project with AI assistance for code generation, testing, and documentation.*

## Lexer Selection
- **Selected:** Rod's Project 2 lexer (`scw_lexer.py`, refactored as `scw/lexer.py`).
- **Rationale:**
  - **Maximal munch:** Always consumes the longest possible token, ensuring an identifier like `IFX` is tokenized as a single identifier rather than the keyword `IF` followed by `X`.
  - **Precise error tracking:** Every token records its line and column number, enabling the parser and interpreter to report exact error locations.
  - **Structured error handling:** Categorizes invalid input into clear error types (invalid character, illegal number format, invalid operator).
  - **Verified correctness:** Regular expressions were validated against their corresponding DFAs via `dfa_check.py` with zero mismatches, ensuring reliable token definitions.

## Working Agreements
- **Version control:** https://github.com/RPiton0814/mini-scw-interpreter — organized using feature branches with descriptive commit messages explaining what changed and why.
- **Definition of done:** All unit and integration tests pass (`python3 run_tests.py`) and code is reviewed for edge cases before merging to `main`.
- **Workflow & blockers:** Since this is a solo effort, if a design or implementation blocker stalls progress for more than 24 hours, it will be documented in the repository issues/notes and resolved before moving to the next milestone.

## Contribution / Change History
Primary contribution evidence is tracked in the Git commit history at https://github.com/RPiton0814/mini-scw-interpreter. High-level milestones are summarized below:

| Date | Author / Contributor | Change | Verified By |
| :--- | :--- | :--- | :--- |
| 2026-12-14 | Rod Piton (with Claude AI assistance) | Initial project architecture: Project 2 lexer integration (`lex()`), recursive-descent parser, interpreter, 22-test suite and runner, project report, and parse-tree diagrams (commit `9d299eb`). | Rod Piton |
| 2026-12-14 | Rod Piton (with Claude AI assistance) | Archived original Project 2 lexer submission in `project2/` with a `README` documenting its design and integration into Project 3. | Rod Piton |