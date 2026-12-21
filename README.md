# 页面替换算法模拟系统

一个使用 Python 标准库 Tkinter 编写的操作系统课程设计示例，用于模拟 FIFO、LRU、OPT 和 Clock 页面替换算法。

## 功能

- 输入以空格、英文逗号或中文逗号分隔的非负整数页面访问序列。
- 设置物理块数量并选择 FIFO、LRU、OPT 或 Clock 算法。
- 逐步查看每次访问后的内存状态、命中/缺页结果和被淘汰页面。
- 使用上一步、下一步、自动播放和重新开始控制过程。
- 查看访问次数、缺页、命中、实际置换次数及对应比例。
- 比较四种算法的统计结果和缺页次数柱形图。

页面访问序列最多支持 2000 项，物理块数量必须为正整数。缺页次数包括初次装入时的缺页；实际置换次数只统计内存已满后真正淘汰页面的情况。

## 运行

需要 Python 3.10 或更高版本。Tkinter 通常随 Python 一同安装；无需第三方依赖。

```powershell
python main.py
```

## 测试

```powershell
python -m unittest discover -v
```

## 项目结构

```text
main.py                    程序入口
algorithms/                FIFO、LRU、OPT、Clock 及逐步状态类型
gui/interface.py           Tkinter 图形界面
utils/statistics.py        统计计算
tests/test_algorithms.py   算法和统计测试
requirements.txt           第三方依赖说明
```
