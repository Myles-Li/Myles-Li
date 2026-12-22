<p align="center">
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="./assets/tokyo-night.svg">
  <img width="100%" src="./assets/tokyo-dusk.svg" alt="Myles · 东京。电车驶过河面，远处是富士山和东京塔。">
</picture>
</p>

<p align="center">
  <a href="https://github.com/Myles-Li?tab=repositories&amp;type=source&amp;sort=updated">最近更新</a> &nbsp; · &nbsp;
  <a href="https://github.com/Myles-Li?tab=repositories&amp;q=topic%3Alean4&amp;type=source&amp;sort=updated">Lean 4</a> &nbsp; · &nbsp;
  <a href="https://github.com/Myles-Li/Cijian">词间</a> &nbsp; · &nbsp;
  <a href="./README.md">English</a>
</p>

我是 **Myles**，在天普大学日本校区读计算机科学，今年大二。我住在东京，平时用 Python 和 Java，正在寻找 AI 相关的实习和研究机会。

## 从用 AI 解数学题，到用数学研究 AI

起初，我想知道 AI 能解出多难的数学题。现在我更常反过来想，**哪些数学题解出来后，会改变我们做 AI 的方式？**

我最喜欢的题，几分钟就能听懂，解出来需要真正的数学洞察，验证答案只要一台普通电脑。

<img src="./assets/M.svg" width="20" height="20" align="absmiddle" alt=""> &nbsp; **[记忆](https://github.com/Myles-Li/robust-latest-read)** &nbsp; 同一条规则改了两次，模型记住了哪一版？<br>
<img src="./assets/L.svg" width="20" height="20" align="absmiddle" alt=""> &nbsp; **[学习](https://github.com/Myles-Li/adam-subspace-limits)** &nbsp; 模型能学会新技能，又保住旧本事吗？<br>
<img src="./assets/G.svg" width="20" height="20" align="absmiddle" alt=""> &nbsp; **[生成](https://github.com/Myles-Li/parallel-sampling-shared-choices)** &nbsp; 同时生成的词，怎么彼此配合？<br>
<img src="./assets/R.svg" width="20" height="20" align="absmiddle" alt=""> &nbsp; **[推理](https://github.com/Myles-Li/plan-checks)** &nbsp; 只靠反复尝试，能找出哪些步骤可以同时做吗？<br>
<img src="./assets/S.svg" width="20" height="20" align="absmiddle" alt=""> &nbsp; **[系统](https://github.com/Myles-Li/selective-recompute)** &nbsp; 少算几步，模型真的会更快吗？

我和 AI 一起选题，反复追问结果在实践中有什么用。Codex 等 AI 助手承担了大量文献检索、数学推导、编程、实验、Lean 形式化和写作工作。各仓库分别说明了核验范围。

### 词间

以前学日语时，我想在不切换应用的情况下顺手复习一个词。于是我和 Codex 做了[词间](https://github.com/Myles-Li/Cijian)。它能让词卡悬浮在其他 Android 应用上，离线就能用。[看 47 秒演示](https://myles-li.github.io/Cijian/)

<details>
<summary>电车上为什么有 41 扇亮着的窗？</summary>

第一次正式尝试 AI for Math，我直接从 [Left to Solve](https://lefttosolve.com/p/aist-rank-4x4-matrix-multiplication-char0) 挑了一道难度 **100/100** 的题。两个 4×4 矩阵相乘，在有理数上能用 47 次乘法做到吗？

这次尝试得到的[双线性秩下界是 41](https://github.com/Myles-Li/matmul-4x4-rank-41)。47 次到底行不行，原题仍然开放。列车每节车厢亮着 8 扇窗，5 节车厢，再加上驾驶室的那一扇。

[*I need someone to Lean on.*](https://github.com/Myles-Li/matmul-4x4-rank-41/blob/main/lean/Lower41.lean)

</details>
