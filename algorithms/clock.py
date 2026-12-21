"""Clock (second-chance) page replacement."""

from collections.abc import Sequence

from algorithms.types import AlgorithmStep, validate_input


def simulate_clock(pages: Sequence[int], capacity: int) -> list[AlgorithmStep]:
    """Simulate Clock using a reference bit for each physical frame."""
    validate_input(pages, capacity)
    frames: list[int | None] = [None] * capacity
    reference_bits = [0] * capacity
    hand = 0
    steps: list[AlgorithmStep] = []

    for index, page in enumerate(pages):
        evicted_page = None
        try:
            frame_index = frames.index(page)
            fault = False
            reference_bits[frame_index] = 1
        except ValueError:
            fault = True
            try:
                frame_index = frames.index(None)
            except ValueError:
                while reference_bits[hand] == 1:
                    reference_bits[hand] = 0
                    hand = (hand + 1) % capacity
                frame_index = hand
                evicted_page = frames[frame_index]
            frames[frame_index] = page
            reference_bits[frame_index] = 1
            hand = (frame_index + 1) % capacity
        steps.append(
            AlgorithmStep(index, page, tuple(frames), fault, evicted_page)
        )
    return steps
