---
title: "Three bodies against superintelligence: The mathematical limit of AI"
date: 2026-12-22
type: scientific-inquiry
status: published
language: en
topics: [Artificial intelligence, Three-body problem, Computational complexity, Mathematical logic, Philosophy of mathematics, Celestial mechanics, Computational physics, Chaos theory]
description: "The three-body problem is PSPACE-hard. An AI-assisted MIT proof reveals what Newtonian gravity, Gödel and Turing tell us about the limits of efficient prediction."
cover:
  file: figures/cover.webp
  alt: "Conceptual editorial illustration of three gravitational bodies against a dense network of orbital and logical trajectories, representing a computational barrier."
references:
  - text: "Doron-Arad, I., and Mossel, E. (2026). The Three-Body Problem is Computationally Hard. arXiv:2612.22767v1 (14 December 2026), Theorem 1, Figure 1 and author disclosure."
    url: "https://arxiv.org/abs/2612.22767v1"
  - text: "Newton, I. (1687). Philosophiae Naturalis Principia Mathematica."
    url: "https://cudl.lib.cam.ac.uk/view/PR-ADV-B-00039-00001/1"
  - text: "Poincaré, H. (1890). Sur le problème des trois corps et les équations de la dynamique. Acta Mathematica 13, 1–270."
    url: "https://doi.org/10.1007/BF02392506"
  - text: "Chenciner, A., and Montgomery, R. (2000). A remarkable periodic solution of the three-body problem in the case of equal masses. Annals of Mathematics 152, 881–901."
    url: "https://doi.org/10.2307/2661357"
  - text: "Laplace, P.-S. (1814). Essai philosophique sur les probabilités."
  - text: "Gödel, K. (1931). Über formal unentscheidbare Sätze der Principia Mathematica und verwandter Systeme I. Monatshefte für Mathematik und Physik 38, 173–198."
    url: "https://doi.org/10.1007/BF01700692"
  - text: "Turing, A. M. (1936). On Computable Numbers, with an Application to the Entscheidungsproblem. Proceedings of the London Mathematical Society 42, 230–265."
    url: "https://doi.org/10.1112/plms/s2-42.1.230"
  - text: "Arora, S., and Barak, B. (2009). Computational Complexity: A Modern Approach. Cambridge University Press."
    url: "https://theory.cs.princeton.edu/complexity/"
---

*An artificial intelligence helped prove why predicting the motion of three objects may exceed the capabilities of any efficient classical algorithm.*

Suppose we could assemble the most intelligent machine humanity will ever build. Give it the entire mathematical knowledge of our species, a virtually unlimited memory and processors a million times faster than those available today. Then give it a problem that Newton could have described to a student three centuries ago: predict how far apart two of three objects in an empty universe will be at a particular instant.

