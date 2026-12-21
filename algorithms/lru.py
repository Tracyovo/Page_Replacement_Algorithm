"""Least Recently Used page replacement."""

from collections.abc import Sequence

from algorithms.types import AlgorithmStep, validate_input


def simulate_lru(pages: Sequence[int], capacity: int) -> list[AlgorithmStep]:
    """Simulate LRU and return the memory state after each reference."""
    validate_input(pages, capacity)
    frames: list[int | None] = [None] * capacity
    last_used: dict[int, int] = {}
    steps: list[AlgorithmStep] = []

    for index, page in enumerate(pages):
        evicted_page = None
        fault = page not in frames
        if fault:
            try:
                frame_index = frames.index(None)
            except ValueError:
                least_recent_page = min(frames, key=lambda item: last_used[item])
                frame_index = frames.index(least_recent_page)
                evicted_page = frames[frame_index]
            frames[frame_index] = page
        last_used[page] = index
        steps.append(
            AlgorithmStep(index, page, tuple(frames), fault, evicted_page)
        )
    return steps
