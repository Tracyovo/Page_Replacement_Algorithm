"""Page replacement algorithm implementations."""

from algorithms.clock import simulate_clock
from algorithms.fifo import simulate_fifo
from algorithms.lru import simulate_lru
from algorithms.opt import simulate_opt
from algorithms.types import AlgorithmStep, validate_input

ALGORITHMS = {
    "FIFO": simulate_fifo,
    "LRU": simulate_lru,
    "OPT": simulate_opt,
    "Clock": simulate_clock,
}

__all__ = [
    "ALGORITHMS",
    "AlgorithmStep",
    "simulate_clock",
    "simulate_fifo",
    "simulate_lru",
    "simulate_opt",
    "validate_input",
]
