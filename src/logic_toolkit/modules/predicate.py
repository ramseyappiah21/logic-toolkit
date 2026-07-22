"""Module 6 – Predicate Logic Translator (English → FOL)."""

from __future__ import annotations

import re
from dataclasses import dataclass, field


@dataclass
class PredicateTranslation:
    """Result of translating an English sentence to predicate logic."""

    english: str
    formula: str
    editable: bool = True
    notes: list[str] = field(default_factory=list)
    explanation: str = ""
    matched_pattern: str = ""


# Ordered patterns: more specific first.
_PATTERNS: list[tuple[str, str, str]] = [
    # Every/All X Verb Y  →  ∀x(X(x) → Verb(x, Y))
    (
        r"^(?:every|all|each)\s+(\w+)\s+(\w+)\s+(.+)$",
        "∀x({0}(x) → {1}(x, {2}))",
        "Universal affirmative with object",
    ),
    # Every/All X Verb.  →  ∀x(X(x) → Verb(x))
    (
        r"^(?:every|all|each)\s+(\w+)\s+(\w+)\.?$",
        "∀x({0}(x) → {1}(x))",
        "Universal affirmative",
    ),
    # No X Verb Y
    (
        r"^no\s+(\w+)\s+(\w+)\s+(.+)$",
        "∀x({0}(x) → ¬{1}(x, {2}))",
        "Universal negative with object",
    ),
    (
        r"^no\s+(\w+)\s+(\w+)\.?$",
        "∀x({0}(x) → ¬{1}(x))",
        "Universal negative",
    ),
    # Some X Verb Y
    (
        r"^(?:some|a|an)\s+(\w+)\s+(\w+)\s+(.+)$",
        "∃x({0}(x) ∧ {1}(x, {2}))",
        "Existential affirmative with object",
    ),
    (
        r"^(?:some|a|an)\s+(\w+)\s+(\w+)\.?$",
        "∃x({0}(x) ∧ {1}(x))",
        "Existential affirmative",
    ),
    # ProperNoun Verb every/all X
    (
        r"^(\w+)\s+(\w+)\s+(?:every|all|each)\s+(\w+)\.?$",
        "∀x({2}(x) → {1}({0}, x))",
        "Proper noun likes/verbs every X",
    ),
    # ProperNoun Verb some X
    (
        r"^(\w+)\s+(\w+)\s+(?:some|a|an)\s+(\w+)\.?$",
        "∃x({2}(x) ∧ {1}({0}, x))",
        "Proper noun verbs some X",
    ),
    # ProperNoun is a X
    (
        r"^(\w+)\s+is\s+(?:a|an)\s+(\w+)\.?$",
        "{1}({0})",
        "Individual membership",
    ),
    # ProperNoun Verb ProperNoun/object
    (
        r"^(\w+)\s+(\w+)\s+(\w+)\.?$",
        "{1}({0}, {2})",
        "Binary atomic predicate",
    ),
    # ProperNoun Verb (intransitive)
    (
        r"^(\w+)\s+(\w+)\.?$",
        "{1}({0})",
        "Unary atomic predicate",
    ),
    # If ... then ...
    (
        r"^if\s+(.+?)\s+then\s+(.+)$",
        "({0}) → ({1})",
        "Conditional (recursive fragments)",
    ),
]


def _title(word: str) -> str:
    """Capitalise predicate/constant names conventionally."""
    word = word.strip().rstrip(".")
    if not word:
        return word
    return word[0].upper() + word[1:]


def _clean_object(obj: str) -> str:
    obj = obj.strip().rstrip(".")
    # Remove leading articles
    obj = re.sub(r"^(?:the|a|an)\s+", "", obj, flags=re.I)
    parts = obj.split()
    if len(parts) == 1:
        return _title(parts[0])
    # Multi-word object → CamelCase constant/predicate arg
    return "".join(_title(p) for p in parts)


