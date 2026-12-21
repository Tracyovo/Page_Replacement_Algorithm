"""Optimal page replacement."""

from collections.abc import Sequence

from algorithms.types import AlgorithmStep, validate_input


def simulate_opt(pages: Sequence[int], capacity: int) -> list[AlgorithmStep]:
    """Simulate OPT using future references to select a victim."""
    validate_input(pages, capacity)
    frames: list[int | None] = [None] * capacity
    steps: list[AlgorithmStep] = []

    for index, page in enumerate(pages):
        evicted_page = None
        fault = page not in frames
        if fault:
            try:
                frame_index = frames.index(None)
            except ValueError:
                future = pages[index + 1 :]

                def next_use(frame_page: int | None) -> int:
                    try:
                        return future.index(frame_page)
                    except ValueError:
                        return len(future)

                frame_index = max(range(capacity), key=lambda slot: next_use(frames[slot]))
                evicted_page = frames[frame_index]
            frames[frame_index] = page
        steps.append(
            AlgorithmStep(index, page, tuple(frames), fault, evicted_page)
        )
    return steps
