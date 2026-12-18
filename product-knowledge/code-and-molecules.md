# Code & Molecules — Exploratory Product Brief

> **Status:** Exploratory / tentative  
> **Decision status:** Promising direction to validate; not an approved delivery commitment  
> **Audience:** Funground product, engineering, teaching and potential domain collaborators  
> **Last updated:** 18 December 2026

## 1. Executive summary

Code & Molecules is a proposed domain-based learning pathway within Funground. It uses biology and biochemistry as a motivating context for learning programming, computational thinking, visualization, data exploration, machine learning and, eventually, physical computing.

The idea emerged from a practical teaching experience: Funground's broader direction took shape while teaching Python remotely to an individual student studying biochemistry. Rather than teaching programming through disconnected toy problems, the opportunity is to let learners use code to investigate subjects they already care about.

The emerging learning narrative is **Sequence → Information → Structure → Change → Consequence**. It connects molecular representations to biological interpretation while giving learners a reason to use programming concepts, data structures and visualization.

**Recommendation:** Develop Code & Molecules as a pathway within Funground, not as a separate bioinformatics product. Funground provides the general-purpose creative-computing environment; domain-specific reference data and helpers live in optional modules or lesson assets; guided lessons turn those capabilities into meaningful investigations.

Start with a small, scientifically reviewed, pure-Python experience. Build Mutation Explorer as the first compelling vertical slice, validate it with the original student and a few other learners, and only then expand the pathway or invest in larger model integrations and hardware projects.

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
3. **Visualization is a first-class learning capability.** Visual representations should expose underlying data and relationships, not merely decorate results. Learners should be able to inspect, select and change what they see. Sonic representations should be labelled as artistic interpretations.
4. **Rules before models.** Teach relevant biological and computational rules before introducing pretrained AI.
5. **Change one thing and observe what changes.** Make controlled experimentation explicit: form a prediction, vary a named input, compare the outcome and explain what changed.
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
- A distinction between the biological question, its computational representation and the visualization.
- Linked visual representations where useful: nucleotide sequence, codons grouped in triplets, amino acids coloured by properties, highlighted mutations and property profiles along a sequence.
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

The intended conceptual progression is **Sequence → Information → Structure → Change → Consequence**. The lessons build toward Mutation Explorer as an integrative investigation and a destination for the learner.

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

**Role in the pathway:** Integrative destination and flagship investigation, not merely one more lesson.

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

The visual experience should link the same change across levels: highlight the nucleotide, its codon, the translated amino acid and the relevant property comparison. The learner should be able to inspect each representation and see how it relates to the same underlying sequence data.

**Learning concepts:** functions, conditionals, comparison, data representation and causal reasoning.

### Optional creative extension — Protein Raga

Explore sonification by mapping selected sequence or property patterns to pitch, rhythm, timbre or musical motifs. This can be memorable and creatively rich.

The mapping is an artistic encoding, not a direct measurement of molecular sound or proof of biological function. Learners should be able to change the mapping and discuss what it reveals or obscures.

## 6. Technical and product architecture

Keep the separation between platform, domain knowledge, learning content and remote model execution explicit.

### Relationship to the existing Biology Data Lab

The existing Biology Data Lab teaching exercise is a complementary strand, not a replacement for the molecular-sequence pathway. It uses biological measurements stored in files and teaches learners to parse records, represent samples as tuples, group observations with dictionaries, calculate averages and compare control and treated conditions.

The two strands teach different but related forms of computational investigation:

- **Molecular sequence strand:** represent and inspect DNA/RNA/protein sequences, translate information and reason about sequence changes.
- **Experimental data strand:** read measured observations, organise samples, calculate summaries and compare experimental conditions.

A longer-running Biology Investigation Project could eventually bring them together: learners might examine a molecular change and separately explore experimental measurements relevant to that biological context. However, sequence properties and gene-expression measurements do not automatically explain one another. Any connection must be supported by biological context, experimental design and evidence; avoid implying causation from a coincidental comparison.

The current Biology Data Lab should remain an independent companion exercise. Do not merge it into the first Mutation Explorer prototype.

