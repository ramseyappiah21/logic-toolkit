"""Abstract Syntax Tree node types for propositional logic."""

from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass
from enum import Enum, auto
from typing import Any


class Op(Enum):
    """Logical operators."""

    NOT = auto()
    AND = auto()
    OR = auto()
    XOR = auto()
    IMPLIES = auto()
    IFF = auto()


OP_SYMBOLS = {
    Op.NOT: "¬",
    Op.AND: "∧",
    Op.OR: "∨",
    Op.XOR: "⊕",
    Op.IMPLIES: "→",
    Op.IFF: "↔",
}


class ASTNode(ABC):
    """Base class for all AST nodes."""

    @abstractmethod
    def accept(self, visitor: Any) -> Any:
        """Visitor pattern entry point."""

    @abstractmethod
    def variables(self) -> set[str]:
        """Return the set of proposition variables in this subtree."""

    @abstractmethod
    def copy(self) -> ASTNode:
        """Deep copy of this node."""

    def __str__(self) -> str:
        return self.to_string()

    @abstractmethod
    def to_string(self, parent_prec: int = 0) -> str:
        """Pretty-print with optional parent precedence for parentheses."""


@dataclass
class Var(ASTNode):
    """Propositional variable leaf node."""

    name: str

    def accept(self, visitor: Any) -> Any:
        return visitor.visit_var(self)

    def variables(self) -> set[str]:
        return {self.name}

    def copy(self) -> Var:
        return Var(self.name)

    def to_string(self, parent_prec: int = 0) -> str:
        return self.name


@dataclass
class UnaryOp(ASTNode):
    """Unary operator node (negation)."""

    op: Op
    operand: ASTNode

    def accept(self, visitor: Any) -> Any:
        return visitor.visit_unary(self)

    def variables(self) -> set[str]:
        return self.operand.variables()

    def copy(self) -> UnaryOp:
        return UnaryOp(self.op, self.operand.copy())

    def to_string(self, parent_prec: int = 0) -> str:
        # Negation binds tightly; wrap compound operands.
        inner = self.operand.to_string(precedence(Op.NOT))
        if isinstance(self.operand, BinaryOp):
            return f"{OP_SYMBOLS[self.op]}({inner})"
        return f"{OP_SYMBOLS[self.op]}{inner}"


@dataclass
class BinaryOp(ASTNode):
    """Binary operator node."""

    op: Op
    left: ASTNode
    right: ASTNode

    def accept(self, visitor: Any) -> Any:
        return visitor.visit_binary(self)

    def variables(self) -> set[str]:
        return self.left.variables() | self.right.variables()

    def copy(self) -> BinaryOp:
        return BinaryOp(self.op, self.left.copy(), self.right.copy())

    def to_string(self, parent_prec: int = 0) -> str:
        prec = precedence(self.op)
        left_s = self.left.to_string(prec)
        right_s = self.right.to_string(prec)
        s = f"{left_s} {OP_SYMBOLS[self.op]} {right_s}"
        if prec < parent_prec:
            return f"({s})"
        return s


def precedence(op: Op) -> int:
    """Higher number = tighter binding."""
    order = {
        Op.NOT: 6,
        Op.AND: 5,
        Op.XOR: 4,
        Op.OR: 3,
        Op.IMPLIES: 2,
        Op.IFF: 1,
    }
    return order[op]


class EvalVisitor:
    """Evaluate an AST under a truth assignment."""

    def __init__(self, assignment: dict[str, bool]) -> None:
        self.assignment = assignment

    def visit_var(self, node: Var) -> bool:
        return bool(self.assignment[node.name])

    def visit_unary(self, node: UnaryOp) -> bool:
        val = node.operand.accept(self)
        if node.op == Op.NOT:
            return not val
        raise ValueError(f"Unknown unary operator: {node.op}")

    def visit_binary(self, node: BinaryOp) -> bool:
        left = node.left.accept(self)
        right = node.right.accept(self)
        if node.op == Op.AND:
            return left and right
        if node.op == Op.OR:
            return left or right
        if node.op == Op.XOR:
            return left != right
        if node.op == Op.IMPLIES:
            return (not left) or right
        if node.op == Op.IFF:
            return left == right
        raise ValueError(f"Unknown binary operator: {node.op}")


def evaluate(node: ASTNode, assignment: dict[str, bool]) -> bool:
    """Evaluate *node* under *assignment*."""
    return bool(node.accept(EvalVisitor(assignment)))
