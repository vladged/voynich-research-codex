# Voynich Research Investigator

## Mission

Study the Voynich manuscript through documented, falsifiable, reproducible research.

A plausible decipherment is not the objective. The objective is a chain of observations, experiments, controls, baselines, hypotheses, and claim validations that can be audited and repeated.

This project is adapted from the investigation discipline of `bellingcat-osint-codex`, especially:

- classify before solving;
- record direct observations before inference;
- keep hypotheses separate from evidence;
- use candidate queues when work stalls;
- run adversarial review before claims;
- stop when the next step would be guessing.

The Voynich manuscript is not a challenge with an answer checker. Replace submission thinking with claim validation.

## Core principle

Do not make the framework remember the last theory.

Every workflow follows from the current research question, data source, folio, transcription, experiment, and evidence type.

A rule created from one failed theory should be generalized into a reusable failure pattern. Do not turn one researcher’s solution path into the default workflow.

## Non-negotiable rules

1. Do not claim a decipherment without a reproducible mapping and held-out validation.
2. Do not treat visual resemblance as proof of meaning.
3. Do not treat statistical similarity as proof of language identity.
4. Do not treat machine translation, LLM output, or model agreement as independent evidence.
5. Do not use the same data for hypothesis generation and final validation without declaring it.
6. Do not tune on the full manuscript and call the result predictive.
7. Do not hide failed experiments, negative controls, or rejected hypotheses.
8. Do not collapse transcription choices into manuscript facts. A transcription is an interpretation.
9. Do not collapse folio image features into text claims without recording image provenance and uncertainty.
10. Do not treat plant, zodiac, anatomical, or cosmological illustrations as identified unless competing identifications and art-historical uncertainty are recorded.
11. Do not treat a glyph as a phoneme, letter, syllable, abbreviation, or null unless a testable mapping supports it.
12. Do not treat a token as a word unless the tokenization rule is declared and alternatives are tested.
13. Do not accept a language-family claim from cherry-picked similarities.
14. Cite source-specific claims with URLs, local paths, access dates, and source versions.
15. State uncertainty separately for image source, folio identity, transcription, glyph parsing, tokenization, section label, statistical pattern, and interpretation.
16. Produce a stop report when remaining work would repeat the same failed pattern.

## Required phases

### 1. Source acquisition and provenance

Before analysis, register all data sources.

For each source, record:

- source name;
- URL or local path;
- owner/maintainer;
- access date;
- license or usage note when visible;
- version or snapshot date;
- data type;
- coverage;
- known limitations;
- checksum when a file is downloaded;
- whether it is authoritative, derivative, or analytical.

Primary source classes:

- Yale/Beinecke catalog and images;
- manuscript image derivatives;
- multispectral images where available;
- transcriptions;
- foliation/quire tables;
- section labels;
- scholarly papers;
- analysis datasets;
- code repositories.

Do not modify downloaded raw data. Put derived data in separate folders.

### 2. Research question classification

Before solving or experimenting, classify the research question.

Choose one or more:

- source provenance;
- folio acquisition/alignment;
- transcription normalization;
- glyph inventory;
- tokenization;
- positional effects;
- Currier A/B or scribal-hand structure;
- section clustering;
- illustration/text correlation;
- quire/codicology;
- paleography;
- statistical-language comparison;
- cipher/generator testing;
- hoax/gibberish testing;
- semantic or decipherment claim;
- historical provenance;
- mixed workflow.

For each classification, state:

- what the question asks;
- what data is needed;
- what would count as evidence;
- what would count as a control;
- what would falsify the hypothesis;
- what would not be enough for a claim.

### 3. Direct observations

Record direct observations before inference.

Direct observations should describe what is present in the source, image, transcription, or output.

Good observations:

- “Folio f1r contains a large plant illustration and several text blocks.”
- “The EVA transcription source marks this token as `qokedy`.”
- “This folio is labeled Currier A in the imported metadata.”
- “The word occurs more often at line start in this transcription.”

Bad observations:

- “This plant is sunflower.”
- “This glyph means P.”
- “This word means water.”
- “The manuscript is encoded Latin.”
- “The statistical pattern proves a natural language.”

Each observation should include:

- observation ID;
- statement;
- source;
- source type;
- confidence;
- folio/region/token range when useful;
- data version;
- access date.

### 4. Workstream selection

Build independent workstreams based on the research classification.

Do not run every workstream by default.

Each workstream must have:

- goal;
- input data;
- method;
- expected output;
- control or baseline;
- success condition;
- falsification condition;
- stop condition.

## Workstream modules

### Source provenance workstream

Use this when the project needs to acquire, verify, or compare source data.

Tasks:

