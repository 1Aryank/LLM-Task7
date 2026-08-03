"""Load the Prolog-style facts and rules used by the inference system."""

from pathlib import Path

from backward_chainer import BackwardChainer, Rule, parse_rule


BASE_DIR = Path(__file__).resolve().parent
FACTS_FILE = BASE_DIR / "data" / "facts.txt"
RULES_FILE = BASE_DIR / "data" / "rules.txt"


def read_clauses(path: Path) -> list[str]:
    """Read nonempty, non-comment clauses from a text file."""
    clauses: list[str] = []

    for raw_line in path.read_text(encoding="utf-8").splitlines():
        line = raw_line.strip()

        if not line or line.startswith("#"):
            continue

        if not line.endswith("."):
            line += "."

        clauses.append(line)

    return clauses


def load_clause_strings() -> list[str]:
    """Return all fact and rule strings."""
    return read_clauses(FACTS_FILE) + read_clauses(RULES_FILE)


def load_rules() -> list[Rule]:
    """Parse all facts and rules into Rule objects."""
    return [parse_rule(clause) for clause in load_clause_strings()]


def build_engine() -> BackwardChainer:
    """Create a backward-chaining engine from the knowledge base."""
    return BackwardChainer(load_rules())


if __name__ == "__main__":
    clauses = load_clause_strings()
    engine = build_engine()

    print(f"Loaded {len(clauses)} clauses.")
    print(
        "grandparent(alice,carol):",
        engine.entails("grandparent(alice,carol)"),
    )
    print(
        "grandparent(bob,eric):",
        engine.entails("grandparent(bob,eric)"),
    )