### Visualization as a platform capability

Funground's creative-computing heritage can make visualization more than an output chart. The learner should be able to inspect the same underlying data through coordinated views, for example:

- a nucleotide strip with position labels;
- codons grouped and visually separated in triplets;
- amino acids coloured by selected properties;
- a mutation highlighted consistently at nucleotide, codon and amino-acid levels;
- a property profile aligned to positions along a sequence.

The general mechanisms—linked selection, annotations, hover/click inspection, highlighting, coordinated views and plotting—may be reusable Funground capabilities. Biological vocabularies, codon tables and amino-acid properties remain in the biology module. Promote a capability into Funground core when it is useful beyond biology, not simply because one pathway needs it.

### Remote capabilities: larger models and external compute

Some useful models will be too large or operationally awkward to run in a browser or on a learner's device. Funground should be able to invoke these capabilities without making the learner manage cloud infrastructure. This is a proposed platform direction, not an existing Funground feature.

The learner-facing experience remains a Funground project or sketch. A provider adapter translates a well-defined request, submits it to a remote runtime or model service, manages the job/session and converts the response into a provider-independent result. The learner can see that remote computation is taking place, but should not need to understand GPUs, API protocols, model loading, queues or provider-specific response formats.

A possible conceptual Python interface is:

    experiment = fg.bio.cell_response(
        cell="K562",
        perturbation="TP53 knockdown",
        dataset="supported_dataset"
    )
    result = experiment.run()
    fg.bio.visualise_response(result)

This is illustrative, not a commitment to this exact API.

### API-only integration policy

Remote capabilities must be invoked through documented APIs or protocols. Funground will not depend on browser-tab messaging, cross-origin iframe traversal, local WebSocket/localhost bridges, DOM automation or other techniques that make a notebook's browser tab a hidden runtime API. Those approaches are brittle, hard to secure and difficult to support consistently.

A learner may optionally open a prepared notebook in its own browser environment as an explicit research-workspace handoff. However, that is a separate user experience, not a backend integration and not a prerequisite for remote capabilities. The normal Funground experience must use a supported API contract.

Potential execution patterns:

1. **Hosted model endpoint or Space.** A service exposes a narrow inference API. Funground submits structured inputs and receives structured results. Hugging Face Spaces with Gradio is a candidate for an early prototype: Gradio Spaces expose API endpoints, including queue-based calls with job identifiers and status/result retrieval. <https://huggingface.co/docs/hub/spaces-api-endpoints>
2. **Managed remote Python runtime.** A hosted notebook runtime provides a general Python environment, potentially with GPU access and a stateful kernel. Funground interacts with it through a documented runtime API and the runtime's documented execution protocol. This is useful when the learner's goal requires a general Python environment or inspection of a larger model's intermediate work, rather than a fixed inference request.
3. **Batch notebook execution.** A cloud service accepts a notebook execution job and stores the resulting notebook or artefacts. This is appropriate for longer-running reproducible work, not necessarily an interactive request/response experience.

### Google Colab: distinguish consumer Colab from Colab Enterprise

There are two distinct Google offerings and their APIs should not be conflated.

**Consumer Colab Pro / Pay-As-You-Go runtime API.** The Colab v1beta API manages runtime assignments: it can create, list, get and delete runtimes, and list runtime specifications and eligibility. A returned managed runtime is essentially a Jupyter server. Its connection information includes a URL and short-lived runtime proxy token; clients are expected to use the standard Jupyter REST API and/or client libraries to interact with it. In other words, the API is not itself a "run this cell" REST endpoint. Funground would need to use the returned runtime connection information and a supported Jupyter protocol for code execution. <https://developers.google.com/colab/api/reference/rest>

The API's presence does not establish that every account or plan is eligible for every runtime. Runtime specs expose eligibility for the requesting user, and runtime creation is subject to API quotas. Google's documentation and the live account-specific eligibility response must be checked before a plan is selected.

