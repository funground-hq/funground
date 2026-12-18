# Code & Molecules — Exploratory Product Brief

> **Status:** Exploratory / tentative  
> **Decision status:** Promising direction to validate; not an approved delivery commitment  
> **Audience:** Funground product, engineering, teaching and potential domain collaborators  
> **Last updated:** 18 December 2026

## 1. Executive summary

Code & Molecules is a proposed domain-based learning pathway within Funground. It uses biology and biochemistry as a motivating context for learning programming, computational thinking, visualization, data exploration, machine learning and, eventually, physical computing.

The idea emerged from a practical teaching experience: Funground's broader direction took shape while teaching Python remotely to an individual student studying biochemistry. Rather than teaching programming through disconnected toy problems, the opportunity is to let learners use code to investigate subjects they already care about.

**Recommendation:** Develop Code & Molecules as a pathway within Funground, not as a separate bioinformatics product. Funground provides the general-purpose creative-computing environment; domain-specific reference data and helpers live in optional modules or lesson assets; guided lessons turn those capabilities into meaningful investigations.

Start with a small, scientifically reviewed, pure-Python experience. Validate it with the original student and a few other learners before investing in browser-based protein models, hardware projects or institutional partnerships.

## 2. Product context and strategic fit

Funground is an open-source creative-computing environment for learning and making with Python. Its broader proposition includes browser-based editing and execution, visual programming and Python round-tripping, graphics and interaction, data and ML experiments, and physical-computing possibilities.

Code & Molecules should reinforce this proposition:

> **Begin with something a learner is curious to understand; use programming to help them investigate it.**

Biochemistry is a promising first domain because it contains symbolic sequences, rules, structures, data and processes that benefit from visualization. It offers a natural progression from simple Python to more sophisticated computational methods without making advanced technology a prerequisite.

The pathway should not turn Funground into a specialist bioinformatics workbench. Established scientific tools serve serious research workflows. Funground's opportunity is to make computational ideas accessible, visible, editable and enjoyable to explore.

### Positioning

**Code & Molecules: explore biology by writing code.**

A guided, browser-friendly creative-computing pathway in which learners use Python, visualizations and selected AI models to investigate biological questions.

### Intended learners

- Biology, biochemistry, biotechnology and life-science students who want to learn programming through familiar subject matter.
- Python learners curious about biology and molecular science.
- Teachers and workshop facilitators looking for interactive, modifiable demonstrations.
- More advanced learners interested in scientific data and AI models.

The first validation cohort should remain small. The original biochemistry student is a co-designer and first learner, not proof of broad demand.

## 3. Product principles

1. **Question before technology.** Start with a biological question, not a library, model or hardware board.
2. **Code remains visible and editable.** Learners inspect and change Python, not merely operate prebuilt widgets.
3. **Visualization serves understanding.** Visual or sonic representations should help investigate a concept or be clearly labelled as artistic interpretations.
4. **Rules before models.** Teach relevant biological and computational rules before introducing pretrained AI.
5. **Prediction, experiment and explanation.** Invite learners to predict outcomes, run experiments, compare results and explain differences.
6. **Scientific honesty.** Distinguish established facts, measured observations, computational predictions, simplified models and creative mappings.
7. **Reusable platform, optional domains.** Keep general capabilities in Funground core and domain-specific knowledge outside it until wider reuse is demonstrated.
8. **Progressive depth.** Basic lessons should not require Pandas, NumPy, ML or laboratory equipment.
9. **Open exploration.** Encourage modification, alternative representations and learner-created investigations.
10. **Validate before scaling.** Evidence from real learners should guide scope and investment.

## 4. Learning experience

The teaching loop:

**Ask → Predict → Code → Run → Observe → Explain → Extend**

A lesson should typically include:

- A motivating biological question and a short observation task.
- A plain-language explanation, with vocabulary introduced in context.
- A complete runnable Python example.
- A visualization or other observable output.
- Guided experiments that vary one or a few named properties.
- Questions that ask learners to predict before running the code.
- An open-ended assignment and optional hints.
- Reflection on what the experiment demonstrates and what it does not demonstrate.
- Optional extensions for learners ready for more depth.

Use the instructional strengths already established in Funground's Creative Thinking Course—observation, explanation, runnable demonstrations, controlled experiments, assignments and reflection—without merging the courses or making one a prerequisite for the other.

## 5. Proposed learning pathway

