<picture>
  <source media="(max-width: 740px)" srcset="./assets/profile/research-sky-small.svg">
  <img width="100%" src="./assets/profile/research-sky.svg" alt="Myles · AI Research">
</picture>

<p align="center"><a href="https://github.com/Myles-Li"><picture><source media="(prefers-color-scheme: dark)" width="76" srcset="./assets/profile/back-link-en.svg#night"><img width="76" src="./assets/profile/back-link-en.svg" alt="Profile"></picture></a><a href="./AI-Research.zh.md"><picture><source media="(prefers-color-scheme: dark)" width="59" srcset="./assets/profile/lang-link-en.svg#night"><img width="59" src="./assets/profile/lang-link-en.svg" alt="中文"></picture></a></p>

### Which position did attention miss?

A model should see a known interval of text. If one position is missing or added, can we find it among 65,536 positions from just 11 numbers?

In this test, yes. We give each position a code and set the attention scores to zero. The output is then an average. If numerical error is small enough, the difference from the expected average identifies the position.

[Try one row](https://github.com/Myles-AI-Research/attention-visibility#try-one-row) · [PDF](https://github.com/Myles-AI-Research/attention-visibility/blob/main/manuscript/paper.pdf) · [Lean](https://github.com/Myles-AI-Research/attention-visibility/blob/main/checks/Contract.lean)

## 32 research questions

<details>
<summary><strong>Model architecture and memory</strong> · 8</summary>

- How often can a residual mixer read its latest write?<br>
  [Repo](https://github.com/Myles-AI-Research/residual-freshness) · [PDF](https://github.com/Myles-AI-Research/residual-freshness/blob/main/paper.pdf) · [Lean](https://github.com/Myles-AI-Research/residual-freshness/blob/main/formal/Freshness.lean)

- Can noisy attention retrieve the latest update?<br>
  [Repo](https://github.com/Myles-AI-Research/robust-latest-read) · [PDF](https://github.com/Myles-AI-Research/robust-latest-read/blob/main/paper.pdf) · [Lean](https://github.com/Myles-AI-Research/robust-latest-read/blob/main/Blocks.lean)

- How wide must linear memory be to keep the first symbol as reliably as possible?<br>
  [Repo](https://github.com/Myles-AI-Research/first-symbol-memory) · [PDF](https://github.com/Myles-AI-Research/first-symbol-memory/blob/main/output/pdf/first-symbol.pdf) · [Lean](https://github.com/Myles-AI-Research/first-symbol-memory/blob/main/Memory.lean)

- How many records survive a noisy memory lookup?<br>
  [Repo](https://github.com/Myles-AI-Research/single-score-memory) · [PDF](https://github.com/Myles-AI-Research/single-score-memory/blob/main/paper.pdf) · [Lean](https://github.com/Myles-AI-Research/single-score-memory/blob/main/Memory.lean)

- Can softmax keep alternatives alive until a late query?<br>
  [Repo](https://github.com/Myles-AI-Research/softmax-branch-survival) · [PDF](https://github.com/Myles-AI-Research/softmax-branch-survival/blob/main/paper/paper.pdf) · [Lean](https://github.com/Myles-AI-Research/softmax-branch-survival/blob/main/lean/Actual.lean)

- Do short-list tests predict what attention misses in long texts?<br>
  [Repo](https://github.com/Myles-AI-Research/short-menu-attention) · [PDF](https://github.com/Myles-AI-Research/short-menu-attention/blob/main/paper.pdf) · [Lean](https://github.com/Myles-AI-Research/short-menu-attention/blob/main/Batches.lean)

- When does splitting a softmax improve prediction?<br>
  [Repo](https://github.com/Myles-AI-Research/shared-softmax-kl) · [PDF](https://github.com/Myles-AI-Research/shared-softmax-kl/blob/main/paper.pdf) · [Lean](https://github.com/Myles-AI-Research/shared-softmax-kl/blob/main/Shared.lean)

- How much memory does one prediction need if data can be revisited?<br>
  [Repo](https://github.com/Myles-AI-Research/query-replay) · [PDF](https://github.com/Myles-AI-Research/query-replay/blob/main/paper.pdf) · [Lean](https://github.com/Myles-AI-Research/query-replay/blob/main/Bounds.lean)

</details>

<details>
<summary><strong>Training and parameter updates</strong> · 8</summary>

- Can another neuron help even when the best error is never attained?<br>
  [Repo](https://github.com/Myles-AI-Research/jr313-lean) · [PDF](https://github.com/Myles-AI-Research/jr313-lean/blob/main/JR313.pdf) · [Lean](https://github.com/Myles-AI-Research/jr313-lean/blob/main/JR313.lean)

- Can a compressed Adam checkpoint fail several steps after restart?<br>
  [Repo](https://github.com/Myles-AI-Research/adam-restart-precision) · [PDF](https://github.com/Myles-AI-Research/adam-restart-precision/blob/main/manuscript/paper.pdf) · [Lean](https://github.com/Myles-AI-Research/adam-restart-precision/blob/main/formal/Adam.lean)

- Can a change of coordinates preserve earlier predictions during Adam training?<br>
  [Repo](https://github.com/Myles-AI-Research/adam-subspace-limits) · [PDF](https://github.com/Myles-AI-Research/adam-subspace-limits/blob/main/paper.pdf) · [Lean](https://github.com/Myles-AI-Research/adam-subspace-limits/blob/main/Limits.lean)

- What rank does a merged LoRA need to preserve each task?<br>
  [Repo](https://github.com/Myles-AI-Research/lora-merge-capacity) · [PDF](https://github.com/Myles-AI-Research/lora-merge-capacity/blob/main/note.pdf) · [Lean](https://github.com/Myles-AI-Research/lora-merge-capacity/blob/main/Capacity.lean)

- Can partial activations rule out a new neuron?<br>
  [Repo](https://github.com/Myles-AI-Research/ridge-gains) · [PDF](https://github.com/Myles-AI-Research/ridge-gains/blob/main/output/pdf/ridge-gains.pdf) · [Lean](https://github.com/Myles-AI-Research/ridge-gains/blob/main/lean/Ridge/Gap.lean)

- How many rollouts can GRPO save without changing its mean update?<br>
  [Repo](https://github.com/Myles-AI-Research/grpo-rollout-limits) · [PDF](https://github.com/Myles-AI-Research/grpo-rollout-limits/blob/main/paper.pdf) · [Lean](https://github.com/Myles-AI-Research/grpo-rollout-limits/blob/main/Limits.lean)

- How do MaxRL weights trade bias against update noise?<br>
  [Repo](https://github.com/Myles-AI-Research/centered-maxrl-weights) · [PDF](https://github.com/Myles-AI-Research/centered-maxrl-weights/blob/main/paper/paper.pdf) · [Lean](https://github.com/Myles-AI-Research/centered-maxrl-weights/blob/main/formal/Centered.lean)

- With just a few bits about the input, is the reordered output the best training target?<br>
  [Repo](https://github.com/Myles-AI-Research/bounded-training-targets) · [PDF](https://github.com/Myles-AI-Research/bounded-training-targets/blob/main/paper.pdf) · [Lean](https://github.com/Myles-AI-Research/bounded-training-targets/blob/main/Hints.lean)

</details>

<details>
<summary><strong>Inference and deployment</strong> · 6</summary>

- How much communication does exact top-p sampling need across shards?<br>
  [Repo](https://github.com/Myles-AI-Research/sharded-nucleus-sampling) · [PDF](https://github.com/Myles-AI-Research/sharded-nucleus-sampling/blob/main/output/pdf/nucleus.pdf) · [Lean](https://github.com/Myles-AI-Research/sharded-nucleus-sampling/blob/main/Core.lean)

- Can co-activation counts tell us where to place MoE experts?<br>
  [Repo](https://github.com/Myles-AI-Research/moe-placement-regret) · [PDF](https://github.com/Myles-AI-Research/moe-placement-regret/blob/main/paper.pdf) · [Lean](https://github.com/Myles-AI-Research/moe-placement-regret/blob/main/Placement.lean)

- When does sign feedback make MoE routing less balanced?<br>
  [Repo](https://github.com/Myles-AI-Research/grouped-moe-sign-feedback) · [PDF](https://github.com/Myles-AI-Research/grouped-moe-sign-feedback/blob/main/manuscript/paper.pdf) · [Lean](https://github.com/Myles-AI-Research/grouped-moe-sign-feedback/blob/main/Amplification.lean)

- How often can a verifier reuse a proposed token given only a short label?<br>
  [Repo](https://github.com/Myles-AI-Research/finite-label-selection) · [PDF](https://github.com/Myles-AI-Research/finite-label-selection/blob/main/paper/output/pdf/finite-labels-en.pdf) · [Lean](https://github.com/Myles-AI-Research/finite-label-selection/blob/main/lean/FiniteLabels.lean)

- How much dependence can a shared choice preserve in parallel sampling?<br>
  [Repo](https://github.com/Myles-AI-Research/parallel-sampling-shared-choices) · [PDF](https://github.com/Myles-AI-Research/parallel-sampling-shared-choices/blob/main/paper.pdf) · [Lean](https://github.com/Myles-AI-Research/parallel-sampling-shared-choices/blob/main/Choices.lean)

- Which computations can be skipped without changing the result?<br>
  [Repo](https://github.com/Myles-AI-Research/selective-recompute) · [PDF](https://github.com/Myles-AI-Research/selective-recompute/blob/main/note.pdf) · [Lean](https://github.com/Myles-AI-Research/selective-recompute/blob/main/Watch.lean)

</details>

<details>
<summary><strong>Verification and distillation</strong> · 4</summary>

- Can a few output values reveal a missing or extra attention key?<br>
  [Repo](https://github.com/Myles-AI-Research/attention-visibility) · [PDF](https://github.com/Myles-AI-Research/attention-visibility/blob/main/manuscript/paper.pdf) · [Lean](https://github.com/Myles-AI-Research/attention-visibility/blob/main/checks/Contract.lean)

- When tokenizers differ, does distillation compare the same span of text?<br>
  [Repo](https://github.com/Myles-AI-Research/distillation-span-audit) · [PDF](https://github.com/Myles-AI-Research/distillation-span-audit/blob/main/paper/paper.pdf) · [Lean](https://github.com/Myles-AI-Research/distillation-span-audit/blob/main/lean/Alignment.lean)

- How many fixed unmasking orders can certify an adaptive policy?<br>
  [Repo](https://github.com/Myles-AI-Research/masked-order-audit) · [PDF](https://github.com/Myles-AI-Research/masked-order-audit/blob/main/paper.pdf) · [Lean](https://github.com/Myles-AI-Research/masked-order-audit/blob/main/Audit.lean)

- How accurately can a few extra bytes estimate tail probability at a new temperature?<br>
  [Repo](https://github.com/Myles-AI-Research/softmax-tail-mass) · [PDF](https://github.com/Myles-AI-Research/softmax-tail-mass/blob/main/paper.pdf) · [Lean](https://github.com/Myles-AI-Research/softmax-tail-mass/blob/main/Bounds.lean)

</details>

<details>
<summary><strong>Information and decisions</strong> · 6</summary>

- How much failure data should an agent keep to choose its first move after a skill upgrade?<br>
  [Repo](https://github.com/Myles-AI-Research/failure-records) · [PDF](https://github.com/Myles-AI-Research/failure-records/blob/main/manuscript/paper.pdf) · [Lean](https://github.com/Myles-AI-Research/failure-records/blob/main/formal/Proofs.lean)

- Can serial trials reveal the shortest parallel schedule?<br>
  [Repo](https://github.com/Myles-AI-Research/plan-checks) · [PDF](https://github.com/Myles-AI-Research/plan-checks/blob/main/paper.pdf) · [Lean](https://github.com/Myles-AI-Research/plan-checks/blob/main/Proof.lean)

- How many noisy links must be checked to count distinct sources?<br>
  [Repo](https://github.com/Myles-AI-Research/source-count-audits) · [PDF](https://github.com/Myles-AI-Research/source-count-audits/blob/main/paper.pdf) · [Lean](https://github.com/Myles-AI-Research/source-count-audits/blob/main/proof/Anchor.lean)

- If first names and surnames match separately, do the lists share a full name?<br>
  [Repo](https://github.com/Myles-AI-Research/shared-witness-or-codes) · [PDF](https://github.com/Myles-AI-Research/shared-witness-or-codes/blob/main/paper.pdf) · [Lean](https://github.com/Myles-AI-Research/shared-witness-or-codes/blob/main/Pairing.lean)

- Can noisy results from short sequences of shuffles teach a model to perform longer ones?<br>
  [Repo](https://github.com/Myles-AI-Research/robust-permutation-composition) · [PDF](https://github.com/Myles-AI-Research/robust-permutation-composition/blob/main/paper.pdf) · [Lean](https://github.com/Myles-AI-Research/robust-permutation-composition/blob/main/Core.lean)

- Can adaptive sampling make an unbiased estimate of a weighted mean more accurate?<br>
  [Repo](https://github.com/Myles-AI-Research/unbiased-weighted-summation) · [PDF](https://github.com/Myles-AI-Research/unbiased-weighted-summation/blob/main/paper.pdf) · [Lean](https://github.com/Myles-AI-Research/unbiased-weighted-summation/blob/main/Proof.lean)

</details>

I work with Codex and other AI assistants on the math, code and writing. The Lean links go to individual proof files. Each repository explains what was verified.

<p align="center"><a href="https://myles-li.github.io/Myles-Li/atlas.html#projects"><picture><source media="(prefers-color-scheme: dark)" width="154" srcset="./assets/profile/all-link-en.svg#night"><img width="154" src="./assets/profile/all-link-en.svg" alt="Explore all projects"></picture></a></p>