Google's Colab FAQ explicitly says that free managed runtimes may be terminated when users bypass the notebook UI and interact primarily through a web UI. Google says purchasing a paid plan and maintaining a positive compute-unit balance removes these specific restrictions. This makes the free tier unsuitable as a dependable Funground-controlled remote runtime. Paid consumer Colab is a plausible technical candidate, but still needs a proof of concept covering OAuth consent and scopes, runtime eligibility, GPU availability, connection-token refresh, Jupyter protocol support, idle shutdown, maximum runtime lifetime, quota and cost. Do not assume paid consumer Colab offers a production SLA or unrestricted persistent service. <https://research.google.com/colaboratory/faq.html>

**Colab Enterprise (Google Cloud).** This is a separate Google Cloud product, managed through the Vertex AI / Agent Platform API. It exposes runtime templates, notebook runtimes and notebookExecutionJobs. Notebook execution jobs run a notebook using a configured runtime and manage the resulting execution artefacts. This is an API-first batch execution path, appropriate for longer jobs where Funground submits a notebook and later retrieves its output, rather than controlling an interactive Jupyter session for every learner action. It requires Google Cloud project configuration, IAM, and associated billing/compute decisions. <https://cloud.google.com/colab/docs/reference/rest>

The distinction matters for product design:

- **Colab Pro / Pay-As-You-Go:** potential interactive remote Python/Jupyter runtime, subject to a user's Colab entitlement and runtime lifecycle.
- **Colab Enterprise:** managed notebook execution jobs and cloud runtime resources, suited to batch/reproducible runs and organisation-managed infrastructure.
- **Colab free:** do not use as a Funground-managed web-UI backend. A learner can still use Colab in its normal notebook UI through an explicit handoff.

Colab's native notebook UI remains a useful optional research-workspace handoff. Funground can prepare a notebook with experiment code, parameters and data references, then let the learner continue in Colab. This should be treated as an export/open workflow, not cross-tab RPC.

Kaggle Notebooks are another possible research workspace or batch-execution environment. Evaluate their documented API and execution contract separately; do not assume they provide the same interactive runtime-management contract as Colab.

Hugging Face Spaces are currently the cleanest first candidate for a narrow remote-capability proof of concept. A Space can hide model setup and expose a well-defined request/response API, including queued jobs. It is more endpoint-oriented than a notebook runtime and therefore simpler when a model should behave like a service rather than a general Python workspace.

### Provider-independent experiment records

A project should remain useful if a provider, model or hosted runtime becomes unavailable. Save a portable experiment record containing, as appropriate:

- input data or a durable reference to it, subject to size, licensing and privacy constraints;
- capability, model and model-version identifiers;
- dataset and decoder identifiers and versions;
- parameters, perturbation and relevant preprocessing choices;
- structured outputs and useful metadata;
- execution time, provider and status;
- a link to the external notebook or run, where available.

The saved result should remain viewable and explorable without rerunning the remote computation.

### Hide infrastructure, not the science

Funground should hide GPU provisioning, dependency installation, API protocols, authentication mechanics, queue polling and provider-specific response formats. It should not hide what the model does, what inputs it receives, whether an output is measured or predicted, what uncertainty applies, or what conclusions are and are not justified.

Remote execution must be explicit to the learner, even when the infrastructure is abstracted away. The interface should show that a remote job is queued or running, communicate delays and failures, and make relevant data-sharing and usage constraints clear.

Never put long-lived provider credentials in browser-side code. Private services require a trusted server-side component or a suitable user-authorised authentication flow. Public demonstration services should have deliberate limits and must not be mistaken for a secure or scalable production architecture.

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

### Larger models and CellGemma

CellGemma is a separate, later research exploration from the initial ESM-2 experiment. It should not be treated as the next automatic step after ESM2-8M, nor as a generic chatbot for arbitrary biological questions.

Its documented workflow involves specialised inputs and a dataset-specific interpretation/decoding stage. A credible integration would need to identify supported datasets and cell contexts, prepare the required baseline and perturbation inputs, run the model, apply the matching decoder where required, and return structured gene-level predictions with provenance and limitations. The complete workflow—not merely loading the model—must be validated.

