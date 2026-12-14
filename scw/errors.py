"""Error categories for the Mini-SCW pipeline.

Each pipeline stage raises its own error type, so a message always says which
stage rejected the program:
    LexicalError   (scw.lexer)        - a character sequence is not a token
    SCWSyntaxError (scw.parser)       - tokens are valid but do not fit the CFG
    SCWRuntimeError (scw.interpreter) - the program parses but cannot run
                                        (undeclared variable, redeclaration,
                                        division by zero, ...)
    StepLimitExceeded                 - the optional safety limit was reached
"""

from .lexer import LexicalError  # noqa: F401  (re-exported)


class SCWSyntaxError(Exception):
    def __init__(self, message, line, col):
        self.line, self.col = line, col
        super().__init__(f"line {line}, col {col}: {message}")


class SCWRuntimeError(Exception):
    def __init__(self, message, line, col):
        self.line, self.col = line, col
        super().__init__(f"line {line}, col {col}: {message}")


class StepLimitExceeded(Exception):
    def __init__(self, limit, line, col):
        self.line, self.col = line, col
        super().__init__(
            f"line {line}, col {col}: execution stopped after {limit} steps "
            f"(safety limit, NOT a proof that the program never halts; "
            f"raise it with --max-steps N or disable it with --max-steps 0)")