The initial pathway is deliberately small. Lesson titles and order are provisional and should be adjusted after learner testing and domain review.

### Lesson 1 — Paint a Genome

**Question:** What patterns can we see in a DNA sequence?

- Represent DNA as a string and map A, T, G and C to colours or shapes.
- Explore string length, indexing, slicing and iteration.
- Calculate GC content and compare sequences.
- Visualize sequence windows and patterns.
- Use real, appropriately sourced and annotated example sequences.

**Learning concepts:** strings, indexing, loops, functions, simple statistics and visual encoding.

Promoter identification should not be implied by colouring alone. It requires suitable annotated sequences and an explicit explanation of the motifs or evidence being examined.

### Lesson 2 — The Ribosome Machine

**Question:** How does a sequence of bases become an amino-acid sequence?

- Introduce DNA coding sequence, mRNA and transcription.
- Split an mRNA sequence into codons.
- Use a codon table to translate codons into amino acids.
- Explore reading frames, start and stop codons.
- Introduce substitutions and premature stop codons.

**Learning concepts:** slicing, stepping through strings, dictionaries, loops, conditionals and data lookup.

Be explicit about whether an example is genomic DNA, coding-strand DNA or mRNA. Explain reading-frame assumptions.

### Lesson 3 — Protein Properties

**Question:** Why are amino acids not interchangeable building blocks?

- Explore amino-acid names, one-letter codes and selected properties.
- Visualize charge, polarity and hydrophobicity.
- Compare sequences and simple property profiles.
- Introduce alpha helices, beta sheets and coils as conceptual structural vocabulary.
- Use proline as an example of a residue that can disrupt some helices, while avoiding a universal “helix breaker” rule.

**Learning concepts:** dictionaries, structured data, functions, mapping values to visual variables and comparative visualization.

### Lesson 4 — Mutation Explorer

**Question:** How can a small sequence change have consequences at other levels of biology?

The proposed flagship example is the sickle-cell HBB variant. In the familiar coding-strand representation, the codon changes from GAG to GTG, replacing glutamic acid with valine (often described as beta-globin E6V in mature-chain nomenclature).

A guided exploration can connect:

1. A nucleotide substitution.
2. A changed codon.
3. A changed amino acid.
4. A difference in amino-acid properties.
5. The established tendency of deoxygenated sickle hemoglobin to polymerize.
6. Consequences for red-cell shape and behaviour.

The sketch should make the causal chain visible without claiming to simulate molecular folding, polymerization or disease physiology in full. Scientific wording and sequence conventions should be reviewed by a knowledgeable biology collaborator.

**Learning concepts:** functions, conditionals, comparison, data representation and causal reasoning.

### Optional creative extension — Protein Raga

Explore sonification by mapping selected sequence or property patterns to pitch, rhythm, timbre or musical motifs. This can be memorable and creatively rich.

The mapping is an artistic encoding, not a direct measurement of molecular sound or proof of biological function. Learners should be able to change the mapping and discuss what it reveals or obscures.

## 6. Technical and product architecture

Keep the separation between platform, domain knowledge and learning content explicit.

| Layer | Responsibility | Illustrative contents |
|---|---|---|
| Funground core | General creative-computing capabilities | Python execution, drawing, text, animation, interaction, plotting, sound, editor integration |
| Domain modules and data | Reusable subject-specific logic and reference material | Codon table, amino-acid properties, sequence utilities, validated example datasets |
| Learning experiences | Guided investigations and teaching assets | Lessons, starter sketches, prompts, annotations, assignments |
| Optional model integrations | More advanced inference capabilities | Protein language-model inference and other selected ML models |
| Hardware interfaces | Measurement and physical interaction | Sensor data, plotting and alerts |

### Core versus domain-specific functionality

Do not add biology-specific APIs to Funground core merely to support the first lessons.

Potentially general capabilities include reusable hover/click inspection patterns, annotations, plotting and interactive visualization. A tooltip that displays a biological definition is a domain-layer use of such a capability.

Keep codon tables, amino-acid metadata and sequence-analysis helpers in an optional biology module or lesson package until broader reuse is established.

### Browser and Python integration

The browser-based Python environment is a major advantage: learners can start without a conventional local scientific Python installation. However, browser execution and model loading must be tested on representative devices and networks. Do not promise identical usability on phones and laptops; sustained code editing is generally more comfortable on a laptop.