A model of this scale is unlikely to be practical for most learners' local devices or browser runtimes. A remote capability is therefore a plausible direction. Colab is particularly interesting because the goal may be more than calling a fixed prediction endpoint: a learner or advanced user may want to interact with the model, inspect intermediate results, change parameters or run a larger research workflow in a browser-hosted GPU environment.

There are two distinct Colab integration hypotheses to test:

- **Funground-controlled remote kernel:** Funground uses the Colab runtime API and Jupyter protocol to submit code to a remote stateful Python kernel, then returns selected outputs to the Funground sketch. This could preserve the familiar Funground interface while using a larger remote runtime. It depends on API access, authentication, runtime lifecycle and the ability to safely expose only the intended execution operations.
- **Colab browser handoff:** Funground creates or opens a prepared notebook with the experiment's code, data references and parameters. The learner continues in Colab's native interface. This is less seamless, but gives direct access to notebook interaction and is a useful fallback or advanced mode.

A Hugging Face Space or dedicated inference endpoint may be preferable when the goal is a narrow, repeatable model call rather than an open-ended Python session. The choice should follow the interaction being taught, not platform fashion.

CellGemma must remain a research prototype with carefully selected datasets and explicit scientific caveats. Predicted responses are not measured experimental results and must not be presented as causal proof, clinical advice or a substitute for validation. The model, decoder, dataset, preprocessing and output interpretation all need domain review.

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
| 1. Foundation | Mutation Explorer vertical slice, then the four-lesson pathway; retain Biology Data Lab as a companion | Learners can modify examples; linked visual views are understandable; content reviewed |
| 2. Remote-compute spike | One small remote capability, testing a hosted endpoint and Colab runtime/handoff options | Funground can submit work, report status, retrieve structured output and preserve an experiment record |
| 3. Model exploration | ESM2-8M or another carefully selected sequence-model experiment; CellGemma remains a separate later investigation | Scientific workflow and model output are explainable; dataset and licensing validated; compute and usage constraints understood |
| 4. Physical computing | One reliable sensor-to-browser experiment, then a colorimeter demonstrator | Stable data capture, repeatable measurements and clear learning value |
| 5. Community | Small external learner tests, expert review and a pilot workshop | Evidence of independent use, useful feedback and a repeatable workshop experience |

### Phase 1 — Foundation

Build the four initial lessons with ordinary Python and existing Funground capabilities. The first vertical slice should be Mutation Explorer, using the sickle-cell example. Validate the concept with the original student before completing the whole pathway.

### Phase 2 — Remote-compute proof of concept

Before integrating a large biological model, test the platform pattern with a small, inexpensive computation. Compare a Gradio Space endpoint with a Colab-managed runtime if the Colab API is available to the project. Demonstrate submission, progress/status, result retrieval, error handling and a portable experiment record. Also test the prepared-notebook handoff to Colab.

The point is to determine whether Funground can keep its own learner experience while using remote compute, and when a native notebook workspace is more appropriate.

### Phase 3 — AI meets molecules

Prototype one model-backed experience, preferably masked amino-acid prediction. Keep it optional and compare it with a rule-based or learner-generated prediction. Evaluate actual browser and remote-runtime constraints before expanding the integration. Treat CellGemma as a separate, later research workflow.

### Phase 4 — Bio-instrumentation

Start with a temperature logger. Only proceed to the colorimeter after the simpler sensor workflow is reliable. Treat laboratory measurement as a separate validation and safety concern.

### Phase 4 — Community and partnerships

Test with a handful of additional biology or biochemistry students. Ask domain experts to review content. If the experience works beyond the original learner, run a small local workshop and then explore academic or maker-community partnerships in Gujarat.

Potential institutions and communities mentioned for later exploration include MSU Vadodara, Parul University, iCreate, GUSEC and IIT Gandhinagar. No partnership, endorsement or institutional interest is assumed.

## 10. First vertical slice: Mutation Explorer

This is the recommended first build because it connects a meaningful biological question to several basic programming concepts without requiring an advanced dependency.

### Intended experience

