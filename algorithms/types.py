"""Shared data types and validation for replacement algorithms."""

from dataclasses import dataclass
from typing import Sequence


@dataclass(frozen=True)
class AlgorithmStep:
    """The memory state after one page reference."""

    index: int
    page: int
    frames: tuple[int | None, ...]
    page_fault: bool
    evicted_page: int | None


def validate_input(pages: Sequence[int], capacity: int) -> None:
    """Validate a page reference sequence and frame capacity."""
    if not isinstance(capacity, int) or isinstance(capacity, bool) or capacity <= 0:
        raise ValueError("物理块数量必须是正整数。")
    if not pages:
        raise ValueError("页面访问序列不能为空。")
    for page in pages:
        if not isinstance(page, int) or isinstance(page, bool) or page < 0:
            raise ValueError("页面编号必须是非负整数。")