Avoid introducing new JavaScript dependencies in the first milestone unless an actual requirement cannot be met with the existing environment.

## 7. AI and protein-model exploration

AI should be an advanced extension, not the foundation of the first learning pathway.

A small ESM-2 checkpoint such as ESM2-8M is a candidate for experimentation with masked amino-acid prediction and learned sequence representations. Feasibility, model licensing, browser compatibility, model size, memory use, latency, caching and device support all need verification before committing to an integration.

Potential learner-facing experiments:

- Hide an amino acid and ask the learner to predict it.
- Ask a compatible protein language model for its top predictions.
- Compare the learner's reasoning, model scores and the known sequence.
- Discuss why a likely sequence prediction is not necessarily a statement of biological truth.
- Later, visualize embeddings or use them in carefully designed exploratory comparisons.

Important boundaries:

- An embedding is a representation, not a classification result. A classification task also needs appropriate labelled data, a training/evaluation procedure and careful interpretation.
- ESM-2-8M should not be presented as a secondary-structure predictor merely because it produces sequence representations. H/E/C secondary-structure prediction requires a suitable prediction method or model.
- Full protein structure prediction is a substantially different and more demanding capability. It should be evaluated separately, not promised as a feature of the small language model.
- Predictions must be presented with uncertainty, limitations and appropriate scientific context.
- Model output should never be framed as clinical or diagnostic advice.

A useful teaching pattern is: **learner predicts → model predicts → reveal evidence → discuss the difference.**

## 8. Physical computing and bio-instrumentation

Physical computing can extend the pathway from symbolic and simulated data to real measurements. It should follow, not precede, validation of the first software lessons.

### First candidate — Temperature logger

Use an ESP32 or Arduino with a waterproof DS18B20 temperature probe. Stream readings to Funground, plot a time series and add configurable thresholds or alerts.

This is a relatively approachable sensor-to-browser exercise. It can explore sampling, noisy measurements, time series, calibration and visualization without requiring biological samples.

### Second candidate — Simple colorimeter or turbidity demonstrator

Use a controlled light source and a light sensor or suitable colour sensor to compare transmitted light through known coloured solutions. Explore calibration, repeatability, measurement limitations and plotting.

Do not initially present a low-cost hobby build as a validated protein-concentration instrument. Bradford assays and other biological measurements require appropriate protocols, calibration, controls and laboratory practice. Wet-lab activities should be reviewed and supervised by qualified personnel.

## 9. Phased roadmap and decision gates

The phases are milestone-driven, not calendar commitments. Week estimates in the originating proposal should be treated as rough planning suggestions only.

| Phase | Focus | Evidence required to proceed |
|---|---|---|
| 1. Foundation | Four pure-Python lessons and one polished vertical slice | Learners can modify examples; content reviewed; existing capabilities are sufficient |
| 2. AI exploration | One carefully selected protein-language-model experiment | Browser feasibility demonstrated; model output is explainable; educational value exceeds complexity |
| 3. Physical computing | One reliable sensor-to-browser experiment, then a colorimeter demonstrator | Stable data capture, repeatable measurements and clear learning value |
| 4. Community | Small external learner tests, expert review and a pilot workshop | Evidence of independent use, useful feedback and a repeatable workshop experience |

### Phase 1 — Foundation

Build the four initial lessons with ordinary Python and existing Funground capabilities. The first vertical slice should be Mutation Explorer, using the sickle-cell example. Validate the concept with the original student before completing the whole pathway.

### Phase 2 — AI meets molecules

Prototype one model-backed experience, preferably masked amino-acid prediction. Keep it optional and compare it with a rule-based or learner-generated prediction. Evaluate actual browser constraints before expanding the API.

### Phase 3 — Bio-instrumentation

Start with a temperature logger. Only proceed to the colorimeter after the simpler sensor workflow is reliable. Treat laboratory measurement as a separate validation and safety concern.

### Phase 4 — Community and partnerships

Test with a handful of additional biology or biochemistry students. Ask domain experts to review content. If the experience works beyond the original learner, run a small local workshop and then explore academic or maker-community partnerships in Gujarat.

Potential institutions and communities mentioned for later exploration include MSU Vadodara, Parul University, iCreate, GUSEC and IIT Gandhinagar. No partnership, endorsement or institutional interest is assumed.

## 10. First vertical slice: Mutation Explorer