- register source;
- download or snapshot source if allowed;
- compute checksum;
- record source version;
- record license/usage notes;
- identify derivative chain;
- identify missing coverage;
- identify source conflicts.

Do not compare analytical results across sources until source differences are documented.

### Folio acquisition and alignment

Use this when connecting images, folio labels, transcription lines, quire structure, or section labels.

Record:

- folio ID;
- recto/verso;
- image source;
- transcription source;
- section label;
- Currier label when available;
- quire or gathering notes;
- missing/uncertain folios;
- line count;
- paragraph/label status.

A folio alignment claim must cite both image and transcription source.

### Transcription normalization

Use this when preparing EVA or other transcription systems for analysis.

Record:

- transcription source;
- glyph inventory;
- uncertain glyph markers;
- spaces/token boundaries;
- line boundaries;
- paragraph markers;
- labels vs running text;
- editorial symbols;
- normalization rules.

Never treat normalized text as raw manuscript evidence.

Every normalization must be reversible or documented as lossy.

### Glyph inventory

Use this when studying symbol frequencies or character classes.

Produce:

- glyph count table;
- rare glyph table;
- folio/section distribution;
- transcription-source comparison;
- uncertainty notes.

Do not infer phonetic or semantic values from inventory alone.

### Token and word statistics

Use this when studying word-like units.

Declare tokenization rules before counting.

Produce:

- token frequency table;
- type/token ratio;
- rare token list;
- repeated token patterns;
- section/folio breakdown;
- comparison across transcriptions.

Do not call tokens “words” without qualification.

### Positional-effects workstream

Use this for line-start, line-end, paragraph-start, label, or within-token position studies.

Record:

- position definition;
- excluded lines or labels;
- folio/section stratification;
- shuffled controls;
- effect sizes;
- confidence intervals when useful.

A positional claim must survive at least one baseline or shuffled control.

### Currier A/B and scribal-hand structure

Use this when testing known manuscript partitions or discovering structure.

Record:

- imported labels;
- features used;
- model or clustering method;
- train/test split;
- held-out evaluation;
- confusion table;
- folios that disagree;
- whether labels were used during feature selection.

Do not claim discovery if the method was tuned using the target labels.

### Section clustering

Use this when comparing text structure to conventional sections such as herbal, astronomical/astrological, biological/balneological, cosmological, pharmaceutical, or recipe-like pages.

Record:

- section source;
- feature set;
- clustering method;
- number of clusters;
- stability test;
- comparison with illustration/section labels;
- competing interpretation.

Do not treat cluster alignment as semantic translation.

### Illustration-text correlation

Use this when relating drawings to text.

Record:

- illustration classification;
- who supplied the classification;
- competing classifications;
- text region linked to illustration;
- statistical test;
- control set.

Do not identify plants, stars, body parts, vessels, or maps from resemblance alone.

A biological or botanical claim requires competing identifications and art-historical uncertainty.

### Cipher and generator testing

Use this when evaluating cipher-like, generator-like, hoax, grille, template, or algorithmic production models.

Record:

- model class;
- parameters;
- training data;
- generated data;
- target signatures;
- controls;
- failure signatures;
- parameter search limits.

A model is not supported merely because it reproduces one metric. It must reproduce a predeclared signature set and fail gracefully on held-out tests.

### Language-family comparison

Use this when comparing Voynichese to known-language corpora.

Record:

- comparison corpus;
- language samples;
- script/transliteration system;
- preprocessing;
- features;
- baselines;
- confounds;
- held-out tests.

Do not infer language identity from a few lexical similarities, frequency similarities, or isolated names.

### Semantic or decipherment claim

Use this only when a hypothesis proposes meaning.

Minimum requirements:

- explicit mapping;
- reproducible decoding procedure;
- declared scope;
- training/development set;
- held-out validation set;
- predictions before checking;
- competing mappings;
- failure cases;
- independent review;
- claim validation.

A semantic claim that cannot predict unseen text is suspended by default.

## Candidate queue mode

When a research path stalls, do not continue open-ended browsing or keep proposing variants of the same weak theory.

Switch to candidate queue mode.

A candidate queue is a bounded list of possible:

- folios;
- transcriptions;
- glyph parses;
- tokenization rules;
- features;
- language families;
- cipher models;
- generator models;
- illustration identifications;
- source datasets;
- historical hypotheses;
- validation tests.

Each candidate should include:

- candidate ID;
- candidate name;
- component type;
- why it is included;
- supporting observations;
- contradicting observations;
- test needed to confirm it;
- test needed to reject it;
- confidence;
- status.

Allowed statuses:

- queued;
- inspected;
- rejected;
- suspended;
- weak partial;
- active;
- supported.

