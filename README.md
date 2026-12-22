<p align="center">
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="./assets/tokyo-night.svg">
  <img width="100%" src="./assets/tokyo-dusk.svg" alt="Myles · Tokyo. A commuter train crosses the river beneath Mount Fuji and Tokyo Tower.">
</picture>
</p>

<p align="center">
  <a href="https://github.com/Myles-Li?tab=repositories&amp;type=source&amp;sort=updated">Projects</a> &nbsp; · &nbsp;
  <a href="https://github.com/Myles-Li?tab=repositories&amp;q=topic%3Alean4&amp;type=source&amp;sort=updated">Lean 4</a> &nbsp; · &nbsp;
  <a href="https://github.com/Myles-Li/Cijian">Cijian</a> &nbsp; · &nbsp;
  <a href="./README.zh.md">中文</a>
</p>

I'm **Myles**, a second-year computer science student at Temple University, Japan Campus, in Tokyo. I work with Python and Java, and I'm open to AI internships and research opportunities.

## AI for math → Math for AI

I started by asking AI to tackle a hard math problem. These days I keep coming back to the reverse question. **What math could change how we build AI?**

My favorite problems take a few minutes to explain, real insight to solve, and an ordinary laptop to check.

<img src="./assets/M.svg" width="20" height="20" align="absmiddle" alt=""> &nbsp; **[Memory](https://github.com/Myles-Li/robust-latest-read)** &nbsp; A rule changes twice. Which version will the model remember?<br>
<img src="./assets/L.svg" width="20" height="20" align="absmiddle" alt=""> &nbsp; **[Learning](https://github.com/Myles-Li/adam-subspace-limits)** &nbsp; Can a model learn a new skill without losing an old one?<br>
<img src="./assets/G.svg" width="20" height="20" align="absmiddle" alt=""> &nbsp; **[Generation](https://github.com/Myles-Li/parallel-sampling-shared-choices)** &nbsp; Can words chosen in parallel still fit together?<br>
<img src="./assets/R.svg" width="20" height="20" align="absmiddle" alt=""> &nbsp; **[Reasoning](https://github.com/Myles-Li/plan-checks)** &nbsp; Can a model learn which steps can run together just by trying?<br>
<img src="./assets/S.svg" width="20" height="20" align="absmiddle" alt=""> &nbsp; **[Systems](https://github.com/Myles-Li/selective-recompute)** &nbsp; If a model skips work, will it actually run faster?

I guide the choice of problems and keep asking what the results would change in practice. Codex and other AI assistants do much of the research, coding, experimentation, Lean proofs and writing. The repositories document what’s been checked.

### Cijian · 词间

When I was learning Japanese, I wanted to review a word without leaving the app I was in. That’s how [Cijian](https://github.com/Myles-Li/Cijian) started. I built it with Codex to float offline flashcards over other Android apps. [Watch the 47-second demo](https://myles-li.github.io/Cijian/)

<details>
<summary>Why are there 41 lit windows on the train?</summary>

For my first serious attempt at AI for math, I went straight to [Left to Solve](https://lefttosolve.com/p/aist-rank-4x4-matrix-multiplication-char0) and picked a problem rated **100/100**. Can you multiply two 4×4 matrices over the rationals with 47 multiplications?

The project reached a [lower bound of 41 for exact bilinear rank](https://github.com/Myles-Li/matmul-4x4-rank-41). The question about 47 is still open. So the train has five cars with eight lit windows each, plus one for the driver.

[*I need someone to Lean on.*](https://github.com/Myles-Li/matmul-4x4-rank-41/blob/main/lean/Lower41.lean)

</details>