This is the recommended first build because it connects a meaningful biological question to several basic programming concepts without requiring an advanced dependency.

### Intended experience

1. Show a short, correctly annotated beta-globin coding sequence.
2. Let the learner inspect and change a nucleotide or codon.
3. Translate the original and changed sequences.
4. Highlight the amino-acid substitution.
5. Compare selected properties of glutamic acid and valine.
6. Present a carefully worded explanation of the known biological consequence.
7. Invite the learner to modify the code and investigate another substitution.

### Programming concepts

| Concept | Application |
|---|---|
| Strings | DNA and mRNA sequences |
| Indexing and slicing | Selecting codons |
| Loops | Translating a sequence |
| Dictionaries | Codon and amino-acid lookup |
| Conditionals | Detecting and describing changes |
| Functions | Reusable transcription/translation operations |
| Visualization | Comparing sequence and property changes |

### Non-goals for the first prototype

- Predicting a complete three-dimensional protein structure.
- Simulating hemoglobin polymerization or red-cell physiology.
- Diagnosing disease or interpreting an individual's genetic data.
- Requiring Pandas, NumPy, a neural network or a remote API.
- Building a general-purpose bioinformatics toolkit.

## 11. Validation and success criteria

The first question is whether this is a useful learning experience, not whether it attracts a large audience.

Test with the original student and then a small number of independent learners.

Observe whether learners can:

- Explain the biological question in their own words.
- Predict what a code change will do before running it.
- Modify a starter sketch without step-by-step intervention.
- Explain what the visualization represents and what it leaves out.
- Transfer the programming idea to a new sequence or problem.
- Form new questions and pursue at least one independently.

Also evaluate:

- Whether biological content is accurate and appropriately qualified.
- Whether the lesson works in the supported browser environment.
- Whether code, explanations and visuals remain understandable without the teacher present.
- Whether the same platform capabilities can be reused in another domain.

A successful pilot should produce evidence of learner independence and conceptual understanding, not just completion or positive reactions.

## 12. Risks and mitigations

| Risk | Mitigation |
|---|---|
| Scientific oversimplification | Domain review; label simplifications and artistic encodings clearly |
| Scope expands into bioinformatics | Keep the pathway focused on computational exploration and learning |
| AI integration dominates effort | Make AI optional; validate pure-Python lessons first |
| Model predictions are misunderstood | Teach uncertainty, training context and limits |
| Browser model performance is poor | Benchmark representative devices; offer non-model alternatives |
| Hardware measurements are unreliable | Start with simple sensors and known test conditions; teach calibration |
| Wet-lab safety and validity | Defer biological assays; require qualified review and supervision |
| Content depends too heavily on one student | Test with independent learners and invite domain contributors |
| Domain features leak into core | Maintain clear architectural boundaries and promote only demonstrably reusable capabilities |

## 13. Open decisions

These are intentionally unresolved:

1. Should the pathway be called **Code & Molecules**, **Code & Biology**, or something broader?
2. What is the initial learner level: school biology, undergraduate life sciences, or mixed?
3. Which sequence and mutation examples can be used with clear provenance and reliable annotations?
4. Who will review the scientific content?
5. What should the packaging of domain-specific helpers and reference data look like?
6. Which browser devices and minimum performance levels should be supported?
7. Is ESM2-8M genuinely useful in the learning experience after a pure-Python pilot?
8. What licensing and redistribution conditions apply to model weights, datasets and external scientific resources?
9. What is the right relationship between the pathway, Funground Gallery, Studios and Projects?
10. What evidence would justify a public workshop or institutional collaboration?

## 14. Immediate recommended next steps

1. Agree that Code & Molecules is an exploratory domain pathway within Funground.
2. Write a short scientific content brief for the sickle-cell Mutation Explorer and have it reviewed.
3. Build a pure-Python prototype using existing Funground functionality.
4. Test it with the original student and record observations.
5. Use those observations to decide the scope and depth of the other three lessons.
6. Revisit AI and hardware only after the initial learning experience has been validated.

## 15. What this proposal is — and is not

This document captures a promising product direction and a tentative roadmap. It is not a delivery commitment, approved technical architecture, validated curriculum, scientific reference, market assessment or institutional partnership proposal.

The immediate objective is modest: make one biological question genuinely interesting to investigate with Python, learn from the experience, and use that evidence to decide what Funground should build next.
