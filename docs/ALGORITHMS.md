# Algorithm Documentation

## 1. Recursive Descent Parser

Top-down predictive parser over a token stream. Precedence (high→low):

`¬` > `∧` > `⊕` > `∨` > `→` > `↔`

Implication is **right-associative**. Complexity: O(n) tokens.

## 2. Truth Table Algorithm

1. Collect variables V = {v₁…vₖ} from the AST.
2. For each assignment in {0,1}^k, evaluate the AST.
3. Classify: all-true → tautology; all-false → contradiction; else contingency.

Complexity: O(2^k · |AST|).

## 3. CNF Transformation

1. Eliminate ↔: `A↔B ≡ (A→B)∧(B→A)`
2. Eliminate →: `A→B ≡ ¬A∨B` (XOR expanded similarly)
3. NNF via De Morgan and double-negation elimination
4. Distribute ∨ over ∧ until CNF; symmetrically ∧ over ∨ for DNF

## 4. Resolution Algorithm

Refutation procedure:

1. Convert premises ∪ {¬conclusion} to CNF clauses.
2. Repeatedly resolve complementary literals.
3. Empty clause □ ⇒ **Valid**; saturation without □ ⇒ **Invalid**.

## 5. DPLL SAT Solver

```
DPLL(Φ):
  unit-propagate
  pure-literal eliminate
  if Φ empty → SAT
  if □ ∈ Φ → UNSAT
  pick variable v
  return DPLL(Φ|v=⊤) ∨ DPLL(Φ|v=⊥)
```

Optional backends: Z3 SMT, MiniSAT (DIMACS).

## 6. Predicate Parser

Pattern-matching transducer over restricted English templates (every/all/some/no, proper-noun frames, conditionals), with editable output.

## 7. Proof Tree Generator

Linearised derivation traces plus optional Graphviz DOT for hierarchical display.

## 8. AST Traversal

Visitor pattern for evaluation; recursive rewrite for CNF; set/hash-map structures for clauses in resolution and DPLL.
