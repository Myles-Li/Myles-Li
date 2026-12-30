<picture>
  <source media="(max-width: 740px)" srcset="./assets/profile/research-sky-small-zh.svg">
  <img width="100%" src="./assets/profile/research-sky-zh.svg" alt="Myles · AI 研究">
</picture>

<p align="center"><a href="https://github.com/Myles-Li/Myles-Li/blob/main/README.zh.md"><picture><source media="(prefers-color-scheme: dark)" width="94" srcset="./assets/profile/back-link-zh.svg#night"><img width="94" src="./assets/profile/back-link-zh.svg" alt="个人主页"></picture></a><a href="./AI-Research.md"><picture><source media="(prefers-color-scheme: dark)" width="82" srcset="./assets/profile/lang-link-zh.svg#night"><img width="82" src="./assets/profile/lang-link-zh.svg" alt="English"></picture></a></p>

### 注意力漏看了哪里？

在 65,536 个位置里，模型多看或漏看了一个。只读输出里的 11 个数，能找出是哪一个吗？

在这个测试里可以。我们事先知道哪一段应该可见。给每个位置编上码，再把注意力分数设为零，输出就是可见位置的编码均值。只要数值误差足够小，比较实际均值和预期均值就能定位。

[查看测试代码](https://github.com/Myles-AI-Research/attention-visibility#try-one-row) · [PDF](https://github.com/Myles-AI-Research/attention-visibility/blob/main/manuscript/paper.pdf) · [Lean](https://github.com/Myles-AI-Research/attention-visibility/blob/main/checks/Contract.lean)

## 32 个研究问题

<details>
<summary><strong>模型架构与记忆</strong> · 8</summary>

- 残差网络能持续读到最新写入的信息吗？<br>
  [仓库](https://github.com/Myles-AI-Research/residual-freshness) · [PDF](https://github.com/Myles-AI-Research/residual-freshness/blob/main/paper.pdf) · [Lean](https://github.com/Myles-AI-Research/residual-freshness/blob/main/formal/Freshness.lean)

- 带噪声的注意力能找回最近一次更新吗？<br>
  [仓库](https://github.com/Myles-AI-Research/robust-latest-read) · [PDF](https://github.com/Myles-AI-Research/robust-latest-read/blob/main/paper.pdf) · [Lean](https://github.com/Myles-AI-Research/robust-latest-read/blob/main/Blocks.lean)

- 线性记忆需要多宽，才能尽量可靠地记住第一个符号？<br>
  [仓库](https://github.com/Myles-AI-Research/first-symbol-memory) · [PDF](https://github.com/Myles-AI-Research/first-symbol-memory/blob/main/output/pdf/first-symbol.pdf) · [Lean](https://github.com/Myles-AI-Research/first-symbol-memory/blob/main/Memory.lean)

- 当查询有误差时，联想记忆还能存多少条记录？<br>
  [仓库](https://github.com/Myles-AI-Research/single-score-memory) · [PDF](https://github.com/Myles-AI-Research/single-score-memory/blob/main/paper.pdf) · [Lean](https://github.com/Myles-AI-Research/single-score-memory/blob/main/Memory.lean)

- 模型要到很晚才知道该选哪条路，备选还能保留多久？<br>
  [仓库](https://github.com/Myles-AI-Research/softmax-branch-survival) · [PDF](https://github.com/Myles-AI-Research/softmax-branch-survival/blob/main/paper/paper.pdf) · [Lean](https://github.com/Myles-AI-Research/softmax-branch-survival/blob/main/lean/Actual.lean)

- 短列表里总选对，到了长文还会漏掉重要段落吗？<br>
  [仓库](https://github.com/Myles-AI-Research/short-menu-attention) · [PDF](https://github.com/Myles-AI-Research/short-menu-attention/blob/main/paper.pdf) · [Lean](https://github.com/Myles-AI-Research/short-menu-attention/blob/main/Batches.lean)

- 把一个 softmax 拆成多个，什么时候能让预测更准？<br>
  [仓库](https://github.com/Myles-AI-Research/shared-softmax-kl) · [PDF](https://github.com/Myles-AI-Research/shared-softmax-kl/blob/main/paper.pdf) · [Lean](https://github.com/Myles-AI-Research/shared-softmax-kl/blob/main/Shared.lean)

- 如果能回看原始数据，做一次预测还需要记住多少信息？<br>
  [仓库](https://github.com/Myles-AI-Research/query-replay) · [PDF](https://github.com/Myles-AI-Research/query-replay/blob/main/paper.pdf) · [Lean](https://github.com/Myles-AI-Research/query-replay/blob/main/Bounds.lean)

</details>

<details>
<summary><strong>训练与参数更新</strong> · 8</summary>

- 最优解取不到时，多一个神经元还能降低误差下界吗？<br>
  [仓库](https://github.com/Myles-AI-Research/jr313-lean) · [PDF](https://github.com/Myles-AI-Research/jr313-lean/blob/main/JR313.pdf) · [Lean](https://github.com/Myles-AI-Research/jr313-lean/blob/main/JR313.lean)

- 压缩 Adam 检查点造成的误差，会不会到恢复训练几步后才显现？<br>
  [仓库](https://github.com/Myles-AI-Research/adam-restart-precision) · [PDF](https://github.com/Myles-AI-Research/adam-restart-precision/blob/main/manuscript/paper.pdf) · [Lean](https://github.com/Myles-AI-Research/adam-restart-precision/blob/main/formal/Adam.lean)

- 换一套坐标，能让 Adam 训练保留旧任务的预测吗？<br>
  [仓库](https://github.com/Myles-AI-Research/adam-subspace-limits) · [PDF](https://github.com/Myles-AI-Research/adam-subspace-limits/blob/main/paper.pdf) · [Lean](https://github.com/Myles-AI-Research/adam-subspace-limits/blob/main/Limits.lean)

- 把多个 LoRA 合并后，秩至少要多大才能兼顾各项任务？<br>
  [仓库](https://github.com/Myles-AI-Research/lora-merge-capacity) · [PDF](https://github.com/Myles-AI-Research/lora-merge-capacity/blob/main/note.pdf) · [Lean](https://github.com/Myles-AI-Research/lora-merge-capacity/blob/main/Capacity.lean)

- 能否只看部分激活值，就排除不值得添加的神经元？<br>
  [仓库](https://github.com/Myles-AI-Research/ridge-gains) · [PDF](https://github.com/Myles-AI-Research/ridge-gains/blob/main/output/pdf/ridge-gains.pdf) · [Lean](https://github.com/Myles-AI-Research/ridge-gains/blob/main/lean/Ridge/Gap.lean)

- 保持平均更新不变时，GRPO 最多能少生成多少条回答？<br>
  [仓库](https://github.com/Myles-AI-Research/grpo-rollout-limits) · [PDF](https://github.com/Myles-AI-Research/grpo-rollout-limits/blob/main/paper.pdf) · [Lean](https://github.com/Myles-AI-Research/grpo-rollout-limits/blob/main/Limits.lean)

- 生成次数固定时，怎样权衡 MaxRL 更新的偏差和噪声？<br>
  [仓库](https://github.com/Myles-AI-Research/centered-maxrl-weights) · [PDF](https://github.com/Myles-AI-Research/centered-maxrl-weights/blob/main/paper/paper.pdf) · [Lean](https://github.com/Myles-AI-Research/centered-maxrl-weights/blob/main/formal/Centered.lean)

- 只给几比特输入提示，直接预测重排结果是最好的训练目标吗？<br>
  [仓库](https://github.com/Myles-AI-Research/bounded-training-targets) · [PDF](https://github.com/Myles-AI-Research/bounded-training-targets/blob/main/paper.pdf) · [Lean](https://github.com/Myles-AI-Research/bounded-training-targets/blob/main/Hints.lean)

</details>

<details>
<summary><strong>推理与部署</strong> · 6</summary>

- 词表分散在多张卡上，精确采样一个词元要交换多少信息？<br>
  [仓库](https://github.com/Myles-AI-Research/sharded-nucleus-sampling) · [PDF](https://github.com/Myles-AI-Research/sharded-nucleus-sampling/blob/main/output/pdf/nucleus.pdf) · [Lean](https://github.com/Myles-AI-Research/sharded-nucleus-sampling/blob/main/Core.lean)

- 只统计哪些专家经常一起工作，够不够安排它们的位置？<br>
  [仓库](https://github.com/Myles-AI-Research/moe-placement-regret) · [PDF](https://github.com/Myles-AI-Research/moe-placement-regret/blob/main/paper.pdf) · [Lean](https://github.com/Myles-AI-Research/moe-placement-regret/blob/main/Placement.lean)

- 按负载增减路由分数，何时反而让专家分配更失衡？<br>
  [仓库](https://github.com/Myles-AI-Research/grouped-moe-sign-feedback) · [PDF](https://github.com/Myles-AI-Research/grouped-moe-sign-feedback/blob/main/manuscript/paper.pdf) · [Lean](https://github.com/Myles-AI-Research/grouped-moe-sign-feedback/blob/main/Amplification.lean)

- 只看简短标签，验证器还能复用多大比例的候选词元？<br>
  [仓库](https://github.com/Myles-AI-Research/finite-label-selection) · [PDF](https://github.com/Myles-AI-Research/finite-label-selection/blob/main/paper/output/pdf/finite-labels-en.pdf) · [Lean](https://github.com/Myles-AI-Research/finite-label-selection/blob/main/lean/FiniteLabels.lean)

- 并行生成多个位置时，共享的随机选择能协调多少依赖？<br>
  [仓库](https://github.com/Myles-AI-Research/parallel-sampling-shared-choices) · [PDF](https://github.com/Myles-AI-Research/parallel-sampling-shared-choices/blob/main/paper.pdf) · [Lean](https://github.com/Myles-AI-Research/parallel-sampling-shared-choices/blob/main/Choices.lean)

- 输入变化后，哪些计算能安全跳过而不改变结果？<br>
  [仓库](https://github.com/Myles-AI-Research/selective-recompute) · [PDF](https://github.com/Myles-AI-Research/selective-recompute/blob/main/note.pdf) · [Lean](https://github.com/Myles-AI-Research/selective-recompute/blob/main/Watch.lean)

</details>

<details>
<summary><strong>核验与蒸馏</strong> · 4</summary>

- 只看几个输出值，能找出注意力多看或漏看的位置吗？<br>
  [仓库](https://github.com/Myles-AI-Research/attention-visibility) · [PDF](https://github.com/Myles-AI-Research/attention-visibility/blob/main/manuscript/paper.pdf) · [Lean](https://github.com/Myles-AI-Research/attention-visibility/blob/main/checks/Contract.lean)

- 两个模型分词不同，蒸馏时比较的是同一段文字吗？<br>
  [仓库](https://github.com/Myles-AI-Research/distillation-span-audit) · [PDF](https://github.com/Myles-AI-Research/distillation-span-audit/blob/main/paper/paper.pdf) · [Lean](https://github.com/Myles-AI-Research/distillation-span-audit/blob/main/lean/Alignment.lean)

- 检查多少种固定填词顺序，才能约束动态选择顺序的误差？<br>
  [仓库](https://github.com/Myles-AI-Research/masked-order-audit) · [PDF](https://github.com/Myles-AI-Research/masked-order-audit/blob/main/paper.pdf) · [Lean](https://github.com/Myles-AI-Research/masked-order-audit/blob/main/Audit.lean)

- 温度变了，额外几字节能把尾部总概率估得多准？<br>
  [仓库](https://github.com/Myles-AI-Research/softmax-tail-mass) · [PDF](https://github.com/Myles-AI-Research/softmax-tail-mass/blob/main/paper.pdf) · [Lean](https://github.com/Myles-AI-Research/softmax-tail-mass/blob/main/Bounds.lean)

</details>

<details>
<summary><strong>信息与决策</strong> · 6</summary>

- 学会新技能后要选对第一步，智能体事先得保留多少失败信息？<br>
  [仓库](https://github.com/Myles-AI-Research/failure-records) · [PDF](https://github.com/Myles-AI-Research/failure-records/blob/main/manuscript/paper.pdf) · [Lean](https://github.com/Myles-AI-Research/failure-records/blob/main/formal/Proofs.lean)

- 只看串行试验，怎样找出可以并行的最短计划？<br>
  [仓库](https://github.com/Myles-AI-Research/plan-checks) · [PDF](https://github.com/Myles-AI-Research/plan-checks/blob/main/paper.pdf) · [Lean](https://github.com/Myles-AI-Research/plan-checks/blob/main/Proof.lean)

- 记录间的关联有错，最少复核多少对才能估计来源数量？<br>
  [仓库](https://github.com/Myles-AI-Research/source-count-audits) · [PDF](https://github.com/Myles-AI-Research/source-count-audits/blob/main/paper.pdf) · [Lean](https://github.com/Myles-AI-Research/source-count-audits/blob/main/proof/Anchor.lean)

- 两张名单里的姓和名分别都对得上，怎样判断有没有相同的全名？<br>
  [仓库](https://github.com/Myles-AI-Research/shared-witness-or-codes) · [PDF](https://github.com/Myles-AI-Research/shared-witness-or-codes/blob/main/paper.pdf) · [Lean](https://github.com/Myles-AI-Research/shared-witness-or-codes/blob/main/Pairing.lean)

- 只看到有错的短序列结果，能学会执行更长的重排指令吗？<br>
  [仓库](https://github.com/Myles-AI-Research/robust-permutation-composition) · [PDF](https://github.com/Myles-AI-Research/robust-permutation-composition/blob/main/paper.pdf) · [Lean](https://github.com/Myles-AI-Research/robust-permutation-composition/blob/main/Core.lean)

- 根据前几次回答选择下一项，能让加权平均的无偏估计更准吗？<br>
  [仓库](https://github.com/Myles-AI-Research/unbiased-weighted-summation) · [PDF](https://github.com/Myles-AI-Research/unbiased-weighted-summation/blob/main/paper.pdf) · [Lean](https://github.com/Myles-AI-Research/unbiased-weighted-summation/blob/main/Proof.lean)

</details>

推导、编程和写作都有 Codex 等 AI 助手参与。Lean 链接指向具体的证明文件，核验范围见各项目的说明。

<p align="center"><a href="https://myles-li.github.io/Myles-Li/atlas.html?lang=zh#projects"><picture><source media="(prefers-color-scheme: dark)" width="129" srcset="./assets/profile/all-link-zh.svg#night"><img width="129" src="./assets/profile/all-link-zh.svg" alt="查看全部项目"></picture></a></p>
