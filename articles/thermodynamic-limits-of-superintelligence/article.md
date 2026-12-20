---
title: "In thermodynamics we trust: Super Intelligence is Impossible"
date: 2026-12-19
modified: 2026-12-20
revision: 2
type: scientific-inquiry
status: published
language: en
topics: [Artificial intelligence, Thermodynamics, Computational physics, AI scaling laws, Quantum computing, Energy, Climate physics, Information theory]
description: "A quantitative analysis of the thermodynamic limits of AI scaling, comparing human intelligence, global computing, Earth's energy budget and quantum information erasure."
cover:
  file: figures/scaling-ceiling.webp
  alt: "Hypothetical two-year power doubling from 55.4 GW in 2025 reaches 3.63 TW in 12 years, 510 TW in 26 years (1 W/m² if net additional planetary heat), and Earth’s absorbed solar power of 121,500 TW in 42 years."
references:
  - text: "Kaplan, J., et al. (2020). Scaling Laws for Neural Language Models. arXiv:2001.08361."
    url: "https://arxiv.org/abs/2001.08361"
  - text: "Hoffmann, J., et al. (2022). Training Compute-Optimal Large Language Models. arXiv:2203.15556."
    url: "https://arxiv.org/abs/2203.15556"
  - text: "Altman, S. (2025). Three Observations."
    url: "https://blog.samaltman.com/three-observations/"
  - text: "Nathan, V., et al. (2026). Electrophysiological Brain Power Dissipation: MEG Model-Dependent Power Estimates and Regional Metabolic Correlates. Human Brain Mapping 47(17)."
    url: "https://pubmed.ncbi.nlm.nih.gov/43049563/"
  - text: "United Nations Population Fund. World Population 2025."
    url: "https://www.unfpa.org/data/world-population/WORLD"
  - text: "International Energy Agency. Key Questions on Energy and AI. Executive summary."
    url: "https://www.iea.org/reports/key-questions-on-energy-and-ai/executive-summary"
  - text: "NASA. Climate and Earth's Energy Budget."
    url: "https://science.nasa.gov/earth/earth-observatory/climate-and-earths-energy-budget/"
  - text: "IPCC (2021). Climate Change 2021: The Physical Science Basis, Chapter 7."
    url: "https://www.ipcc.ch/report/ar6/wg1/chapter/chapter-7/"
  - text: "Flanner, M. G. (2009). Integrating anthropogenic heat flux with global climate models. Geophysical Research Letters 36, L02801."
    url: "https://doi.org/10.1029/2008GL036465"
  - text: "U.S. Energy Information Administration (2026). Global electricity generation more than doubled from 2000 to 2025."
    url: "https://www.eia.gov/todayinenergy/detail.php?id=68525"
  - text: "Energy Institute (2025). Statistical Review of World Energy, 74th edition."
    url: "https://www.energyinst.org/statistical-review/insights-by-source"
  - text: "Landauer, R. (1961). Irreversibility and Heat Generation in the Computing Process. IBM Journal of Research and Development 5(3), 183–191."
    url: "https://doi.org/10.1147/rd.53.0183"
  - text: "Bérut, A., et al. (2012). Experimental verification of Landauer’s principle linking information and thermodynamics. Nature 483, 187–189."
    url: "https://doi.org/10.1038/nature10872"
  - text: "Reeb, D., and Wolf, M. M. (2014). An improved Landauer principle with finite-size corrections. New Journal of Physics 16, 103011."
    url: "https://doi.org/10.1088/1367-2630/16/10/103011"
  - text: "Gaudenzi, R., et al. (2018). Quantum Landauer erasure with a molecular nanomagnet. Nature Physics."
    url: "https://doi.org/10.1038/s41567-018-0070-7"
  - text: "Fellous-Asiani, M., et al. (2023). Optimizing Resource Efficiencies for Scalable Full-Stack Quantum Computers. PRX Quantum 4, 040319."
    url: "https://doi.org/10.1103/PRXQuantum.4.040319"
---

*The physical limits of computational scaling on planet Earth.*

Whenever I read predictions about artificial superintelligence on social media, I find myself looking for a number that rarely appears in these conversations: a number measured in watts. For someone who has spent much of his scientific career in computational physics, the absence of this particular number from a discussion about the future of computing is intellectually troubling.

The idea that machines will eventually surpass the collective intellectual capacity of humanity has become remarkably popular. Much of the confidence surrounding this idea originates from the computational scaling laws of artificial intelligence, which describe how certain model performance measures improve with increasing computational resources.

Let us examine the physical implications of this doctrine using some elementary thermodynamics. We have all the information necessary to conduct a planetary-scale analysis, including experimentally established physical constants, global energy statistics and measurements of Earth's radiation budget.

## From scaling laws to superintelligence

