# The cost of preserving initial segment complexity

Zirun Nie · Qiuzhen College, Tsinghua University · 14 December 2026 · Version 2.0

[Paper (PDF)](paper.pdf) · [Paper page](https://ghoulrabbit.github.io/complexity-preserving-bases/) · [TeX source](paper.tex) · [First version](https://github.com/GhoulRabbit/complexity-preserving-bases/tree/1d844cf777854adbf54cbe14efc6ba17c95aa2ed) · [First PDF](https://github.com/GhoulRabbit/complexity-preserving-bases/blob/1d844cf777854adbf54cbe14efc6ba17c95aa2ed/paper.pdf)

## Can a path through a computable tree preserve the a priori complexity of every prefix up to a constant?

The least upper semicomputable allowance for continuous a priori complexity is the prefix-free complexity K(n) of the length, up to an additive constant. Equivalently, an upper semicomputable allowance g works for every nonempty effectively closed class and every real exactly when the series of 2 to the power −g(n) converges. In the divergent case every oracle of PA degree exceeds the allowance by unbounded amounts on every weakly 2-generic real.

For prefix-free complexity conditional on length n, the same criterion holds. For conditional plain complexity the threshold is different. Among allowances log₂ n + c log₂ log₂ n up to bounded changes, prefix-free programs require c > 1 and plain programs require c > 2. Both endpoints fail. The weighted sum of (1 + floor(log₂ n)) · 2 to the power −g(n) being finite is sufficient in the plain case.

There is no least plain allowance, even up to additive constants. Two computable allowances can work separately while their pointwise minimum fails. The proof uses only two input lengths at a time. Sections 6–9 give the new results of Version 2. The two constant-loss questions of Patrick Lutz have negative answers.

The paper also proves the Simpson–Stephan conjecture on strong f-randomness, Remark 5.10 in the journal version. For every computable f, if X is strongly f-random and Y is Martin-Löf random relative to X, then X remains strongly f-random relative to Y. The proof works for a random oracle sampled from any computable probability law.

## 给定一棵无限可计算树，能否选一条路径，使指定序列所有前缀的先验复杂度至多损失常数个比特？

给定长度 n 后，条件前缀自由复杂度与连续先验复杂度有相同的精确保留条件。允许损失 log₂ n + c log₂ log₂ n 比特（忽略加法常数）时，前缀自由复杂度要求 c > 1，条件普通复杂度要求 c > 2，两个端点都失败。普通复杂度没有最优误差界。两条可计算的误差界可以各自成立，逐点取较小值却会失败。第 6 至 9 节为第二版新增结果。文末证明了 Simpson 和 Stephan 关于强 f 随机性的猜想。

## Relation to earlier work

Higuchi, Hudelson, Simpson and Yokoyama proved preservation of computable lower bounds. Here we seek to preserve the actual complexity of every prefix. For conditional plain complexity the proof prices competing descriptions and uses elimination tournaments to combine several input and program lengths on a single branch. A separate argument with mass stopped at finite observations gives the product theorem conjectured by Simpson and Stephan.

[Patrick Lutz, Questions](https://websites.umich.edu/pglutz/questions.html) · [Simpson and Stephan, journal version](https://doi.org/10.1016/j.apal.2015.03.001) · [Authors’ manuscript, Remark 5.11](https://sgslogic.net/t20/papers/carp.pdf#page=16) · [Higuchi et al., Section 4](https://arxiv.org/pdf/1311.0724#page=10) · [Azar, Naor and Rom](https://doi.org/10.1006/jagm.1995.1008) · [Aspnes et al.](https://doi.org/10.1145/258128.258201)

## Verification and scope

The script checks 3,338 complete runs of the cell strategy, 7,120 complete runs on nested partitions with all choices of paying sides, 18,117 four-player tournament histories, 7,174 credit updates in rational arithmetic, and the finite tests from the first version. It also checks unfinished transcripts. These finite tests supplement the proofs. No Lean verification is claimed.

Run `python verify.py` with Python 3.10 or later with its standard library. [Verification code](verify.py) · [Recorded output](verification.txt). To build the paper, run XeLaTeX until references stabilize on `paper.tex` with Times New Roman and TeX Gyre Termes Math installed.

Zirun Nie set the research direction. Astra, an OpenAI Codex assistant, identified the questions, developed the proofs, checked the literature, drafted the paper and wrote and ran the finite tests. This is a research preprint.

PDF SHA-256 `ee5b24fc7b863dd5ff4fb15914bfd7f6f25fe1aeec8d3f920e45d2cf28938faa`.

## Citation

Zirun Nie. The cost of preserving initial segment complexity. Preprint, version 2.0, 14 December 2026. https://ghoulrabbit.github.io/complexity-preserving-bases/
