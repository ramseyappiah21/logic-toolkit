"""Lexer for propositional logic expressions."""

from __future__ import annotations

from dataclasses import dataclass
from enum import Enum, auto


class TokenType(Enum):
    VAR = auto()
    NOT = auto()
    AND = auto()
    OR = auto()
    XOR = auto()
    IMPLIES = auto()
    IFF = auto()
    LPAREN = auto()
    RPAREN = auto()
    EOF = auto()


@dataclass(frozen=True)
class Token:
    type: TokenType
    value: str
    position: int


# Multi-character operators checked before single characters.
_MULTI_OPS: list[tuple[str, TokenType]] = [
    ("<->", TokenType.IFF),
    ("<=>", TokenType.IFF),
    ("↔", TokenType.IFF),
    ("⇔", TokenType.IFF),
    ("->", TokenType.IMPLIES),
    ("=>", TokenType.IMPLIES),
    ("→", TokenType.IMPLIES),
    ("⇒", TokenType.IMPLIES),
    ("xor", TokenType.XOR),
    ("XOR", TokenType.XOR),
    ("and", TokenType.AND),
    ("AND", TokenType.AND),
    ("or", TokenType.OR),
    ("OR", TokenType.OR),
    ("not", TokenType.NOT),
    ("NOT", TokenType.NOT),
]

_SINGLE_OPS: dict[str, TokenType] = {
    "¬": TokenType.NOT,
    "~": TokenType.NOT,
    "!": TokenType.NOT,
    "∧": TokenType.AND,
    "&": TokenType.AND,
    "∨": TokenType.OR,
    "|": TokenType.OR,
    "⊕": TokenType.XOR,
    "^": TokenType.XOR,
    "(": TokenType.LPAREN,
    ")": TokenType.RPAREN,
}


class LexerError(Exception):
    """Raised when the lexer cannot tokenise input."""

    def __init__(self, message: str, position: int) -> None:
        super().__init__(message)
        self.position = position
        self.message = message


class Lexer:
    """Convert a propositional formula string into a token stream."""

    def __init__(self, text: str) -> None:
        self.text = text
        self.pos = 0
        self.length = len(text)

    def tokenize(self) -> list[Token]:
        tokens: list[Token] = []
        while self.pos < self.length:
            self._skip_whitespace()
            if self.pos >= self.length:
                break
            token = self._next_token()
            tokens.append(token)
        tokens.append(Token(TokenType.EOF, "", self.pos))
        return tokens

    def _skip_whitespace(self) -> None:
        while self.pos < self.length and self.text[self.pos].isspace():
            self.pos += 1

    def _next_token(self) -> Token:
        start = self.pos
        # Multi-character operators / keywords
        for lexeme, ttype in _MULTI_OPS:
            end = start + len(lexeme)
            if self.text.startswith(lexeme, start):
                # Word keywords must be bounded (not part of a longer identifier)
                if lexeme.isalpha():
                    if end < self.length and (self.text[end].isalnum() or self.text[end] == "_"):
                        continue
                self.pos = end
                return Token(ttype, lexeme, start)

        ch = self.text[start]

        # Single-character operators
        if ch in _SINGLE_OPS:
            self.pos += 1
            return Token(_SINGLE_OPS[ch], ch, start)

        # Variable: letter followed by letters/digits/underscore
        if ch.isalpha() or ch == "_":
            self.pos += 1
            while self.pos < self.length and (
                self.text[self.pos].isalnum() or self.text[self.pos] == "_"
            ):
                self.pos += 1
            name = self.text[start : self.pos]
            return Token(TokenType.VAR, name, start)

        raise LexerError(
            f"Unexpected character '{ch}'. Expected a variable, operator, or parenthesis.",
            start,
        )