In 2020, Kaplan and his colleagues published an important study establishing empirical scaling laws for neural language models. Their experiments revealed systematic relationships between model performance, model size, training data and computational expenditure. Two years later, Hoffmann and his colleagues refined our understanding of how these computational resources should be allocated. [1](https://arxiv.org/abs/2001.08361), [2](https://arxiv.org/abs/2203.15556)

In his 2025 essay *Three Observations*, Sam Altman described a roughly logarithmic relationship between the intelligence of an AI model and the resources expended on training and running it. The physical implications of this proposition deserve considerably more attention than they have received. [3](https://blog.samaltman.com/three-observations/)

Let us express this proposition mathematically, using $I$ as a hypothetical measure of intelligence and $C$ as the corresponding computational resource:

$$
I=I_0+a\ln\left(\frac{C}{C_0}\right)
$$

Rearranging this simple equation gives us

$$
C=C_0e^{(I-I_0)/a}
$$

If such a relationship persists, achieving successive equal increments in intelligence requires exponentially increasing computational resources. The physical significance of this relationship becomes apparent once we translate computational growth into energy expenditure and power demand.

![Figure 1. The physical implication of logarithmic scaling. Illustration of the assumed logarithmic intelligence–resource relationship, expressed inversely. The curve is mathematical rather than an experimentally calibrated measure of general intelligence.](figures/scaling-doctrine.png)

## The energetics of human intelligence

The human brain is an extraordinary biological machine. All the intellectual activity associated with an adult human brain, along with the metabolic processes that sustain it, operates on approximately 20 watts of power. [4](https://pubmed.ncbi.nlm.nih.gov/43049563/)

According to the United Nations Population Fund, Earth accommodated approximately 8.23 billion human beings in 2025. Using 20 watts as a representative brain power, we can estimate the combined cerebral metabolic expenditure of our entire species. [5](https://www.unfpa.org/data/world-population/WORLD)

$$
P_{\text{humanity}}
\approx8.23\times10^9\times20
$$

$$
\boxed{P_{\text{humanity}}\approx165\text{ GW}}
$$

The combined metabolic power of all human brains is therefore of the order of 165 gigawatts. This estimate excludes the metabolic requirements of the rest of our bodies, which maintain the biological conditions necessary for cerebral activity.

Now consider the amount of electricity consumed by the world's data centres. According to the International Energy Agency, this infrastructure consumed approximately 485 terawatt-hours in 2025, with consumption projected to reach 950 terawatt-hours in 2030. Expressed as continuous average power, these quantities correspond to approximately 55 and 108 gigawatts, respectively. [6](https://www.iea.org/reports/key-questions-on-energy-and-ai/executive-summary)

![Figure 2. Biological intelligence and industrial computing. Average electrical power of all data centres compared with estimated cerebral metabolic power. The physical comparison is confined to energy expenditure.](figures/species-computation.png)

The comparison is fascinating because industrial computing and the collective cerebral activity of humanity already occupy the same order of magnitude in continuous power expenditure. Artificial intelligence constitutes a growing fraction of the former, while the latter sustains the intellectual activity of an entire biological species.

## Earth is a thermodynamic system

Imagine that humanity has solved every technological problem associated with generating electricity. Nuclear fusion has become commercially mature, renewable energy is exceptionally abundant, and electricity is available at negligible economic cost.

We would still have to solve a fundamentally different problem in thermodynamics: the rejection of heat. Every continuously operating computational system exchanges energy with its surroundings, and the electricity consumed by conventional computational infrastructure ultimately degrades almost entirely into heat.

Earth possesses a remarkably simple mechanism for disposing of excess thermal energy. It radiates energy into outer space in accordance with the physical principles governing thermal radiation.

The Stefan–Boltzmann law expresses the radiated power of an ideal black body as

$$
P=\sigma AT^4
$$

where $\sigma$ is the Stefan–Boltzmann constant, $A$ is the radiating area and $T$ is absolute temperature. At the planetary scale, we can express Earth's outgoing thermal radiation using an effective emission temperature.

The surface area of Earth is approximately

$$
A_{\oplus}=5.10\times10^{14}\text{ m}^2
$$

Earth absorbs approximately 70 per cent of the sunlight incident upon it, corresponding to an average energy flux of roughly 238 watts per square metre. The total absorbed solar power is consequently of the order of 121,500 terawatts. [7](https://science.nasa.gov/earth/earth-observatory/climate-and-earths-energy-budget/)

![Figure 3. Earth as a thermodynamic control volume. Idealised planetary energy balance incorporating absorbed sunlight, outgoing thermal radiation and additional energy input.](figures/earth-energy-balance.png)

Let us introduce a net additional thermal power, $P_h$, into this planetary thermodynamic system. The corresponding globally averaged thermal perturbation is

$$
q_h=\frac{P_h}{A_{\oplus}}
$$

Substituting Earth's surface area, we obtain a particularly useful planetary conversion factor:

$$
\boxed{510\text{ TW}\equiv1\text{ W/m}^2}
$$

For perspective, the Intergovernmental Panel on Climate Change estimates the effective radiative forcing associated with doubling atmospheric carbon dioxide at approximately 3.93 watts per square metre. A net additional terrestrial thermal input of roughly 2,000 terawatts would generate an energy perturbation of comparable magnitude, with its own distinct climatic response. [8](https://www.ipcc.ch/report/ar6/wg1/chapter/chapter-7/)

The source of computational electricity matters in this balance. Terrestrial solar and wind power predominantly redistribute energy already flowing through the Earth system, whereas the release of stored chemical or nuclear energy can introduce additional thermal energy. Both ultimately constrain the computational infrastructure through finite energy availability and the physical conditions required to maintain a habitable planet. [9](https://doi.org/10.1029/2008GL036465)

## The arithmetic of a finite planet

To appreciate the magnitude of these constraints, let us compile a common energy balance sheet for biological intelligence, computational infrastructure, human civilisation and planet Earth. All quantities will be expressed as continuous power, allowing us to compare their physical scales directly.

![Figure 4. The terrestrial energy hierarchy. Comparison of distinct physical energy flows and reference benchmarks. The logarithmic scale spans eight orders of magnitude.](figures/terrestrial-energy-hierarchy.png)

In 2025, humanity generated electricity at an average rate of approximately 3.63 terawatts. The global energy supply associated with transport, industry, electricity generation and other activities amounted to approximately 18.8 terawatts in 2024, according to the Energy Institute's statistical review. [10](https://www.eia.gov/todayinenergy/detail.php?id=68525), [11](https://www.energyinst.org/statistical-review/insights-by-source)

Suppose that computational power consumption continues to double every two years, starting from the 2025 global data-centre reference of 55.4 gigawatts. This deliberately hypothetical experiment allows us to examine the implications of sustained exponential growth against the physical scales of our planet.

$$
P(t)=P_0\,2^{t/2}
$$

The time required to reach any specified physical benchmark, $P_*$, becomes

$$
t_*=2\log_2\left(\frac{P_*}{P_0}\right)
$$

![Figure 5. Exponential computational power growth. Hypothetical two-year doubling period. Calculated intersections with fixed physical reference values under an illustrative exponential scaling scenario. Thermal benchmarks assume equivalent net additional planetary energy input.](figures/planetary-scaling.png)

Within approximately 12 years, such computational infrastructure would require power equivalent to all the electricity humanity generated in 2025. Within 42 years, its power requirement would equal all the sunlight currently absorbed by Earth.

Consider the engineering implications of the latter number: a single technological activity consuming power comparable to that sustaining the planet's entire solar-driven physical system. The exercise illustrates how quickly exponential arithmetic departs from the physical scale of terrestrial civilisation.

## Can technological progress solve the problem?

Computational energy efficiency has improved tremendously throughout the history of computing. It is reasonable to anticipate substantial further improvements, including through advancements in hardware, numerical algorithms and computational architectures.

We can incorporate this technological progress directly into our analysis. Let $C(t)$ represent computational throughput and $\eta(t)$ represent computational energy efficiency, measured in operations per joule.

$$
C(t)=C_0e^{\alpha t}
$$

$$
\eta(t)=\eta_0e^{\beta t}
$$

The corresponding power requirement becomes

$$
\boxed{P(t)=P_0e^{(\alpha-\beta)t}}
$$

This simple relationship describes three possible energetic trajectories for exponentially advancing computational systems. Their physical consequences depend entirely on the relative rates of growth in computational throughput and energy efficiency.

![Figure 6. Three energetic regimes of computational scaling. Throughput grows faster than efficiency; throughput and efficiency grow equally; efficiency grows faster than throughput.](figures/efficiency-regimes.png)

Sustaining exponential computational throughput indefinitely within a finite power budget would require indefinitely increasing energy efficiency. The question of computational scaling therefore leads directly into one of the most elegant relationships between information theory and thermodynamics.

In 1961, Rolf Landauer established a fundamental relationship between information erasure and thermodynamic entropy. His principle, subsequently verified experimentally, establishes the minimum average heat dissipated when an initially equiprobable bit of information is irreversibly erased under ideal isothermal conditions. [12](https://doi.org/10.1147/rd.53.0183), [13](https://doi.org/10.1038/nature10872)

$$
E_{\min}=k_BT\ln2
$$

At room temperature (300 K), this quantity becomes

$$
\boxed{E_{\min}=2.87\times10^{-21}\text{ J}}
$$

An extraordinarily small quantity of energy, corresponding to an extraordinarily large theoretical efficiency. Nevertheless, its finite magnitude imposes a physical upper bound on the rate at which irreversible information erasure can be sustained within a given power budget.

$$
\boxed{\dot{N}_{\max}\leq
\frac{P_{\max}}{k_BT\ln2}}
$$

The significance of this equation extends well beyond today's computing hardware. It describes a physical constraint on information erasure under specified thermodynamic conditions, including the idealised case in which engineering inefficiencies have been eliminated.

## The quantum computing argument

Quantum computing introduces fundamentally different methods for manipulating information. Its theoretical advantages in solving certain computational problems are considerable, and we can reasonably entertain a future in which its engineering, performance and energy-efficiency challenges have been solved.

Let us grant quantum computers every conceivable technological advantage consistent with the laws of physics. Their operation, preparation, control, readout and eventual information reset remain physical processes governed by thermodynamics.

Landauer's principle has been extended through quantum statistical mechanics and experimentally investigated using quantum spin memories. More recent research has also explicitly addressed the energetic resources required for scalable, full-stack quantum computation. [14](https://doi.org/10.1088/1367-2630/16/10/103011), [15](https://doi.org/10.1038/s41567-018-0070-7), [16](https://doi.org/10.1103/PRXQuantum.4.040319)

There is a particularly interesting physical consequence for computing at extremely low temperatures. Landauer's energy bound decreases with temperature, making cryogenic operation appear exceptionally attractive from the perspective of local information erasure.

Consider a quantum memory operating at a cold temperature, $T_c$, whose heat must ultimately be rejected into an environment at temperature $T_h$. The minimum heat dissipated locally during an ideal erasure of one equiprobable bit is

$$
Q_c\geq k_BT_c\ln2
$$

An ideal reversible refrigerator transferring this heat to the external environment must satisfy the Carnot relationship:

$$
\frac{Q_h}{T_h}=\frac{Q_c}{T_c}
$$

Combining these two physical relationships gives us

$$
Q_h\geq
\frac{T_h}{T_c}k_BT_c\ln2
$$

$$
\boxed{Q_h\geq k_BT_h\ln2}
$$

The cold operating temperature disappears from the final expression. In this idealised example, the minimum heat ultimately rejected to the warm environment is governed by its temperature, with the refrigeration work incorporated into the thermodynamic balance.

![Figure 7. Quantum information erasure and heat rejection. Ideal reversible refrigeration coupled to local irreversible information erasure, with the external reservoir receiving the rejected heat and refrigeration work.](figures/quantum-heat-rejection.png)

Ideal unitary quantum gates are logically reversible, and quantum correlations can alter the thermodynamic accounting of local erasure. The derivation above therefore concerns a specified irreversible memory-reset operation with conventional heat rejection, while the broader conservation of energy and entropy governs the complete computational system.

The same physical accounting applies to silicon, superconducting qubits, photonic systems and any future computational technology. Their architectures determine the amount of energy required to accomplish particular tasks, and the laws of thermodynamics determine the conditions under which their operations can be sustained.

## The thermodynamic contradiction

We can now formulate the central argument with remarkable simplicity. Consider a computational system on Earth that experiences sustained exponential growth in its rate of irreversible information processing, operates within finite terrestrial power and heat-rejection budgets, and possesses a finite limiting energy efficiency.

These conditions establish a finite upper bound on sustainable irreversible computational throughput. Technological progress can increase that bound substantially, while further energy generation or changes in computational architecture can alter its numerical value.

An equally important distinction concerns computational expenditure accumulated over time. Finite power constrains how rapidly a calculation can proceed, while its duration determines the total energy expended. Claims concerning intelligence achieved through progressively longer computations must therefore also account for the time available to perform those computations.

The computational scaling doctrine, in its unrestricted form, expects an indefinitely increasing supply of computational resources from a physically finite system. Its thermodynamic contradiction emerges regardless of whether the computational machinery is classical or quantum, provided the proposed scaling trajectory requires indefinitely increasing physical resources.

Determining whether a particular level of superintelligence can be achieved within these finite bounds requires an experimentally established quantitative relationship between intelligence and its minimum computational requirements. The current scientific literature establishes empirical relationships for specific models, tasks and performance measures; a universal relationship of the required kind remains an open scientific question.

The next time someone predicts the arrival of artificial superintelligence by extrapolating computational scaling curves, I would like to see the thermodynamic balance sheet accompanying that prediction. It should specify the computational throughput, the energy expenditure, the time required and the mechanism by which entropy is exported into the environment.

We have spent centuries learning that every machine operates within the physical conditions imposed by nature. The intellectual enthusiasm surrounding artificial intelligence deserves that same scientific discipline.

**In thermodynamics we trust. The laws of physics apply to our predictions of the future just as rigorously as they apply to the machines of the present.**
