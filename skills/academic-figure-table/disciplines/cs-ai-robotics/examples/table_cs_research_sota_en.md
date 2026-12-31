**Table 1. Quantitative Comparison and Component Ablation on Multi-Task Real-Robot Manipulation Benchmarks.**

|  | **Modules** |  | **Task Success Rate (%, 20 trials × 5 seeds)** |  |  |  |  |
| Method | Tactile | Memory | Pick & Place (↑) | Drawer Open (↑) | Peg Insert (↑) | Avg. SR (%, ↑) | Latency (ms, ↓) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| ACT [1] | × | × | 74.0 ± 3.8 | 68.5 ± 4.2 | 54.0 ± 4.9 | 65.5 | **24.1** |
| Diffusion Policy [2] | × | × | 78.5 ± 3.4 | 73.0 ± 3.9 | 62.5 ± 4.4 | 71.3 | 62.4 |
| OpenVLA-7B [3] | × | × | 84.0 ± 3.1 | 80.5 ± 3.3 | 71.0 ± 3.9 | 78.5 | 118.2 |
| π0-3B [4] | × | √ | <u>88.5 ± 2.6</u> | <u>85.0 ± 2.9</u> | <u>79.5 ± 3.1</u> | <u>84.3</u> | 76.0 |
| Ours (w/o Tactile) | × | √ | 86.0 ± 2.8 | 82.0 ± 3.0 | 73.5 ± 3.5 | 80.5 | 35.4 |
| Ours (w/o Memory) | √ | × | 87.5 ± 2.5 | 83.5 ± 2.9 | 77.0 ± 3.2 | 82.7 | <u>34.8</u> |
| **Ours (Hi-VLA Full)** | √ | √ | **93.0 ± 2.1** | **90.5 ± 2.4** | **86.0 ± 2.8** | **89.8** | 38.2 |

*Note: Values denote Mean ± SD across 5 random seeds. Best results are in bold and second-best are underlined. ↑/↓ indicate higher/lower is better. Latency measured on NVIDIA Jetson Orin (FP16, batch size = 1).*