"""Recursive-descent parser for propositional logic."""

from __future__ import annotations

from .ast_nodes import ASTNode, BinaryOp, Op, UnaryOp, Var
from .lexer import Lexer, LexerError, Token, TokenType


class ParseError(Exception):
    """Raised when the input formula is syntactically invalid."""

    def __init__(self, message: str, position: int = -1, suggestion: str = "") -> None:
        super().__init__(message)
        self.message = message
        self.position = position
        self.suggestion = suggestion


class Parser:
    """
    Recursive-descent parser.

    Grammar (lowest to highest precedence):
        formula  ::= iff
        iff      ::= implies (↔ implies)*
        implies  ::= or (→ or)*          # right-associative
        or       ::= xor (∨ xor)*
        xor      ::= and (⊕ and)*
        and      ::= unary (∧ unary)*
        unary    ::= ¬ unary | primary
        primary  ::= VAR | '(' formula ')'
    """

    def __init__(self, tokens: list[Token]) -> None:
        self.tokens = tokens
        self.index = 0

    @classmethod
    def parse(cls, text: str) -> ASTNode:
        """Parse *text* into an AST. Raises ParseError on failure."""
        text = text.strip()
        if not text:
            raise ParseError(
                "Empty expression.",
                0,
                "Enter a propositional formula, e.g. P → (Q ∧ R).",
            )
        try:
            tokens = Lexer(text).tokenize()
        except LexerError as exc:
            raise ParseError(exc.message, exc.position, _suggest(exc.message)) from exc
        parser = cls(tokens)
        node = parser._parse_iff()
        if parser._current().type != TokenType.EOF:
            tok = parser._current()
            raise ParseError(
                f"Unexpected token '{tok.value}' at position {tok.position}.",
                tok.position,
                "Check for missing operators or extra closing parentheses.",
            )
        return node

    # ------------------------------------------------------------------
    # Grammar productions
    # ------------------------------------------------------------------

    def _parse_iff(self) -> ASTNode:
        left = self._parse_implies()
        while self._match(TokenType.IFF):
            right = self._parse_implies()
            left = BinaryOp(Op.IFF, left, right)
        return left

    def _parse_implies(self) -> ASTNode:
        left = self._parse_or()
        if self._match(TokenType.IMPLIES):
            # Right-associative: P → Q → R  ≡  P → (Q → R)
            right = self._parse_implies()
            return BinaryOp(Op.IMPLIES, left, right)
        return left

    def _parse_or(self) -> ASTNode:
        left = self._parse_xor()
        while self._match(TokenType.OR):
            right = self._parse_xor()
            left = BinaryOp(Op.OR, left, right)
        return left

    def _parse_xor(self) -> ASTNode:
        left = self._parse_and()
        while self._match(TokenType.XOR):
            right = self._parse_and()
            left = BinaryOp(Op.XOR, left, right)
        return left

    def _parse_and(self) -> ASTNode:
        left = self._parse_unary()
        while self._match(TokenType.AND):
            right = self._parse_unary()
            left = BinaryOp(Op.AND, left, right)
        return left

    def _parse_unary(self) -> ASTNode:
        if self._match(TokenType.NOT):
            return UnaryOp(Op.NOT, self._parse_unary())
        return self._parse_primary()

    def _parse_primary(self) -> ASTNode:
        tok = self._current()
        if tok.type == TokenType.VAR:
            self._advance()
            return Var(tok.value)
        if self._match(TokenType.LPAREN):
            node = self._parse_iff()
            if not self._match(TokenType.RPAREN):
                raise ParseError(
                    f"Expected ')' at position {self._current().position}.",
                    self._current().position,
                    "Add a closing parenthesis to match the opening '('.",
                )
            return node
        raise ParseError(
            f"Expected variable or '(' but found '{tok.value or 'end of input'}' "
            f"at position {tok.position}.",
            tok.position,
            "Start with a variable (P, Q, …) or a parenthesised sub-formula.",
        )

    # ------------------------------------------------------------------
    # Token helpers
    # ------------------------------------------------------------------

    def _current(self) -> Token:
        return self.tokens[self.index]

    def _advance(self) -> Token:
        tok = self.tokens[self.index]
        if tok.type != TokenType.EOF:
            self.index += 1
        return tok

    def _match(self, ttype: TokenType) -> bool:
        if self._current().type == ttype:
            self._advance()
            return True
        return False


def parse_formula(text: str) -> ASTNode:
    """Public entry point: parse a formula string into an AST."""
    return Parser.parse(text)


def _suggest(message: str) -> str:
    lower = message.lower()
    if "unexpected character" in lower:
        return "Use operators ¬ ∧ ∨ → ↔ ⊕ (or ASCII: ~ & | -> <-> ^)."
    return "Check syntax: variables, operators, and balanced parentheses."