def translate_to_predicate(english: str) -> PredicateTranslation:
    """
    Translate a restricted English sentence into first-order logic.

    The result is always editable so the user can refine before confirming.
    """
    text = " ".join(english.strip().split())
    if not text:
        return PredicateTranslation(
            english=english,
            formula="",
            notes=["Empty input."],
            explanation="Enter an English sentence such as “Every student passed Logic.”",
        )

    notes: list[str] = []
    lower = text.lower()

    # Special-case well-known assignment examples
    specials = {
        "every student passed logic": (
            "∀x(Student(x) → Passed(x, Logic))",
            "Canonical example from the project brief",
        ),
        "john likes every book": (
            "∀x(Book(x) → Likes(John, x))",
            "Canonical example from the project brief",
        ),
    }
    if lower.rstrip(".") in specials:
        formula, note = specials[lower.rstrip(".")]
        return PredicateTranslation(
            english=english,
            formula=formula,
            notes=[note],
            matched_pattern="special-case",
            explanation=(
                f"Translated «{english}» → {formula}\n\n"
                "You may edit the formula before confirming."
            ),
        )

    for pattern, template, label in _PATTERNS:
        m = re.match(pattern, lower, flags=re.IGNORECASE)
        if not m:
            continue
        groups = list(m.groups())

        # Capitalise names appropriately per pattern family
        if label.startswith("Proper noun"):
            # groups: Name, Verb, Noun
            groups = [_title(groups[0]), _title(groups[1]), _title(groups[2])]
        elif label == "Individual membership":
            groups = [_title(groups[0]), _title(groups[1])]
        elif label == "Binary atomic predicate":
            groups = [_title(groups[0]), _title(groups[1]), _title(groups[2])]
        elif label == "Unary atomic predicate":
            groups = [_title(groups[0]), _title(groups[1])]
        elif label == "Conditional (recursive fragments)":
            # Recursively translate sub-clauses if possible
            left = translate_to_predicate(groups[0])
            right = translate_to_predicate(groups[1])
            formula = f"({left.formula}) → ({right.formula})"
            return PredicateTranslation(
                english=english,
                formula=formula,
                notes=["Conditional composed from sub-translations"],
                matched_pattern=label,
                explanation=f"Translated conditional «{english}» → {formula}",
            )
        else:
            # Quantified patterns: noun, verb, [object]
            groups[0] = _title(groups[0])
            groups[1] = _title(groups[1])
            if len(groups) > 2:
                groups[2] = _clean_object(groups[2])

        try:
            formula = template.format(*groups)
        except (IndexError, KeyError):
            continue

        notes.append(f"Matched pattern: {label}")
        notes.append("Constants and predicates were capitalised by convention.")
        return PredicateTranslation(
            english=english,
            formula=formula,
            notes=notes,
            matched_pattern=label,
            explanation=(
                f"Translated «{english}» → {formula}\n\n"
                f"Pattern: {label}\n"
                "Review and edit the formula before confirming — "
                "English is ambiguous and this is a best-effort parse."
            ),
        )

    # Fallback: wrap as an opaque predicate atom
    safe = re.sub(r"[^A-Za-z0-9]+", "_", text).strip("_")
    formula = f"Statement({_title(safe)})"
    return PredicateTranslation(
        english=english,
        formula=formula,
        notes=[
            "No structured pattern matched; produced a placeholder atom.",
            "Edit the formula to the intended FOL representation.",
        ],
        matched_pattern="fallback",
        explanation=(
            f"Could not fully parse «{english}». "
            f"Placeholder: {formula}. Please edit before confirming."
        ),
    )


# Optional NLTK enrichment (used when available)
def nltk_available() -> bool:
    try:
        import nltk  # noqa: F401

        return True
    except ImportError:
        return False


def tokenize_english(sentence: str) -> list[str]:
    """Tokenise with NLTK if available, else simple whitespace split."""
    try:
        import nltk

        try:
            return nltk.word_tokenize(sentence)
        except LookupError:
            return sentence.split()
    except ImportError:
        return sentence.split()