1. Show a short, correctly annotated beta-globin coding sequence.
2. Display the same sequence through linked views: nucleotides, codons and translated amino acids.
3. Let the learner inspect and change one nucleotide or codon.
4. Ask the learner to predict the result before running the code.
5. Translate the original and changed sequences.
6. Highlight the amino-acid substitution consistently across all views.
7. Compare selected properties of glutamic acid and valine, including a simple property profile along the sequence.
8. Present a carefully worded explanation of the known biological consequence.
9. Invite the learner to change one thing at a time, predict, run, compare and explain another substitution.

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

Test with the original student and then a small number of independent learners. The Biology Data Lab can serve as a companion investigation, but any later joining of sequence and measurement data must be scientifically justified rather than implying a causal relationship by default.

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
| Remote compute is unreliable or inaccessible | Prototype provider options; surface queues, quotas, cold starts and failures; retain local and saved-result alternatives |
| Colab API or runtime access is restricted | Verify beta API access, authentication, eligible runtime specs, account entitlements and lifecycle early; retain notebook handoff or hosted endpoint alternatives |
| Provider credentials or learner data are exposed | Keep secrets server-side; minimise transmitted data; explain data handling and obtain appropriate consent |
| Experiments cannot be reproduced | Record model, dataset, decoder, parameters, provider and result metadata |
| Model predictions are misunderstood | Teach uncertainty, training context and limits; distinguish predictions from measured data |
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
8. Can the Colab API be used by Funground for the intended accounts and runtime types, and what authentication, quota, billing, GPU, timeout and lifecycle constraints apply?
9. Can Funground safely communicate with a Colab Jupyter kernel while preserving the browser editor experience, or is a native Colab handoff the better initial experience?
10. When should a capability use a hosted inference endpoint/Space rather than a general remote Python runtime?
11. What licensing and redistribution conditions apply to model weights, datasets and external scientific resources?
12. What is the right relationship between the pathway, Funground Gallery, Studios and Projects?
13. What evidence would justify a public workshop or institutional collaboration?

## 14. Immediate recommended next steps

1. Agree that Code & Molecules is an exploratory domain pathway within Funground.
2. Write a short scientific content brief for the sickle-cell Mutation Explorer and have it reviewed.
3. Build a pure-Python prototype using existing Funground functionality, with linked nucleotide, codon, amino-acid and property views.
4. Test it with the original student and record observations.
5. Use those observations to decide the scope and depth of the other lessons; keep Biology Data Lab as a complementary exercise.
6. In parallel, run a small technical spike for remote capabilities using API calls only: first a simple Hugging Face Space endpoint, then assess paid consumer Colab runtime/Jupyter access and (separately) Colab Enterprise notebook-execution jobs. Include a prepared-notebook handoff as an optional workflow, not as RPC.
7. Explicitly exclude browser-tab postMessage bridges, iframe traversal and localhost/WebSocket relays as runtime integration mechanisms.
8. Decide whether Funground needs a trusted backend for OAuth/token handling, job management and provider adapters; never expose provider credentials in browser code.
9. Revisit ESM2, CellGemma and hardware only after the learning and remote-compute patterns have been validated.

## 15. What this proposal is — and is not

This document captures a promising product direction and a tentative roadmap. It is not a delivery commitment, approved technical architecture, validated curriculum, scientific reference, market assessment or institutional partnership proposal.

The immediate objective is modest: make one biological question genuinely interesting to investigate with Python, learn from the experience, and use that evidence to decide what Funground should build next.

The remote-capability direction is exploratory, with an API-only integration rule. The consumer Colab API manages runtimes rather than offering a direct cell-execution endpoint; interacting with its managed Jupyter server would require the documented connection information and Jupyter protocol. Free Colab is not an acceptable Funground-managed web-UI backend under Google's stated restrictions. Paid consumer Colab may be tested as a user-authorised remote runtime, while Colab Enterprise is a separate, cloud-billed notebook batch-execution option. Hugging Face Spaces remains the simpler first experiment for interactive model API calls. Browser-tab bridges and localhost/WebSocket workarounds are explicitly out of scope. Native Colab notebook handoff can remain an optional research workflow, separate from runtime integration.

Future pathways in other domains—such as matter, motion or earth systems—are possibilities suggested by the same learning approach, not roadmap commitments.