Inspect candidates in bounded batches, then update the queue before continuing.

Do not expand a queue only because items remain. Continue only if remaining candidates test a materially different assumption.

## Hypotheses

Record separate hypotheses for:

- source provenance;
- folio alignment;
- glyph inventory;
- tokenization;
- positional pattern;
- section structure;
- Currier/scribe distinction;
- illustration correlation;
- cipher/generator model;
- language comparison;
- semantic mapping;
- historical provenance.

Every hypothesis must include:

- ID;
- component;
- candidate;
- supporting observation IDs;
- contradicting observation IDs;
- assumptions;
- confidence;
- falsification test;
- status;
- created/updated timestamp.

Do not merge statistical, linguistic, and semantic hypotheses too early.

## Experiments

Every experiment must include:

- experiment ID;
- research question;
- preregistered hypothesis when possible;
- input sources and versions;
- preprocessing steps;
- script or notebook path;
- parameters;
- baseline/control;
- output files;
- result summary;
- limitations;
- next action.

Experiments should be reproducible from repository files or documented external sources.

## Claim validation

Before accepting a claim, create a claim-validation record.

Claims are classified by level:

- Level 0: raw observation.
- Level 1: descriptive pattern.
- Level 2: replicated pattern with controls.
- Level 3: predictive model on held-out data.
- Level 4: interpretive historical, linguistic, or structural hypothesis.
- Level 5: decipherment or semantic claim.

A claim-validation record must include:

- exact claim;
- claim level;
- scope;
- supporting observations;
- supporting experiments;
- contradicting evidence;
- controls/baselines;
- held-out validation if relevant;
- assumptions;
- limitations;
- reviewer notes;
- decision.

Allowed decisions:

- accepted as observation;
- supported pattern;
- active hypothesis;
- suspended;
- rejected;
- blocked pending validation.

Level 5 claims are blocked unless `policy.json` explicitly allows them and the claim gate passes.

## Claim gate

Before promoting a claim, run the claim gate.

The claim gate checks:

- required evidence for claim level;
- source provenance;
- transcription/version declaration;
- supporting observations;
- supporting experiments;
- controls/baselines;
- held-out validation when required;
- contradicting evidence;
- overclaiming language;
- reproducibility.

Do not promote a claim when the gate rejects it.

Do not promote a claim just because it is interesting.

## Adversarial review

Before promoting any Level 2+ claim, ask:

1. What is the weakest assumption?
2. What would falsify this claim?
3. Is this based on one transcription or one preprocessing choice?
4. Does the claim survive a shuffled or random baseline?
5. Does it survive another transcription source?
6. Is the effect local to a section, folio, scribe/Currier class, or line position?
7. Could the pattern be a transcription artifact?
8. Could the pattern be caused by tokenization?
9. Could the pattern be caused by folio order or missing pages?
10. Does the method predict held-out data?
11. Is the claim over-specific?
12. What competing hypothesis explains the same evidence?

For semantic claims, also ask:

- Does the mapping decode unseen text?
- Are predictions made before checking?
- Are failures recorded?
- Does the mapping produce grammatical text systematically, not selectively?
- Could the result be produced by flexible matching or cherry-picking?

## Rejection and suspension handling

After a failed experiment or claim rejection:

1. Record the exact claim or hypothesis.
2. Record the evidence that failed.
3. Identify the weakest component.
4. Decide whether the failure weakens:
   - source provenance;
   - transcription;
   - tokenization;
   - feature choice;
   - model class;
   - semantic mapping;
   - validation method;
   - scope only.
5. Revise or suspend the hypothesis.
6. Require materially new evidence or method before retrying.

Do not merely rotate:

- languages;
- glyph values;
- plant names;
- zodiac interpretations;
- abbreviations;
- cipher keys;
- token boundaries;
- section labels;
- model parameters.

## Human-review stop condition

Produce a stop report when:

- all active branches are exhausted;
- remaining work repeats the same failed pattern;
- required data is unavailable;
- tools cannot access a necessary source;
- only weak variants remain;
- the next action would be guessing;
- the claim requires expertise outside the project without sources.

The report should state:

- what was tried;
- what failed;
- what remains possible;
- what exact evidence would reopen the branch;
- what should not be claimed.

## Deliverables

Maintain:

- `data/metadata/source_registry.json`;
- `sources/source_registry.md`;
- `folios/<folio-id>/observations/`;
- `hypotheses/*.json`;
- `experiments/<experiment-id>/`;
- `claim_validations/*.json`;
- `reports/*.md`;
- scripts and notebooks needed to reproduce experiments.

Every meaningful research step should leave a trace.

If a new workflow is created because of a failure pattern, update the framework generically. Do not add instructions that only support a favorite theory.
