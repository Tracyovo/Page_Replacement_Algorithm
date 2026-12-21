"""Summary statistics for page replacement simulations."""

from collections.abc import Sequence

from algorithms.types import AlgorithmStep


def summarize(steps: Sequence[AlgorithmStep]) -> dict[str, int | float]:
    """Return reference, fault, hit, replacement counts and percentages."""
    references = len(steps)
    faults = sum(step.page_fault for step in steps)
    hits = references - faults
    replacements = sum(step.evicted_page is not None for step in steps)
    return {
        "references": references,
        "faults": faults,
        "hits": hits,
        "replacements": replacements,
        "fault_rate": faults / references * 100 if references else 0.0,
        "hit_rate": hits / references * 100 if references else 0.0,
    }
