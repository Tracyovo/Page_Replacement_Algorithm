"""Graphical interface for the page replacement simulator."""

import tkinter as tk
from tkinter import messagebox, ttk

from algorithms import ALGORITHMS, AlgorithmStep
from utils.statistics import summarize

MAX_REFERENCES = 2000


class PageReplacementApp:
    """Interactive Tkinter application for page replacement simulations."""

    def __init__(self, root: tk.Tk) -> None:
        self.root = root
        self.root.title("页面替换算法模拟系统")
        self.root.geometry("1020x760")
        self.root.minsize(820, 620)
        self.pages: list[int] = []
        self.capacity = 3
        self.steps: list[AlgorithmStep] = []
        self.current_index = -1
        self.play_job: str | None = None

        self.sequence_var = tk.StringVar(value="1 2 3 4 1 2 5 1 2 3 4 5")
        self.capacity_var = tk.StringVar(value="3")
        self.algorithm_var = tk.StringVar(value="FIFO")
        self.status_var = tk.StringVar(value="输入参数后点击“开始模拟”。")
        self.speed_var = tk.IntVar(value=700)

        self._build_ui()

    def _build_ui(self) -> None:
        outer = ttk.Frame(self.root, padding=14)
        outer.pack(fill="both", expand=True)

        params = ttk.LabelFrame(outer, text="模拟参数", padding=10)
        params.pack(fill="x")
        ttk.Label(params, text="页面访问序列").grid(row=0, column=0, sticky="w")
        sequence_entry = ttk.Entry(params, textvariable=self.sequence_var)
        sequence_entry.grid(row=1, column=0, columnspan=4, sticky="ew", padx=(0, 12))
        ttk.Label(
            params, text="用空格、逗号或中文逗号分隔；页面编号为非负整数"
        ).grid(row=2, column=0, columnspan=4, sticky="w", pady=(4, 0))
        ttk.Label(params, text="物理块数量").grid(row=0, column=4, sticky="w")
        ttk.Spinbox(
            params, from_=1, to=100, width=8, textvariable=self.capacity_var
        ).grid(row=1, column=4, sticky="w", padx=(0, 12))
        ttk.Label(params, text="算法").grid(row=0, column=5, sticky="w")
        ttk.Combobox(
            params,
            textvariable=self.algorithm_var,
            values=tuple(ALGORITHMS),
            state="readonly",
            width=10,
        ).grid(row=1, column=5, sticky="w")
        params.columnconfigure(0, weight=1)

        controls = ttk.Frame(outer, padding=(0, 10))
        controls.pack(fill="x")
        ttk.Button(controls, text="开始模拟", command=self.run_simulation).pack(
            side="left"
        )
        ttk.Button(controls, text="上一步", command=self.previous_step).pack(
            side="left", padx=(8, 0)
        )
        ttk.Button(controls, text="下一步", command=self.next_step).pack(
            side="left", padx=(8, 0)
        )
        self.play_button = ttk.Button(
            controls, text="自动播放", command=self.toggle_playback
        )
        self.play_button.pack(side="left", padx=(8, 0))
        ttk.Button(controls, text="重新开始", command=self.restart).pack(
            side="left", padx=(8, 0)
        )
        ttk.Label(controls, text="播放间隔(ms)").pack(side="left", padx=(18, 5))
        ttk.Spinbox(
            controls,
            from_=100,
            to=3000,
            increment=100,
            width=7,
            textvariable=self.speed_var,
        ).pack(side="left")
        ttk.Button(controls, text="比较四种算法", command=self.compare_algorithms).pack(
            side="right"
        )

        memory_box = ttk.LabelFrame(outer, text="当前内存状态", padding=10)
        memory_box.pack(fill="x", pady=(0, 10))
        self.memory_frame = ttk.Frame(memory_box)
        self.memory_frame.pack(fill="x")
        self.step_label = ttk.Label(memory_box, text="尚未开始", font=("Segoe UI", 11))
        self.step_label.pack(anchor="w", pady=(8, 0))

        stats = ttk.LabelFrame(outer, text="运行统计", padding=10)
        stats.pack(fill="x", pady=(0, 10))
        self.stats_labels: dict[str, ttk.Label] = {}
        stat_names = (
            ("references", "访问次数"),
            ("faults", "缺页次数"),
            ("hits", "命中次数"),
            ("replacements", "实际置换次数"),
            ("fault_rate", "缺页率"),
            ("hit_rate", "命中率"),
        )
        for column, (key, title) in enumerate(stat_names):
            cell = ttk.Frame(stats, padding=(8, 2))
            cell.grid(row=0, column=column, sticky="ew")
            ttk.Label(cell, text=title).pack()
            label = ttk.Label(cell, text="—", font=("Segoe UI", 12, "bold"))
            label.pack()
            self.stats_labels[key] = label
            stats.columnconfigure(column, weight=1)

        history_box = ttk.LabelFrame(outer, text="模拟过程", padding=8)
        history_box.pack(fill="both", expand=True)
        columns = ("number", "page", "frames", "result", "evicted")
        self.history = ttk.Treeview(
            history_box, columns=columns, show="headings", height=12
        )
        headings = {
            "number": ("步骤", 65),
            "page": ("访问页面", 90),
            "frames": ("物理块状态", 360),
            "result": ("结果", 90),
            "evicted": ("淘汰页面", 100),
        }
        for column, (heading, width) in headings.items():
            self.history.heading(column, text=heading)
            self.history.column(column, width=width, anchor="center")
        scrollbar = ttk.Scrollbar(
            history_box, orient="vertical", command=self.history.yview
        )
        self.history.configure(yscrollcommand=scrollbar.set)
        self.history.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        self.history.tag_configure("fault", foreground="#b42318")
        self.history.tag_configure("hit", foreground="#067647")
        ttk.Label(outer, textvariable=self.status_var, anchor="w").pack(
            fill="x", pady=(8, 0)
        )

    def _read_parameters(self) -> tuple[list[int], int]:
        raw = self.sequence_var.get().strip()
        if not raw:
            raise ValueError("页面访问序列不能为空。")
        tokens = raw.replace("，", " ").replace(",", " ").split()
        if len(tokens) > MAX_REFERENCES:
            raise ValueError(f"页面访问序列最多支持 {MAX_REFERENCES} 个页面。")
        try:
            pages = [int(token) for token in tokens]
        except ValueError as error:
            raise ValueError("页面访问序列只能包含非负整数。") from error
        if any(page < 0 for page in pages):
            raise ValueError("页面编号不能为负数。")
        try:
            capacity = int(self.capacity_var.get())
        except ValueError as error:
            raise ValueError("物理块数量必须是正整数。") from error
        if capacity <= 0:
            raise ValueError("物理块数量必须是正整数。")
        return pages, capacity

    def _stop_playback(self) -> None:
        if self.play_job is not None:
            self.root.after_cancel(self.play_job)
            self.play_job = None
        self.play_button.configure(text="自动播放")

    def run_simulation(self) -> None:
        self._stop_playback()
        try:
            pages, capacity = self._read_parameters()
            steps = ALGORITHMS[self.algorithm_var.get()](pages, capacity)
        except ValueError as error:
            messagebox.showerror("输入错误", str(error), parent=self.root)
            self.status_var.set(str(error))
            return
        self.pages = pages
        self.capacity = capacity
        self.steps = steps
        self.current_index = -1
        self._clear_history()
        for step in steps:
            self.history.insert(
                "",
                "end",
                iid=str(step.index),
                values=(
                    step.index + 1,
                    step.page,
                    self._format_frames(step.frames),
                    "缺页" if step.page_fault else "命中",
                    "—" if step.evicted_page is None else step.evicted_page,
                ),
                tags=("fault" if step.page_fault else "hit",),
            )
        self._update_summary()
        self.status_var.set(f"{self.algorithm_var.get()} 模拟完成，共 {len(steps)} 次访问。")
        self.next_step()

    def _clear_history(self) -> None:
        for item in self.history.get_children():
            self.history.delete(item)

    @staticmethod
    def _format_frames(frames: tuple[int | None, ...]) -> str:
        return "  |  ".join("—" if page is None else str(page) for page in frames)

    def _update_summary(self) -> None:
        summary = summarize(self.steps)
        for key in ("references", "faults", "hits", "replacements"):
            self.stats_labels[key].configure(text=str(summary[key]))
        for key in ("fault_rate", "hit_rate"):
            self.stats_labels[key].configure(text=f"{summary[key]:.2f}%")

    def _show_step(self, index: int) -> None:
        self.current_index = index
        for child in self.memory_frame.winfo_children():
            child.destroy()
        if index < 0:
            self.step_label.configure(text="尚未开始")
            return
        step = self.steps[index]
        for frame_number, page in enumerate(step.frames, start=1):
            card = ttk.LabelFrame(
                self.memory_frame, text=f"物理块 {frame_number}", padding=12
            )
            card.pack(side="left", fill="x", expand=True, padx=4)
            ttk.Label(
                card,
                text="—" if page is None else str(page),
                font=("Segoe UI", 18, "bold"),
            ).pack()
        result = "缺页" if step.page_fault else "命中"
        eviction = (
            "" if step.evicted_page is None else f"，淘汰页面 {step.evicted_page}"
        )
        self.step_label.configure(
            text=f"第 {index + 1}/{len(self.steps)} 步：访问页面 {step.page}，{result}{eviction}"
        )
        item = str(index)
        self.history.selection_set(item)
        self.history.focus(item)
        self.history.see(item)

    def next_step(self) -> None:
        if not self.steps:
            self.run_simulation()
            return
        if self.current_index + 1 < len(self.steps):
            self._show_step(self.current_index + 1)
        else:
            self._stop_playback()

    def previous_step(self) -> None:
        if self.steps and self.current_index > 0:
            self._show_step(self.current_index - 1)
        elif self.steps and self.current_index == 0:
            self._show_step(-1)
        else:
            self.status_var.set("请先开始模拟。")

    def restart(self) -> None:
        self._stop_playback()
        if self.steps:
            self._show_step(-1)
            self.status_var.set("模拟已重置，可从第一步重新查看。")
        else:
            self.run_simulation()

    def toggle_playback(self) -> None:
        if not self.steps:
            self.run_simulation()
            if not self.steps:
                return
        if self.play_job is not None:
            self._stop_playback()
            return
        self.play_button.configure(text="暂停")
        self._advance_playback()

    def _advance_playback(self) -> None:
        if self.current_index + 1 >= len(self.steps):
            self._stop_playback()
            return
        self._show_step(self.current_index + 1)
        try:
            delay = int(self.speed_var.get())
        except (ValueError, tk.TclError):
            delay = 700
        self.play_job = self.root.after(max(100, delay), self._advance_playback)

    def compare_algorithms(self) -> None:
        try:
            pages, capacity = self._read_parameters()
        except ValueError as error:
            messagebox.showerror("输入错误", str(error), parent=self.root)
            self.status_var.set(str(error))
            return
        results = {
            name: summarize(simulator(pages, capacity))
            for name, simulator in ALGORITHMS.items()
        }
        window = tk.Toplevel(self.root)
        window.title("算法性能对比")
        window.geometry("760x440")
        window.transient(self.root)
        content = ttk.Frame(window, padding=14)
        content.pack(fill="both", expand=True)
        columns = ("algorithm", "faults", "hits", "replacements", "fault_rate", "hit_rate")
        table = ttk.Treeview(content, columns=columns, show="headings", height=5)
        labels = {
            "algorithm": ("算法", 90),
            "faults": ("缺页次数", 90),
            "hits": ("命中次数", 90),
            "replacements": ("实际置换", 90),
            "fault_rate": ("缺页率", 100),
            "hit_rate": ("命中率", 100),
        }
        for key, (title, width) in labels.items():
            table.heading(key, text=title)
            table.column(key, width=width, anchor="center")
        table.pack(fill="x")
        for name, summary in results.items():
            table.insert(
                "",
                "end",
                values=(
                    name,
                    summary["faults"],
                    summary["hits"],
                    summary["replacements"],
                    f"{summary['fault_rate']:.2f}%",
                    f"{summary['hit_rate']:.2f}%",
                ),
            )

        chart = tk.Canvas(content, height=230, background="white", highlightthickness=1)
        chart.pack(fill="both", expand=True, pady=(12, 0))
        chart.update_idletasks()
        width = max(chart.winfo_width(), 500)
        height = max(chart.winfo_height(), 200)
        max_faults = max(int(item["faults"]) for item in results.values()) or 1
        chart.create_text(12, 12, text="缺页次数对比", anchor="nw", font=("Segoe UI", 10, "bold"))
        colors = ("#4f7cac", "#67a17a", "#d9a441", "#a46db4")
        row_height = (height - 44) / len(results)
        bar_width = width - 190
        for row, (name, summary) in enumerate(results.items()):
            y = 44 + row * row_height
            scaled_width = bar_width * int(summary["faults"]) / max_faults
            chart.create_text(18, y + row_height / 2, text=name, anchor="w")
            chart.create_rectangle(
                100, y + 7, 100 + scaled_width, y + row_height - 7,
                fill=colors[row], outline=""
            )
            chart.create_text(
                108 + scaled_width, y + row_height / 2,
                text=str(summary["faults"]), anchor="w"
            )


def launch() -> None:
    """Create and run the desktop application."""
    root = tk.Tk()
    PageReplacementApp(root)
    root.mainloop()
