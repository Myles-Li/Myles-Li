// The figures illustrate selected results. Each points to its own evidence,
// with a fixed version for reproducibility and a separate, live project link.
export const exhibits = [
  {
    id: 'attention', load: () => import('./attention.js'),
    icon: '<circle cx="12" cy="12" r="8.5" stroke-dasharray="1 3.45"/><circle cx="12" cy="12" r="4"/><circle cx="18" cy="6" r="1.8" fill="currentColor"/>',
    name: ['Attention', '注意力'], field: ['AI · Attention visibility', 'AI · 注意力可见性'],
    title: ['Which star did the model miss?', '模型漏看了哪颗星？'],
    hint: ['Hide one of the 64 stars. The decoder sees only five averages. What if you hide two?',
           '点一下，藏起 64 颗星中的一颗。解码器只能看到五个平均值。再藏一颗呢？'],
    scope: ['With at most one missing or extra position and a nonempty visible set, Lean checks that decoding works when the interval length times the largest coordinate error is below 1/6. Here the averages are simulated. Real hardware needs its own error measurements.',
            '可见位置非空、至多漏看或多看一个位置，且区间长度乘以最大坐标误差小于 1/6 时，Lean 核验了解码结果的正确性。这里用的是模拟均值，实际硬件上的误差需要另测。'],
    repo: 'Myles-AI-Research/attention-visibility', rev: 'v1.0.0',
    lean: 'formal/Decode.lean#L155',
    credit: 'Attention Visibility contributors. Locating Visibility Errors in Low-Precision Attention. v1.0.0.'
  },
  {
    id: 'memory', load: () => import('./memory.js'),
    icon: '<ellipse cx="9" cy="12" rx="6" ry="9" transform="rotate(30 9 12)"/><ellipse cx="15" cy="12" rx="6" ry="9" transform="rotate(30 15 12)"/>',
    name: ['Memory', '记忆'], field: ['AI · Linear memory', 'AI · 线性记忆'],
    title: ['Can you still read the first sign?', '还能认出第一个符号吗？'],
    hint: ['Flip the later signs, then the first. Add noise and see when an extra memory slot helps.',
           '先反转后面的符号，再反转第一位。慢慢加大噪声，看看多一格记忆什么时候会有用。'],
    scope: ['Both displays use the same weights. In the paper’s nonexpansive linear model, for T ≥ 3 with positive optimal margin, even a little noise raises the minimum dimension for the optimum from T to T + 1. Lean checks this width result. The dials compare two examples.',
            '两个表盘对应的模型使用同一组权重。论文研究的非扩张线性模型中，若 T ≥ 3 且最优判别裕量为正，哪怕只有微小噪声，达到最优所需的最低维度也会从 T 升至 T + 1。Lean 核验了这一结论。表盘只比较两种具体构造。'],
    repo: 'Myles-AI-Research/first-symbol-memory', rev: 'f3ff9615dfecece6607e22fda7bd03a38d0881a6',
    pdf: 'output/pdf/first-symbol.pdf', lean: 'Memory.lean#L1940',
    credit: 'first-symbol-memory contributors. Remembering the First Symbol with Nonexpansive Linear Recurrences. Revision 2.'
  },
  {
    id: 'scan', load: () => import('./scan.js'),
    icon: '<path d="M2 5h20M2 12h20M2 19h20"/><path d="M6 3v4m10 3v4M9 17v4" stroke-width="3"/>',
    name: ['Scan', '扫描'], field: ['Computer science · Finite-state scans', '计算机科学 · 有限状态扫描'],
    title: ['Edit one line. Which outputs change?', '改一行，哪些输出会变？'],
    hint: ['Blue marks changes inside the machine. Gold marks changes a reader can see. Move the edit down the log.',
           '蓝色标出机器内部状态的变化，金色标出读者看到的变化。试着把改动移到后面几行。'],
    scope: ['The figure recomputes all 32 rows. Lean checks that the reporting algorithm returns exactly the same changes in the same order. The performance bounds are argued in the paper. This example does not time the C++ implementation.',
            '演示逐行重算 32 行。Lean 核验了论文算法按顺序报告的变化与重算结果一致。运行开销的推导见论文，这里没有对 C++ 实现做性能测试。'],
    repo: 'Myles-CS-Research/output-sensitive-transducers', rev: 'v1.0.0', translated: true,
    lean: 'lean/Accept.lean#L34',
    credit: 'Reporting Changed Outputs of Finite-State Scans. v1.0.0.'
  },
  {
    id: 'loops', load: () => import('./loops.js'),
    icon: '<rect x="3.5" y="3.5" width="17" height="17" rx="2"/><path d="M9 4v16m6-16v16M4 9h16M4 15h16"/><rect x="10" y="10" width="4" height="4" fill="currentColor"/>',
    name: ['Loopover', '拼图'], field: ['Mathematics · Loopover NRG', '数学 · Loopover NRG'],
    title: ['Can you put all 16 tiles back in order?', '能把 16 格排回原位吗？'],
    hint: ['Slide the row or column holding 1. Tiles wrap around. Try a board yourself or follow its 39 moves.',
           '每次只移动数字 1 所在的行或列，移出边缘的方块会从另一端回来。自己试一局，或跟着走完 39 步。'],
    scope: ['The 40 boards come from the project’s enumeration. A replay checks a path to the goal. A separate Lean proof gives a 39-move lower bound for one witness. The upper bound for every board still depends on the completeness of the external enumeration.',
            '这 40 局取自项目的枚举结果。回放可以核对每条路线确实能复原。Lean 另证了其中一个局面至少要走 39 步。所有局面都能在 39 步内复原这一结论，仍依赖外部枚举没有遗漏。'],
    repo: 'Myles-Math-Research/loopover-nrg-4x4', rev: 'f50b20af5269d3e7a5a0bdf6cea0e7ce064636a3',
    lean: 'verification/Lower39.lean#L9',
    credit: 'Loopover NRG 4x4 contributors. God’s number for 4 × 4 Loopover NRG. f50b20a.'
  },
  {
    id: 'kerr', load: () => import('./kerr.js'),
    icon: '<g transform="rotate(-26 12 12)"><circle cx="12" cy="12" r="7.5"/><ellipse cx="12" cy="12" rx="11.5" ry="2.5"/></g>',
    name: ['Kerr', '黑洞'], field: ['Physics · Kerr shadow', '物理 · Kerr 黑洞阴影'],
    title: ['How does spin reshape a shadow?', '黑洞旋转，影子会怎么变？'],
    hint: ['Hold the viewing angle fixed and change the spin. The dashed circle marks a nonrotating black hole of the same mass.',
           '固定视角，拖动自旋滑块。虚线圆是同质量的黑洞在不旋转时的阴影。'],
    scope: ['In the Kerr model at fixed mass and inclination, Lean checks that the shadow area strictly decreases with spin magnitude. The full light-ray argument is in the paper. The glow outlines a calculated boundary, not an image of emitted light.',
            '在 Kerr 模型中固定质量和倾角，Lean 核验了阴影面积随自旋大小严格递减的结论。完整的光线路径论证见论文。这里的光晕用来标记计算出的边界，不表示实际亮度。'],
    repo: 'Myles-Physics-Research/kerr-shadow-geometry', rev: 'v1.0.0',
    lean: 'lean/Kerr/Spin.lean#L123',
    credit: 'Disk geometry and area bounds for Kerr black hole shadows. v1.0.0.'
  }
]
