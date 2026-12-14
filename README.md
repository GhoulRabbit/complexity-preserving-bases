# The cost of preserving initial segment complexity

Zirun Nie · Qiuzhen College, Tsinghua University · 14 December 2026 · Version 1.0

[Paper (PDF)](paper.pdf) · [Paper page](https://ghoulrabbit.github.io/complexity-preserving-bases/) · [TeX source](paper.tex)

## Can a path through a computable tree preserve the a priori complexity of every prefix up to a constant?

The least upper semicomputable allowance for continuous a priori complexity is the prefix-free complexity K(n) of the length, up to an additive constant. Equivalently, an upper semicomputable allowance g works for every nonempty effectively closed class and every real exactly when the series of 2 to the power −g(n) converges. In the divergent case every oracle of PA degree exceeds the allowance by unbounded amounts on every weakly 2-generic real.

Even when the length is given, on one computable tree each path predicts infinitely many prefixes of every weakly 2-generic real at lengths where their conditional plain complexity is at least log₂ n − 1. A single low real can witness both failures. These results give negative answers to Patrick Lutz’s two constant-loss questions.

The paper also proves the Simpson–Stephan conjecture on strong f-randomness, Remark 5.10 in the journal version. For every computable f, if X is strongly f-random and Y is Martin-Löf random relative to X, then X remains strongly f-random relative to Y. The proof works for a random oracle sampled from any computable probability law.

## 给定一棵无限可计算树，能否选一条路径，使指定序列所有前缀的先验复杂度至多损失常数个比特？

两个常数损失问题的答案都是否定的。连续先验复杂度的最小上半可计算损失界恰好是长度本身的前缀自由复杂度 K(n)，允许加一个常数。对于以长度为条件的普通复杂度，即使每个长度只作一次预测，也能构造一棵树，使每条路径都在无穷多个高复杂度位置命中。另用停在有限字符串上的概率质量，去掉 Simpson 和 Stephan 关于强 f 随机性的乘积定理中的凸性假设。

## Relation to earlier work

Higuchi, Hudelson, Simpson and Yokoyama proved preservation of computable lower bounds. Here the quantity to preserve is the actual initial segment complexity. The proof reduces the loss to an allocation problem with requests at several comparable prefixes. A different allocation rule for mass stopped at finite observations gives the product theorem conjectured by Simpson and Stephan.

[Patrick Lutz, Questions](https://websites.umich.edu/pglutz/questions.html) · [Simpson and Stephan, journal version](https://doi.org/10.1016/j.apal.2015.03.001) · [Authors’ manuscript, Remark 5.11](https://sgslogic.net/t20/papers/carp.pdf#page=16) · [Higuchi et al., Section 4](https://arxiv.org/pdf/1311.0724#page=10)

## Verification and scope

The code enumerates all replies for 157 finite weight schedules, tests consistency even at interrupted requests, explores 34,863 orders of list deletions and checks the two allocation estimates with exact rational arithmetic. These are finite checks. The computability and randomness arguments are proved in the manuscript. No Lean verification is claimed.

Run `python verify.py` with Python 3.10 or later with its standard library. [Verification code](verify.py) · [Recorded output](verification.txt). To build the paper, run XeLaTeX twice on `paper.tex` with Times New Roman and TeX Gyre Termes Math installed.

Zirun Nie set the research direction. Astra, an OpenAI Codex assistant, identified the questions, developed the proofs, checked the literature, drafted the paper and wrote and ran the finite tests. This is a research preprint.

PDF SHA-256 `6a24f4b8609682119ffe0965009f0893c7efe523f88676492d3796aa10f8f49d`.

## Citation

Zirun Nie. The cost of preserving initial segment complexity. Preprint, version 1.0, 14 December 2026. https://ghoulrabbit.github.io/complexity-preserving-bases/