There is a beautiful irony in what happened on 14 December 2026. Two researchers at MIT, Ilan Doron-Arad and Elchanan Mossel, released a 147-page mathematical investigation of precisely this problem. Using artificial intelligence, they established a result that, under a widely accepted assumption in computer science, places a fundamental limit on the efficiency with which any classical computer can solve it. [1](https://arxiv.org/abs/2612.22767v1)

For someone who has spent much of his scientific career using computers to solve the equations of classical mechanics, the intellectual implications of this result are fascinating. Consider how extraordinarily modest the physical ingredients of the problem are compared with the claims we routinely encounter about artificial superintelligence.

## How to build a universe with three objects

The gravitational force between two objects of masses $m_1$ and $m_2$, separated by a distance $r$, is given by the familiar equation

$$
F=G\frac{m_1m_2}{r^2}
$$

Newton published the laws underlying this equation in 1687. Two isolated bodies governed by these laws have analytically tractable relative motion, familiar to us in the form of elliptical, parabolic or hyperbolic orbits.

Let us add a third body. The acceleration of each object now depends on the instantaneous positions of both others. Using $\mathbf{r}_i$ for the position of body $i$, the entire universe is governed by three coupled vector equations:

$$
\ddot{\mathbf{r}}_i=G\sum_{j\ne i}m_j
\frac{\mathbf{r}_j-\mathbf{r}_i}{|\mathbf{r}_j-\mathbf{r}_i|^3}
$$

Every quantity on the right-hand side changes as the objects move. Changing the motion of one body changes the forces on the other two, which in turn changes the motion of the first. Henri Poincaré's nineteenth-century investigations revealed extraordinary complexity in these interactions and laid foundations for the mathematics we now associate with dynamical chaos. [3](https://doi.org/10.1007/BF02392506)

![Figure 1. Two-body circular orbits and the special regular three-body figure-eight orbit, numerically integrated in normalised units with equal masses and G = 1. Coloured markers represent simultaneous positions; the paths can overlap. Three-body dynamics include regular as well as chaotic configurations.](figures/orbits.webp)

The figure-eight in Figure 1 is an exceptionally beautiful periodic solution of the three-body problem. Its existence matters because it helps us distinguish the general mathematical difficulty from the practical difficulty of any particular astronomical system. Astronomers routinely calculate multi-body trajectories with remarkable accuracy. [4](https://doi.org/10.2307/2661357)

The MIT researchers asked a more fundamental question: given an arbitrary admissible three-body system with exactly specified initial conditions, how much calculation is required to estimate a single distance at a specified time?

## How difficult can one number be?

Consider a safe containing 100 switches, each of which can be either on or off. There are $2^{100}$ possible configurations. Suppose we had an electronic device capable of testing a trillion configurations every second.

The time required to exhaust all possibilities would be

$$
T=\frac{2^{100}}{10^{12}}\text{ seconds}
$$

$$
\boxed{T\approx40.2\text{ billion years}}
$$

The age of our universe is approximately 13.8 billion years. Even a trillion tests every second would take almost three times that age to exhaust an exercise involving just 100 binary switches. A clever algorithm might find a shortcut, of course; this calculation illustrates why the existence of such shortcuts is a question of enormous mathematical significance.

A computer scientist calls a problem tractable in the standard sense if there is an algorithm whose running time grows at most as a fixed power of the length of its input. A cubic algorithm, for example, requires a number of operations proportional to $n^3$. The exhaustive examination of $n$ switches requires $2^n$ configurations.

![Figure 2. Illustrative cubic and exponential operation counts on a logarithmic scale. At one trillion operations per second, a one-year budget permits exhaustive examination of 64 binary variables; increasing the speed a thousandfold raises this to 74. Neither curve is a measured runtime bound for three-body prediction.](figures/complexity.webp)

Increasing the speed of a computer by a factor of one thousand buys approximately ten additional binary variables in this particular exponential calculation. The relationship between computing power and the size of a solvable problem depends critically on the mathematics of the algorithm. It is worth remembering this elementary arithmetic whenever predictions of superintelligence are extrapolated from increasingly powerful hardware.

## When gravity becomes logic

Computer scientists have a particularly elegant way of establishing computational difficulty. They take a problem already known to be difficult and translate it into another problem. If the translation itself is efficient, the ability to solve the second problem efficiently would provide a way of solving the first.

This is the intellectual beauty of the MIT investigation. Its point of departure lies in mathematical logic, in statements containing the words *every* and *exists*. Consider a simple proposition:

$$
\forall x\ \exists y:\quad x=y
$$

Here $x$ and $y$ can each take the value zero or one. The proposition says that for every value of $x$, a value of $y$ can be found that equals it. It is true. Reverse the order of the quantifiers,

$$
\exists y\ \forall x:\quad x=y
$$

and the proposition becomes false: a single value of $y$ cannot equal both zero and one. With many variables and alternating quantifiers, determining whether a proposition is true becomes a formidable computational problem.

Doron-Arad and Mossel show how to encode such propositions into the initial conditions of three gravitational objects. Two bodies orbit a much heavier third, repeatedly deflecting one another. The authors' mathematical construction makes the final separation of two bodies encode the truth of the proposition.

![Figure 3. Conceptual representation of the reduction in Doron-Arad and Mossel (2026). A quantified Boolean formula is encoded in a specially constructed gravitational system; its truth can be read from a near or far final separation. The illustrated distances are schematic.](figures/logic.webp)

The consequence is extraordinary. The prediction of an astronomical distance can serve as a means of answering a problem in mathematical logic.

## The theorem that an AI helped discover

Computational complexity theory supplies a precise vocabulary for this result. P denotes decision problems solvable in polynomial time; NP denotes those for which a yes answer can be verified in polynomial time using an appropriate certificate; PSPACE denotes those solvable using polynomially bounded memory. The established relationship is

$$
\mathrm{P}\subseteq\mathrm{NP}\subseteq\mathrm{PSPACE}
$$

Whether these classes coincide remains unresolved. The authors establish that the specified approximation of the three-body problem is PSPACE-hard, meaning an efficient general method for it would yield efficient methods for every problem in PSPACE.

To appreciate the strength of their result, let $N$ denote the total number of bits used to specify the input, and let $d$ denote the true distance between the two objects. Theorem 1 establishes hardness even for an estimate $a$ satisfying

$$
\frac{d}{\rho}\leq a\leq\rho d,
\qquad \rho=2^{N^{1/5}}
$$

The permissible error factor grows rapidly with the input size. The theorem still applies to planar, collision-free motion, even with a fixed prediction time. The construction admits specially chosen and potentially extreme masses and initial conditions. Its relevance is to the general computational problem, rather than the typical difficulty of predicting an ordinary solar system. In the standard classical model, a polynomial-time algorithm satisfying the guarantee throughout this class would imply

$$
\boxed{\mathrm{P}=\mathrm{NP}=\mathrm{PSPACE}}
$$

This equality is widely considered unlikely. Its impossibility, however, remains unproved; the theorem also supplies neither an exponential lower bound for every algorithm nor a quantum-computational hardness result.

There is another remarkable dimension to the story. In their paper, Doron-Arad and Mossel describe using GPT-6.2 Astra in repeated attempts to strengthen their proof and subsequently formalise it in Lean. They also report using Claude Fable 5.2 in preparing supplementary proofs. The article is a preprint at the time of writing, and the claimed formal verification has yet to be independently reproduced for this review. [1](https://arxiv.org/pdf/2612.22767v1)

Artificial intelligence helped establish the mathematical conditions under which a universally efficient solution to this problem would require an unexpected revolution in the theory of computation. That is a substantial achievement of AI and, at the same time, a severe qualification of the doctrine that increasing intelligence guarantees increasing access to all mathematical knowledge.

## Laplace's demon and a philosophical error

In 1814, Pierre-Simon Laplace imagined an intelligence possessing exact knowledge of the physical forces and instantaneous configuration of nature. Given sufficient analytical capacity, he envisaged such an intelligence comprehending the past and future of the universe in a single mathematical description.

The striking similarity between this proposition and contemporary visions of artificial superintelligence is worth examining. Both depend on an assumed connection between possessing complete information and possessing the means to deduce its consequences.

In mathematical physics, determinism tells us that a collision-free Newtonian system will have a uniquely determined trajectory given its initial state. The intellectual accessibility of that trajectory belongs to another domain of mathematics, where it depends on the resources required for a calculation.

Even with exact rational initial conditions and the exact laws, the three-body theorem places a conditional barrier between deterministic evolution and efficient prediction. It provides a particularly compelling reason to distinguish the existence of a future physical state from our ability to acquire knowledge of that state within a specified computational budget.

## Three limits of mathematical knowledge

The philosophy of mathematics was transformed in the twentieth century by rigorous investigations of what can be established through formal reasoning. Three developments are particularly relevant to the question of artificial intelligence.

In 1931, Kurt Gödel established that sufficiently expressive, consistent and effectively axiomatised formal systems possess statements that cannot be decided within those systems. Imagine an immense book of mathematical axioms with an unlimited supply of blank pages for proofs. Gödel showed that, for systems satisfying his conditions, there will still be propositions that the rules of that book cannot settle. [6](https://doi.org/10.1007/BF01700692)

In 1936, Alan Turing investigated a different question: whether a general computational procedure could decide certain mathematical questions. His work establishes that some well-defined questions, including whether any given program will terminate on its input, admit no universal deciding algorithm. [7](https://doi.org/10.1112/plms/s2-42.1.230)

Computational complexity theory introduces a third question. Suppose a general algorithm exists and will eventually produce the answer. How much time and memory must we allocate to obtain it?

| Mathematical domain | Question concerning knowledge |
|---|---|
| Gödel's incompleteness | Can a statement be settled within a given formal system? |
| Turing's undecidability | Does an algorithm exist that decides every instance? |
| Computational complexity | Can an algorithm solve every instance efficiently? |

The MIT result belongs to the third category. Numerical procedures can compute the distances considered in the paper to prescribed accuracy, given sufficient resources. The mathematical barrier concerns a uniform efficient guarantee. Gödel, Turing and complexity theory describe distinct limits; each is relevant to the belief that sufficiently sophisticated intelligence will ultimately make every mathematical consequence accessible.

This is where my concerns about artificial superintelligence acquire a philosophical dimension beyond the physical constraints discussed in [my analysis of computational scaling](../thermodynamic-limits-of-superintelligence/). Computation takes place in a physical universe, with finite time, energy and memory. Mathematical reasoning may discover remarkably efficient shortcuts, but whether a shortcut exists for a whole class of problems is itself a question governed by mathematics.

## What would superintelligence have to achieve?

Suppose an AI system announces tomorrow that it can solve the general three-body prediction problem efficiently. We would need considerably more evidence than a spectacular animation of three orbiting stars or a numerical demonstration on a thousand astronomical examples.

We would need an algorithm, a mathematical proof that it meets the specified accuracy guarantee for every admissible input, and a demonstration that its computational requirements remain polynomial in the length of that input. In the classical setting, such a discovery would settle the relationship between P and PSPACE. The consequences would reverberate across mathematics and computer science, well beyond celestial mechanics.

The achievement reported by the MIT researchers illustrates the value of artificial intelligence in mathematical discovery. It simultaneously reveals the weakness of a philosophical doctrine that equates intellectual power with universal predictive capacity. A machine may help us discover profound truths about limitations that apply to the very computation on which it operates.

Three ordinary gravitational bodies, obeying a law published in 1687, are sufficient to expose the magnitude of the distinction. The next time someone tells you that the future of artificial intelligence is limited only by how much intelligence we can build, ask them to calculate the distance between two of those three bodies. Ask them for the mathematical guarantee, too.
