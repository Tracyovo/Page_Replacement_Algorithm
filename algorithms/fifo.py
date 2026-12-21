"""First-In, First-Out page replacement."""

from collections.abc import Sequence

from algorithms.types import AlgorithmStep, validate_input


def simulate_fifo(pages: Sequence[int], capacity: int) -> list[AlgorithmStep]:
    """Simulate FIFO and return the memory state after each reference."""
    validate_input(pages, capacity)
    frames: list[int | None] = [None] * capacity
    next_frame = 0
    steps: list[AlgorithmStep] = []

    for index, page in enumerate(pages):
        evicted_page = None
        fault = page not in frames
        if fault:
            evicted_page = frames[next_frame]
            frames[next_frame] = page
            next_frame = (next_frame + 1) % capacity
        steps.append(
            AlgorithmStep(index, page, tuple(frames), fault, evicted_page)
        )
    return steps
