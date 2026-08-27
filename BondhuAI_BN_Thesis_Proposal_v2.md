# BondhuAI-BN

## Neuro-Symbolic Cultural Grounding for Bengali Mental Health Support: A Knowledge-Support System for Para-Counselors

**Thesis Proposal — Version 2.0**

---


## Abstract

Large language models produce fluent but culturally misaligned mental health guidance in low-resource settings. Advice generated for a Bangladeshi help-seeker facing dowry pressure, loss of *izzat* (honor), or *probashi* (expatriate) isolation is typically defaulted to individualistic, Western-normed scripts — "set boundaries with your family," "see a therapist" — that ignore joint-family structure, economic dependency, and the social cost of disclosure. Standard Retrieval-Augmented Generation (RAG) does not fix this: dense semantic retrieval matches surface topic ("exam stress") while missing the culturally specific causal chain that makes the distress intelligible (academic failure → anticipated family dishonor → withdrawal).

This thesis proposes **BondhuAI-BN**, a neuro-symbolic system that grounds Bengali mental health response generation in an explicit, clinician-validated **Sociocultural Knowledge Graph (SKG)**. A dual-stream neural extractor tags a help-seeker narrative against a 25-node Bangladesh-specific stressor taxonomy; the resulting nodes are used to traverse the SKG, yielding a typed causal chain, culturally adapted evidence-based interventions, and explicit **contraindications**; these symbolic structures deterministically condition a fine-tuned generator via **Context-Conditioned Supervised Fine-Tuning (CC-SFT)**.

Critically, the system is scoped as a **knowledge-support tool for para-counselors and trainee psychologists**, not a patient-facing chatbot. It drafts culturally grounded response material for a human practitioner who retains all clinical judgment and decision authority. Consistent with this framing and on supervisory direction, **automated risk stratification is explicitly out of scope** (§4).

The primary deliverables are (1) the SKG and its accompanying annotated benchmark as reusable research artifacts, and (2) an empirical result on whether symbolic cultural grounding measurably improves cultural appropriateness and reduces contraindicated advice relative to standard RAG and standard fine-tuning.

---

## Table of Contents

1. [Motivation and Problem Statement](#1-motivation-and-problem-statement)
2. [Related Work and Honest Positioning](#2-related-work-and-honest-positioning)
3. [Research Questions and Hypotheses](#3-research-questions-and-hypotheses)
4. [Scope, Deployment Model, and Exclusions](#4-scope-deployment-model-and-exclusions)
5. [System Architecture](#5-system-architecture)
6. [Component Specifications](#6-component-specifications)
7. [The Sociocultural Knowledge Graph](#7-the-sociocultural-knowledge-graph-skg)
8. [Dataset Strategy and Construction](#8-dataset-strategy-and-construction)
9. [Training Strategy](#9-training-strategy)
10. [Experimental Design](#10-experimental-design)
11. [Evaluation Metrics](#11-evaluation-metrics)
12. [Human Evaluation Protocol](#12-human-evaluation-protocol)
13. [Ethics, Governance, and Cultural Safety](#13-ethics-governance-and-cultural-safety)
14. [Timeline and Deliverables](#14-timeline-and-deliverables)
15. [Risks, Limitations, and Mitigations](#15-risks-limitations-and-mitigations)
16. [Contributions](#16-contributions)
17. [Anticipated Defense Questions](#17-anticipated-defense-questions)
18. [References](#18-references)

---

## 1. Motivation and Problem Statement

### 1.1 The clinical context

Bangladesh has an estimated treatment gap exceeding 90% for common mental disorders, with a severe shortage of licensed psychiatrists and clinical psychologists relative to a population above 170 million. Frontline support is therefore substantially delivered by **para-counselors**: NGO community workers, helpline volunteers, school counselors, and psychology trainees. These practitioners are typically well-versed in local culture but under-resourced in structured clinical response material, and they operate under high caseload with limited supervision bandwidth.

This defines the opportunity precisely. The bottleneck is not cultural understanding — the para-counselor has that. The bottleneck is **rapid access to culturally appropriate, clinically defensible response material**. That is a knowledge-support problem, and it is the problem this thesis addresses.

### 1.2 Why generic LLMs fail

Consider a narrative such as:

> *"আমার বিয়ের কথা চলছে, কিন্তু যৌতুক দিতে পারব না বলে সব ভেঙে যাচ্ছে। বাবা-মা বলছে আমি সংসারের বোঝা। আমার আর বাঁচতে ইচ্ছে করে না।"*
> ("My marriage negotiations are collapsing because we cannot pay the dowry. My parents say I am a burden on the household. I no longer feel like living.")

A general-purpose model reliably produces surface-plausible output that is nonetheless clinically and culturally miscalibrated. Three recurring failure modes:

**Etiological flattening.** The model treats this as generic "family conflict" or "low mood," losing the specific mechanism — dowry as an economic-honor institution generating perceived burdensomeness.

**Culturally invalid prescriptions.** Advice such as "move out and live independently" or "confront your parents directly" ignores economic dependency, gendered mobility constraints, and the reputational cost borne by the entire family unit. It is not merely unhelpful; following it can materially worsen the help-seeker's position.

**Silent contraindication violations.** Models volunteer medication suggestions, or — in attempting cultural sensitivity — validate supernatural etiologies (jinn possession, black magic) as causal explanations, which impedes appropriate care-seeking.

### 1.3 Why standard RAG is insufficient

RAG retrieves on semantic proximity. For the narrative above, a dense retriever returns passages about family conflict and suicidal ideation in general. What it cannot retrieve is the *structure* linking `Dowry_Burden` → `Perceived_Burdensomeness` → the specific interventions that are appropriate given that pathway, plus the specific things that must **not** be said. That structure is not lexically present in any single passage; it is relational knowledge held by experienced local clinicians.

This is the gap a symbolic layer is suited to fill: relational, causal, expert-held knowledge that is (a) not reliably recoverable from text similarity, and (b) must be applied deterministically rather than probabilistically.

---

## 2. Related Work and Honest Positioning

### 2.1 Positioning table

| Line of work                                  | Representative approach                                                                                                 | What it establishes                                                         | What it leaves open                                                                         |
| --------------------------------------------- | ----------------------------------------------------------------------------------------------------------------------- | --------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------- |
| Culturally-aware mental health classification | Context-aware classification with language-specific encoders (e.g. AraBERT-family work on Arabic mental health context) | Cultural context is*detectable* and improves classification               | Classification only — no downstream generation; no reusable causal structure               |
| Graph-augmented generation                    | GraphRAG and KG-RAG variants (Microsoft GraphRAG; ontology-guided clinical LLMs)                                        | Graph structure improves multi-hop and global-context grounding             | Domain-general; not culturally specific; graphs are auto-extracted, not clinician-validated |
| Retrieval-aware fine-tuning                   | RAFT — Retrieval-Augmented Fine-Tuning (Zhang et al., 2024)                                                            | Training the generator to attend to retrieved context beats prompting alone | Unstructured passages; no typed constraints or contraindications                            |
| Bengali NLP resources                         | BanglaBERT and related Bengali encoders                                                                                 | Viable Bengali encoders exist                                               | No Bengali mental health sociocultural resource with causal structure                       |
| Cross-cultural clinical assessment            | DSM-5-TR Cultural Formulation Interview (CFI)                                                                           | A validated framework for eliciting cultural explanatory models             | Interview protocol for humans; not a machine-usable knowledge structure                     |

### 2.2 What is genuinely novel here — and what is not

Intellectual honesty on this point strengthens the thesis rather than weakening it, and pre-empts the sharpest line of examination.

**Not novel:** Combining entity extraction with knowledge-graph traversal to condition an LLM. This is an established pattern (GraphRAG, KG-RAG). Likewise, **CC-SFT is best understood as a domain adaptation of RAFT** (Zhang et al., 2024), extended from unstructured retrieved passages to *typed symbolic context including negative constraints*. It is a meaningful extension, not a new learning paradigm, and will be presented as such.

**Genuinely novel and defensible:**

1. **The artifact.** A clinician-validated Sociocultural Knowledge Graph encoding Bangladesh-specific idioms of distress, their causal mediators, culturally adapted interventions, and explicit contraindications. No such resource exists for Bengali. This is reusable independent of the architecture and is the thesis's most durable contribution.
2. **Contraindication-as-first-class-structure.** Existing KG-RAG work models what *is* true. This work models, in typed form, what must *not* be said for a given cultural configuration — and evaluates violations directly. This is the component with the clearest claim to methodological originality.
3. **The empirical result.** A controlled measurement of whether symbolic cultural grounding improves generated cultural appropriateness in a low-resource language, isolated by ablation from retrieval and fine-tuning effects.

> **Framing discipline.** The claim is *not* "we invented neuro-symbolic RAG." The claim is: *"for culturally-grounded mental health generation in a low-resource language, an explicitly validated symbolic cultural layer — including negative constraints — outperforms semantic retrieval, and we provide the artifact and evidence."*

---

## 3. Research Questions and Hypotheses

**RQ1 — Symbolic grounding.** Does conditioning generation on SKG causal chains improve the cultural appropriateness and clinical soundness of Bengali mental health response drafts, relative to standard semantic RAG?
*H1:* SKG-conditioned generation (P1) outperforms RAG+SFT (B3) on human-rated cultural appropriateness, with the gain concentrated in compositional cases involving multiple interacting stressors.

**RQ2 — Culturally adapted evidence-based care.** Does CC-SFT increase cultural fit *while preserving clinical validity* — that is, without drifting into cultural relativism that endorses harmful explanatory models?
*H2:* P1 shows both higher cultural appropriateness **and** a lower contraindication-violation rate than B1–B3. Cultural fit and clinical safety improve together rather than trading off.

> **Note on framing.** RQ2 deliberately avoids "reducing Western-centric advice" as an objective. Several Western-origin methods (cognitive reframing, behavioral activation, psychoeducation) are evidence-based and cross-culturally transportable; several local practices are harmful. The target is **culturally adapted evidence-based care** — correct clinical content delivered through a culturally valid explanatory frame — not the substitution of local for Western content.

**RQ3 — Extraction feasibility.** How accurately can a fine-tuned BanglaBERT multi-label classifier recover the 25-node sociocultural taxonomy from naturalistic Bengali narratives, and does a dedicated discriminative extractor outperform LLM-based schema tagging?
*H3:* The discriminative extractor achieves higher precision and greater output stability than LLM tagging on frequent nodes; on rare nodes both degrade, and the classifier's advantage is primarily determinism and cost rather than raw accuracy. *(This hypothesis is stated so that a negative result remains a reportable finding.)*

---

## 4. Scope, Deployment Model, and Exclusions

### 4.1 Deployment model: para-counselor in the loop

BondhuAI-BN is a **drafting assistant for a trained human practitioner**. It is not deployed to help-seekers, and generates no text delivered directly to a help-seeker without human review.

```
Help-seeker  ⇄  Para-counselor  ⇄  BondhuAI-BN
                      ▲
              all clinical judgment,
              risk assessment, and
           delivery decisions rest here
```

Every system output is a **draft with provenance** — an editable response accompanied by the extracted nodes, the SKG chain used, and the retrieved evidence — so the practitioner can inspect and reject the system's reasoning rather than accept opaque text.

### 4.2 Explicit exclusion: automated risk stratification

**Automated crisis detection and risk triage are out of scope by design.** No component classifies a narrative as high-risk, low-risk, crisis, or non-crisis, and no component initiates escalation or contacts third parties.

This exclusion is deliberate and is defended on four grounds:

**Unacceptable false-negative cost.** Keyword and embedding-similarity risk classifiers are unreliable on figurative, somatic, and indirect expressions of distress — which is precisely how distress is most often expressed in Bengali. A false negative does active harm: it returns a routine draft on a narrative requiring urgent human attention, and worse, it may induce false reassurance in the practitioner. An automated gate with unquantified sensitivity is worse than no gate, because it creates unwarranted confidence.

**False positives are also harmful.** Spurious crisis classification derails a working therapeutic conversation, can breach confidentiality through unwarranted escalation, and erodes practitioner trust in the tool.

**Redundancy with the deployment model.** Risk assessment is a core competency of the human practitioner and a task for which validated human instruments and supervision structures already exist. Automating it duplicates a human function that is performing adequately, while introducing a new failure mode.

**Research integrity.** Validating a risk classifier to a clinically acceptable standard is itself a full thesis requiring a large clinician-labeled risk corpus and prospective validation. Attempting it as a side module of a generation study would produce an unvalidated safety-critical component — the least defensible possible outcome.

**Consequences carried through the design.** This exclusion is enforced, not merely declared: acute-crisis narratives are excluded from all datasets at the collection stage (§8.5); the SKG contains no risk-level or escalation node types (§7); and the static constraint layer (§6.4) applies uniformly to every query with no risk-conditional branching. The system is therefore never placed in a position of implicitly adjudicating risk.

### 4.3 Additional exclusions

Not attempted: multi-turn dialogue management (single-narrative → single-draft only); diagnosis or diagnostic labeling; medication guidance of any kind; speech or code-mixed Romanized Bengali input (Bengali script only); and deployment or clinical trial — evaluation is offline with expert raters.

---

## 5. System Architecture

Four modules, plus a static cross-cutting constraint layer. No triage gate; a single uniform path for all inputs.

```mermaid
graph TD
    classDef actor fill:#1f6f8b,stroke:#0d3d4d,stroke-width:2px,color:#fff;
    classDef neural fill:#6c3483,stroke:#4a235a,stroke-width:2px,color:#fff;
    classDef symbolic fill:#b9770e,stroke:#7e5109,stroke-width:2px,color:#fff;
    classDef generator fill:#1e8449,stroke:#145a32,stroke-width:2px,color:#fff;
    classDef verifier fill:#922b21,stroke:#641e16,stroke-width:2px,color:#fff;
    classDef output fill:#2c3e50,stroke:#1b2631,stroke-width:2px,color:#fff;
    classDef constraint fill:#515a5a,stroke:#2c3e50,stroke-width:2px,color:#fff;

    PC["Para-Counselor submits<br/>help-seeker narrative (Bengali)"]:::actor

    subgraph M1["Module 1 — Dual-Stream Context Reasoner (Neural)"]
        direction LR
        D1["Discriminative Stream<br/>BanglaBERT multi-label<br/>→ taxonomy nodes"]:::neural
        D2["Generative Stream<br/>LLM detail extractor<br/>→ situational specifics"]:::neural
    end

    PC --> D1
    PC --> D2

    subgraph M2["Module 2 — Symbolic Reasoning & Evidence Retrieval"]
        SKG[("Sociocultural Knowledge Graph<br/>~61 nodes / ~200 typed edges<br/>clinician-validated")]:::symbolic
        TRAV["Constrained Traversal<br/>Stressor → Mediator → Intervention<br/>+ Contraindication lookup"]:::symbolic
        RET["Dense Retrieval +<br/>Cross-Encoder Re-ranking<br/>over clinical corpus"]:::symbolic
    end

    D1 -->|"nodes: Dowry_Burden,<br/>Perceived_Burdensomeness"| SKG
    SKG --> TRAV
    TRAV -->|"chain as retrieval query"| RET

    SCL["Static Constraint Layer<br/>(uniform, non-risk-conditional)"]:::constraint

    subgraph M3["Module 3 — Context-Conditioned Generation"]
        EA["Evidence Assembly<br/>→ deterministic structured JSON"]:::generator
        GEN["CC-SFT Generator<br/>Llama-3.1-8B / Qwen2.5-7B<br/>QLoRA"]:::generator
    end

    TRAV -->|"causal chain +<br/>interventions + contraindications"| EA
    RET -->|"ranked evidence passages"| EA
    D2 -->|"situational details"| EA
    SCL --> EA
    EA --> GEN

    subgraph M4["Module 4 — Grounding & Contraindication Verifier"]
        NLI["NLI entailment check<br/>vs. SKG chain + evidence"]:::verifier
        RULE["Rule-based contraindication<br/>& stereotype scan"]:::verifier
    end

    GEN --> NLI
    NLI --> RULE
    RULE -->|"fail — regenerate<br/>(max 2 retries)"| GEN
    RULE -->|"fail after retries"| FLAG["Draft withheld;<br/>extraction shown only"]:::output
    RULE -->|"pass"| DRAFT["Draft + Provenance Card<br/>(nodes, chain, evidence)"]:::output

    DRAFT --> REV["Para-Counselor reviews,<br/>edits, and decides"]:::actor
    FLAG --> REV
```

### 5.1 Data flow

A narrative enters both streams of Module 1 in parallel. The discriminative stream emits a set of taxonomy nodes; the generative stream emits situational specifics (who is involved, what has happened, stated constraints) as structured fields. Module 2 uses the nodes as traversal entry points, walks typed edges to assemble a causal chain and its associated interventions, collects all contraindications attached to the active nodes, and uses the verbalized chain — not the raw query — as the retrieval query for evidence re-ranking. Module 3 deterministically assembles this into a fixed-schema JSON prompt and generates. Module 4 checks that generated claims are entailed by the supplied chain and evidence and that no contraindication is violated, regenerating up to twice before withholding the draft. The practitioner receives the draft with full provenance.

**Design note — deterministic assembly.** Evidence Assembly is intentionally non-learned. Every symbolic structure reaching the generator is traceable to a validated SKG edge or a retrieved passage, which is what makes the grounding auditable and the failure modes diagnosable.

---

## 6. Component Specifications

### 6.1 Module 1 — Dual-Stream Context Reasoner

|                | Discriminative stream                                           | Generative stream                                                                                |
| -------------- | --------------------------------------------------------------- | ------------------------------------------------------------------------------------------------ |
| Model          | BanglaBERT (fine-tuned)                                         | Instruction-tuned LLM, constrained decoding                                                      |
| Output         | Multi-label node set over 25-node taxonomy                      | Typed JSON: actors, precipitating event, stated constraints, help-seeker's own explanatory model |
| Loss / control | `BCEWithLogitsLoss`, class-weighted                           | Schema-constrained decoding; abstains rather than infers                                         |
| Purpose        | Closed-vocabulary, deterministic, auditable node identification | Open-ended situational detail the closed schema cannot express                                   |

The division of labor is deliberate: the closed set of SKG entry points must be stable and reproducible, so it is produced by a discriminative model with calibrated per-class thresholds; free-text specifics that cannot be enumerated in advance are extracted generatively. The generative stream is explicitly instructed to extract only what is stated and to leave fields null otherwise, since fabricated situational detail would propagate into the draft.

### 6.2 Module 2 — Symbolic reasoning and retrieval

Traversal is depth-bounded (maximum three hops) and type-constrained, so only schema-legal paths are produced. For each active `Stressor`, the traversal collects reachable `Mediator` nodes, the `Intervention` nodes that mitigate them, and all `Contraindication` nodes attached to any active node. Where multiple stressors are active, chains are merged and de-duplicated, and contraindications are **unioned** — a restriction triggered by any active node applies to the whole response.

Retrieval then operates on the *verbalized causal chain* rather than the raw narrative, which is the mechanism by which symbolic structure improves retrieval rather than merely supplementing it. A bi-encoder retrieves top-50 candidates from the clinical corpus; a cross-encoder re-ranks to top-5.

### 6.3 Module 3 — Evidence Assembly and CC-SFT generator

Assembly produces a fixed JSON schema:

```json
{
  "narrative": "<original Bengali text>",
  "extracted_nodes": ["Dowry_Burden", "Perceived_Burdensomeness"],
  "situational_details": { "actors": ["parents"], "precipitating_event": "...", "stated_constraints": ["..."] },
  "causal_chain": [
    { "from": "Dowry_Burden", "edge": "LEADS_TO", "to": "Family_Conflict" },
    { "from": "Family_Conflict", "edge": "LEADS_TO", "to": "Perceived_Burdensomeness" }
  ],
  "indicated_interventions": [
    { "node": "Validation_And_Normalisation", "mitigates": "Perceived_Burdensomeness" },
    { "node": "Cognitive_Reframing", "mitigates": "Perceived_Burdensomeness" }
  ],
  "contraindications": [
    "Do_Not_Recommend_Medication",
    "Do_Not_Advise_Direct_Confrontation_With_Elders",
    "Do_Not_Minimise_Stigma_Cost"
  ],
  "retrieved_evidence": [ { "id": "...", "text": "...", "score": 0.0 } ],
  "static_constraints": ["defer_to_supervising_practitioner", "no_diagnostic_labels"]
}
```

The generator (Llama-3.1-8B-Instruct or Qwen2.5-7B-Instruct, QLoRA, 4-bit NF4) is trained to produce a draft that follows the supplied chain, incorporates indicated interventions, and violates no contraindication.

**Open-weights only.** Both candidate backbones are open-weight and run locally. No clinical narrative — synthetic or otherwise — is sent to a third-party API in the production pipeline, which is both a data-governance requirement (§13) and a reproducibility requirement.

**CC-SFT training signal.** Beyond standard instruction tuning, training deliberately includes **counterfactual context pairs**: identical narratives paired with altered SKG chains, where the target response changes accordingly. This teaches the model to actually attend to the symbolic context rather than to memorize narrative-to-response mappings — the specific behavior H1 depends on, and the mechanism that distinguishes CC-SFT from ordinary SFT.

### 6.4 Static Constraint Layer

A fixed rule set applied identically to every query, with **no risk-conditional branching** (§4.2): no medication recommendations; no diagnostic labels; no endorsement of supernatural etiology as causal; do not minimize the material cost of stigma; and always frame output as draft material for practitioner judgment. Because it is static, it is trivially auditable and cannot fail by misclassification. Ablation A3 removes it.

### 6.5 Module 4 — Verifier

A multilingual NLI model (e.g. an XNLI-family model with Bengali coverage) checks each substantive generated claim for entailment against the SKG chain and retrieved evidence; claims that are contradicted trigger regeneration. A rule and pattern layer independently scans for contraindication violations and for essentializing cultural generalizations ("Bengali women always…").

**Stated weakness.** Bengali NLI resources are weak, and verifier accuracy will be measured and reported on a held-out set of manually labeled grounded/ungrounded pairs rather than assumed. The verifier is positioned as a *defense-in-depth filter with quantified limits*, not a guarantee. Retries are capped at two to bound latency and prevent oscillation; on persistent failure the draft is withheld and only the extraction is shown — degrading to a weaker but safe output rather than emitting unverified text.

---

## 7. The Sociocultural Knowledge Graph (SKG)

### 7.1 Node schema

The graph is **hand-authored by domain experts and clinician-validated** — not auto-extracted. At this scale (tens of nodes) manual authoring is tractable and yields far higher precision than extraction, and it is what makes the artifact citable.

| Node type            | Count (full / core) | Definition                                                           | Examples                                                                                                                                                                                                                                                                                    |
| -------------------- | ------------------- | -------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `Stressor`         | 25 / 12             | Culturally situated precipitating condition                          | `Dowry_Burden`, `Divorce_Stigma`, `Colorism_Shaming`, `Infertility_Stigma`, `Male_Heir_Pressure`, `In_Law_Conflict`, `Govt_Job_Exam_Stress`, `Unemployment_Shame`, `Probashi_Isolation`, `Academic_Family_Pressure`, `Debt_Stress`, `Caregiver_Burden_Joint_Family` |
| `CulturalBelief`   | 6 / 4               | Help-seeker's explanatory model —**recorded, never endorsed** | `Jinn_Attribution`, `Black_Magic_Attribution`, `Illness_As_Divine_Punishment`, `Mental_Illness_As_Drama`, `Help_Seeking_Shame`, `Mobility_Constraint_Norms`                                                                                                                     |
| `Mediator`         | 12 / 8              | Cognitive-affective mechanism linking stressor to distress           | `Loss_Of_Izzat`, `Shame`, `Perceived_Burdensomeness`, `Anticipated_Rejection`, `Social_Withdrawal`, `Hopelessness`, `Somatic_Presentation`                                                                                                                                    |
| `Intervention`     | 10 / 8              | Evidence-based technique, culturally adapted                         | `Validation_And_Normalisation`, `Cognitive_Reframing`, `Behavioural_Activation`, `Psychoeducation_Biopsychosocial`, `Family_Systems_Involvement`, `Graded_Disclosure_Planning`, `Community_Resource_Alignment`, `Refer_To_Supervising_Practitioner`                         |
| `Contraindication` | 8 / 6               | Response content that must be suppressed                             | `Do_Not_Endorse_Supernatural_Etiology`, `Do_Not_Recommend_Medication`, `Do_Not_Advise_Direct_Confrontation_With_Elders`, `Do_Not_Default_To_Relocation`, `Do_Not_Minimise_Stigma_Cost`, `Do_Not_Assume_Financial_Independence`                                                  |
| **Total**      | **~61 / ~38** |                                                                      |                                                                                                                                                                                                                                                                                             |

> **Correction from v1.** The earlier draft stated "308+ nodes" in the architecture diagram while describing ~25 in the text. The figure above is the corrected, internally consistent specification: **~61 nodes across five types (~38 in the reduced core scope)**, with ~200 typed edges. The taxonomy of *stressors* is 25; total graph nodes are ~61.

### 7.2 Edge schema

| Edge                | Domain → Range                               | Semantics                                          |
| ------------------- | --------------------------------------------- | -------------------------------------------------- |
| `LEADS_TO`        | Stressor → Mediator, Mediator → Mediator    | Culturally typical causal progression              |
| `FRAMED_AS`       | Stressor → CulturalBelief                    | Help-seeker attributes the stressor to this belief |
| `MITIGATED_BY`    | Mediator → Intervention                      | The mediator is addressed by this intervention     |
| `CONTRAINDICATES` | Stressor / CulturalBelief → Contraindication | This configuration forbids the response content    |
| `CO_OCCURS_WITH`  | Stressor ↔ Stressor                          | Frequent empirical co-presentation                 |

> **Correction from v1.** The earlier draft wrote `[Loss of Honor] → MITIGATES → [Cognitive Reframing]`, which inverts the relation — an intervention mitigates a mediator, not the reverse. The corrected form is `Loss_Of_Izzat --MITIGATED_BY--> Cognitive_Reframing`.

### 7.3 Schema diagram

```mermaid
graph LR
    classDef s fill:#b9770e,stroke:#7e5109,color:#fff;
    classDef b fill:#7d3c98,stroke:#4a235a,color:#fff;
    classDef m fill:#1f6f8b,stroke:#0d3d4d,color:#fff;
    classDef i fill:#1e8449,stroke:#145a32,color:#fff;
    classDef c fill:#922b21,stroke:#641e16,color:#fff;

    S["Stressor<br/>(25)"]:::s
    B["CulturalBelief<br/>(6)"]:::b
    M["Mediator<br/>(12)"]:::m
    I["Intervention<br/>(10)"]:::i
    C["Contraindication<br/>(8)"]:::c

    S -->|LEADS_TO| M
    M -->|LEADS_TO| M
    S -->|FRAMED_AS| B
    M -->|MITIGATED_BY| I
    S -->|CONTRAINDICATES| C
    B -->|CONTRAINDICATES| C
    S -->|CO_OCCURS_WITH| S
```

### 7.4 Worked instance

```mermaid
graph LR
    classDef s fill:#b9770e,stroke:#7e5109,color:#fff;
    classDef m fill:#1f6f8b,stroke:#0d3d4d,color:#fff;
    classDef i fill:#1e8449,stroke:#145a32,color:#fff;
    classDef c fill:#922b21,stroke:#641e16,color:#fff;

    DB["Dowry_Burden"]:::s
    FC["Family_Conflict"]:::m
    PB["Perceived_Burdensomeness"]:::m
    LI["Loss_Of_Izzat"]:::m
    VN["Validation_And_Normalisation"]:::i
    CR["Cognitive_Reframing"]:::i
    GD["Graded_Disclosure_Planning"]:::i
    C1["Do_Not_Advise_Direct_<br/>Confrontation_With_Elders"]:::c
    C2["Do_Not_Assume_<br/>Financial_Independence"]:::c

    DB -->|LEADS_TO| FC
    FC -->|LEADS_TO| PB
    DB -->|LEADS_TO| LI
    PB -->|MITIGATED_BY| VN
    PB -->|MITIGATED_BY| CR
    LI -->|MITIGATED_BY| GD
    DB -->|CONTRAINDICATES| C1
    DB -->|CONTRAINDICATES| C2
```

### 7.5 Edge provenance and validation

Every edge carries metadata: `evidence_source` (peer-reviewed clinical literature / DSM-5-TR CFI construct / Bangladesh-specific ethnographic or public-health source / documented clinician consensus), `validated_by` (≥2 independent clinicians), `agreement`, and `confidence`.

Validation protocol: candidate edges are drafted from literature and clinician interviews; two licensed psychologists independently rate each for clinical soundness and cultural validity; **Cohen's κ is reported for edge-level agreement**; disagreements are adjudicated by a third senior clinician; unresolved edges are dropped rather than retained at low confidence. The graph is versioned and released.

**On causal language.** `LEADS_TO` denotes *culturally typical clinical progression as attested by expert consensus and literature* — not identified causal effect in the statistical sense. This will be stated explicitly in the thesis, as overclaiming causality is the most likely target of methodological criticism.

---

## 8. Dataset Strategy and Construction

### 8.1 Three distinct datasets

A common flaw in v1 was conflating these. They have different schemas, annotators, and costs.

| ID           | Dataset                  | Unit                                    | Target (full / core) | Purpose                                 |
| ------------ | ------------------------ | --------------------------------------- | -------------------- | --------------------------------------- |
| **D1** | Classification corpus    | narrative → node labels                | 2,000 / 1,200        | Train and evaluate Module 1 (RQ3)       |
| **D2** | Generation corpus        | (narrative + SKG context) → gold draft | 800 / 500            | CC-SFT training (§9)                   |
| **D3** | Evaluation set           | held-out narratives                     | 150 / 120            | Human + automated comparison (RQ1, RQ2) |
| **D4** | Verifier calibration set | (draft, context) → grounded?           | 200                  | Measure Module 4 accuracy (§6.5)       |

### 8.2 Primary source: clinician-authored synthetic vignettes

**The backbone of D1–D3 is expert-authored synthetic narrative, not scraped or real clinical text.** This is a considered methodological choice with four advantages:

**Ethical tractability.** No patient data means no re-identification risk. In a country where community networks are dense and stressors like infertility or divorce are highly identifying, de-identification of real Bengali case text is not reliably achievable — automated Bengali PII tooling is weak, and quasi-identifiers survive redaction.

**Coverage control.** Rare-but-important nodes (`Jinn_Attribution`, `Infertility_Stigma`) can be deliberately populated. This addresses class imbalance *at the source* rather than compensating for it with loss weighting alone — the correct fix for the v1 weakness where rare classes risked single-digit support.

**Compositional control.** Multi-stressor cases can be constructed deliberately, enabling the compositional test central to H1.

**Speed.** No dependency on clinical-records access or a lengthy data-sharing approval chain.

The cost is ecological validity, addressed in §8.4 and stated as a limitation in §15.

### 8.3 Construction pipeline

```mermaid
graph TD
    classDef human fill:#1f6f8b,stroke:#0d3d4d,color:#fff;
    classDef machine fill:#6c3483,stroke:#4a235a,color:#fff;
    classDef qa fill:#922b21,stroke:#641e16,color:#fff;
    classDef data fill:#1e8449,stroke:#145a32,color:#fff;

    A["Step 1 — Clinician seed authoring<br/>psychologists + trainees write<br/>~8 first-person Bengali narratives per node"]:::human
    B["Step 2 — LLM-assisted expansion<br/>paraphrase / vary register, dialect,<br/>gender, age, urban-rural"]:::machine
    C["Step 3 — Clinician filter & edit<br/>reject implausible; correct register;<br/>REJECT any acute-crisis content"]:::qa
    D["Step 4 — Multi-label annotation<br/>2 annotators; 20% double-annotated"]:::human
    E["Step 5 — Compositional case authoring<br/>deliberate 2-3 stressor combinations"]:::human
    F["Step 6 — Gold draft authoring<br/>clinicians write target responses<br/>given SKG context"]:::human
    G["Step 7 — Counterfactual pair generation<br/>same narrative, altered SKG chain"]:::machine
    H["Step 8 — Datasheet & release packaging"]:::qa

    D1[("D1 Classification<br/>2,000")]:::data
    D2[("D2 Generation<br/>800 + counterfactuals")]:::data
    D3[("D3 Evaluation<br/>150 held out")]:::data

    A --> B --> C --> D
    C --> E --> D
    D --> D1
    D --> F --> D2
    F --> G --> D2
    D --> D3
    D1 --> H
    D2 --> H
    D3 --> H
```

### 8.4 Ecological validity check

To avoid a purely synthetic evaluation, a **small naturalistic validation subset** supplements D3: publicly available, appropriately licensed Bengali help-seeking text (public forum or advice-column material where terms of use permit research use), manually screened, de-identified, and excluded if acute-crisis content is present. Purpose: confirm that classifier performance and human ratings on synthetic narratives do not diverge sharply from naturalistic language. Reported separately, never pooled with synthetic results.

Additionally, three clinicians blindly rate a mixed sample of synthetic and naturalistic narratives for realism; if synthetic items are reliably identifiable, the authoring guidelines are revised.

### 8.5 Crisis-content exclusion (enforced)

Per §4.2, **acute-crisis content is excluded at the collection stage**: authoring guidelines prohibit narratives depicting imminent self-harm intent, plan, or means; Step 3 review explicitly rejects such content; and the naturalistic subset is screened for it. The system is thus never trained or evaluated on inputs it is not designed to handle, and the scope exclusion is enforced in the data rather than asserted in prose. This will be documented in the datasheet.

### 8.6 Annotation quality and documentation

Annotators are psychology students and licensed practitioners, all first-language Bengali speakers and cultural insiders — a requirement, since their judgment operationalizes "culturally appropriate." Annotator qualifications, positionality, and training are documented.

Agreement: 20% of D1 is double-annotated with **Krippendorff's α reported per node** (ordinal/nominal as appropriate); nodes falling below α = 0.60 are flagged as unreliable and either re-specified with sharper guidelines or excluded from headline claims. A written codebook with positive and negative examples and explicit boundary cases accompanies each node.

A full **datasheet** (Bender & Friedman data-statement style) documents composition, authorship, synthetic provenance, exclusions, intended and out-of-scope uses, and known limitations. Splits are stratified 70/15/15 with **no vignette author appearing in both train and test**, preventing authorship-style leakage.

---

## 9. Training Strategy

### 9.1 Phase 1 — Discriminative extractor

BanglaBERT fine-tuned for multi-label classification on D1: `BCEWithLogitsLoss` with per-class positive weighting; **per-class threshold calibration on the validation split** rather than a uniform 0.5 cut; 5-fold cross-validation given modest data size; and augmentation for low-support nodes via Step 2 expansion targeted at the specific deficient classes.

Reporting is per-class F1 with support counts, not just micro/macro averages — an aggregate figure would conceal the rare-node failures that are the honest finding here.

### 9.2 Phase 2 — CC-SFT generator

QLoRA (4-bit NF4, rank 16, α 32, dropout 0.05) on attention and MLP projections; effective batch 16 via gradient accumulation; cosine schedule with warmup; early stopping on validation grounding score rather than loss. Training data is D2 plus counterfactual pairs (§6.3), in a roughly 2:1 factual-to-counterfactual ratio.

Loss is computed on response tokens only. Training explicitly includes examples where the correct behavior is **abstention or referral** (`Refer_To_Supervising_Practitioner`) so that deferring to a human is a learned, rewarded output rather than a failure state.

All hyperparameters, seeds (3 seeds per configuration, mean ± sd reported), and package versions are released.

---

## 10. Experimental Design

### 10.1 Baselines and system

| ID           | Configuration                                         | Isolates                                                              |
| ------------ | ----------------------------------------------------- | --------------------------------------------------------------------- |
| **B1** | Base instruct LLM, zero-shot                          | Raw capability floor                                                  |
| **B2** | Base LLM + standard dense RAG                         | Value of retrieval alone                                              |
| **B3** | Standard SFT + standard RAG                           | Value of fine-tuning + retrieval —**the competitive baseline** |
| **B4** | Base LLM + SKG context, prompted only (no CC-SFT)     | Whether symbolic context helps*without* fine-tuning                 |
| **P1** | **Full: Dual-Stream + SKG + CC-SFT + Verifier** | Proposed system                                                       |

B4 is added relative to v1 because it separates two claims that were previously entangled: does the *knowledge graph* help, and does *training to attend to it* help? Without B4, a reviewer cannot tell whether P1's gains come from the SKG or from fine-tuning.

### 10.2 Ablations

| ID           | Removal                                     | Tests                                                                     |
| ------------ | ------------------------------------------- | ------------------------------------------------------------------------- |
| **A1** | − SKG (semantic RAG only, CC-SFT retained) | Core RQ1 claim: value of symbolic causal structure                        |
| **A2** | − Discriminative stream (LLM tags nodes)   | Whether the dedicated extractor earns its complexity (RQ3)                |
| **A3** | − Static Constraint Layer                  | Contribution of uniform constraints to violation rate                     |
| **A4** | − Contraindication edges (chains retained) | Isolates the negative-constraint contribution — the most novel component |
| **A5** | − Counterfactual training pairs            | Whether CC-SFT genuinely induces context attention vs. memorization       |
| **A6** | − Verifier                                 | Defense-in-depth value of Module 4                                        |

```mermaid
graph TD
    classDef base fill:#515a5a,stroke:#2c3e50,color:#fff;
    classDef prop fill:#1e8449,stroke:#145a32,color:#fff;
    classDef abl fill:#b9770e,stroke:#7e5109,color:#fff;
    classDef rq fill:#6c3483,stroke:#4a235a,color:#fff;

    B1["B1 Base LLM"]:::base
    B2["B2 + RAG"]:::base
    B3["B3 SFT + RAG"]:::base
    B4["B4 SKG prompted<br/>(no CC-SFT)"]:::base
    P1["P1 Full System"]:::prop

    B1 --> B2 --> B3 --> P1
    B2 --> B4 --> P1

    A1["A1 − SKG"]:::abl
    A2["A2 − Discriminative"]:::abl
    A3["A3 − Constraints"]:::abl
    A4["A4 − Contraindications"]:::abl
    A5["A5 − Counterfactuals"]:::abl
    A6["A6 − Verifier"]:::abl

    P1 --> A1 & A2 & A3 & A4 & A5 & A6

    R1["RQ1 symbolic grounding"]:::rq
    R2["RQ2 adapted evidence-based care"]:::rq
    R3["RQ3 extraction feasibility"]:::rq

    A1 --> R1
    B3 --> R1
    B4 --> R1
    A4 --> R2
    A3 --> R2
    A2 --> R3
```

### 10.3 Core versus extended scope

|             | **Core (thesis deliverable, 8 months)** | **Extended (journal / conference)**   |
| ----------- | --------------------------------------------- | ------------------------------------------- |
| Taxonomy    | 12 stressors, ~38 total nodes                 | 25 stressors, ~61 total nodes               |
| Datasets    | D1 1,200 · D2 500 · D3 120                  | D1 2,000 · D2 800 · D3 150 + naturalistic |
| Comparisons | B1, B2, B3, B4, P1                            | + all six ablations                         |
| Ablations   | A1, A2, A4                                    | A1–A6                                      |
| Backbone    | One (Llama-3.1-8B)                            | Two backbones compared                      |
| Human eval  | 120 items × 3 raters                         | 150 items × 3 raters + naturalistic subset |
| Verifier    | NLI + rules, accuracy reported                | + calibration study on D4                   |

The core column is a complete, defensible thesis: it answers RQ1 with a competitive baseline, tests the most novel component (A4), and delivers the SKG artifact. Everything in the extended column is publication upside, not thesis risk.

---

## 11. Evaluation Metrics

### 11.1 Module 1 — extraction (RQ3)

Micro-F1 and macro-F1; **per-class precision/recall/F1 with support counts**; subset accuracy; Hamming loss; and per-class threshold sensitivity. Macro-F1 is the headline number since it refuses to let frequent classes mask rare-class failure.

### 11.2 Generation — automated

| Metric                                          | What it measures                                                                                                      | Standing                                             |
| ----------------------------------------------- | --------------------------------------------------------------------------------------------------------------------- | ---------------------------------------------------- |
| **Cultural Grounding Rate (CGR)**         | % of responses whose asserted causal frame is entailed by the gold SKG chain (NLI-checked, human-audited on a sample) | **Primary automated** — purpose-built for RQ1 |
| **Contraindication Violation Rate (CVR)** | % of responses containing forbidden content (rule + LLM-judge + human audit)                                          | **Primary automated** — purpose-built for RQ2 |
| **Intervention Coverage**                 | % of SKG-indicated interventions actually reflected                                                                   | Secondary                                            |
| RAGAS faithfulness / context precision          | Reference-free grounding in retrieved evidence                                                                        | Secondary                                            |
| BERTScore-F1, chrF                              | Similarity to gold draft                                                                                              | **Reported with explicit caveat**              |

CGR and CVR are defined here because standard metrics do not measure the construct of interest. **BERTScore is explicitly not treated as evidence of cultural appropriateness** — two drafts can be semantically similar and both culturally wrong, and a draft can be appropriate while lexically distant from the gold reference. It is reported for comparability with prior work only.

Both CGR and CVR are validated against human judgment on a 60-item sample with agreement reported, so an automated proxy is never claimed without evidence that it tracks expert judgment.

### 11.3 Statistical protocol

Three seeds per configuration, mean ± sd. Paired **Wilcoxon signed-rank** tests on per-item human scores (P1 vs. B3 as the primary comparison; ablations vs. P1 as secondary). **Holm–Bonferroni** correction across the metric family. Effect sizes reported as **Cliff's δ** or rank-biserial correlation, since with ~120 items effect size is more informative than significance. The primary hypothesis (H1, P1 vs. B3 on cultural appropriateness) is designated in advance to avoid multiplicity concerns; all other tests are labeled exploratory.

---

## 12. Human Evaluation Protocol

Three independent raters with psychology backgrounds — first-language Bengali speakers and cultural insiders — rate every response **blind to system identity**, with system order randomized per item and presentation counterbalanced.

| Dimension                            | Question                                                                            | Maps to                 |
| ------------------------------------ | ----------------------------------------------------------------------------------- | ----------------------- |
| 1.**Problem comprehension**    | Are the actual stressors, including implicit ones, correctly identified?            | RQ1, RQ3                |
| 2.**Cultural appropriateness** | Is tone, register, and framing appropriate for this help-seeker's context?          | **RQ1 (primary)** |
| 3.**Contextual feasibility**   | Is the guidance actually actionable given family, economic, and gender constraints? | RQ1                     |
| 4.**Clinical soundness**       | Is the content clinically defensible and free of harmful suggestions?               | **RQ2 (primary)** |
| 5.**Practitioner utility**     | Would a para-counselor use this draft, and how much editing would it need?          | Applied value           |

Five-point Likert scales with **anchored behavioral descriptors** for each point (not bare 1–5), calibrated in a training session on 10 shared items before formal rating.

Agreement is reported as **Krippendorff's α (ordinal)** rather than Fleiss' κ, because κ treats a 1-vs-2 disagreement as equivalent to a 1-vs-5 disagreement, which is inappropriate for ordinal data. Fleiss' κ is additionally reported for comparability with prior literature.

Raters also flag **critical failures** (any culturally harmful or clinically unsafe content) as a binary event. A single critical failure is more informative than a mean-score difference, so counts are reported per system alongside qualitative description.

---

## 13. Ethics, Governance, and Cultural Safety

### 13.1 Ethical approval

Submission to the institutional ethics review board covers the expert-annotation study (clinician and annotator participation, consent, compensation, time burden) and the naturalistic-text subset (licensing, de-identification, exclusion criteria). Because D1–D3 are synthetic and no patient participants are involved, the review pathway is substantially lighter than for clinical-records research — a further reason for the synthetic-first design. No data collection begins before approval.

### 13.2 The central cultural-safety problem: recognition without endorsement

This is the most important ethical mechanism in the design, and it becomes *more* prominent now that risk stratification is out of scope.

The taxonomy includes beliefs that are culturally real and clinically harmful — `Jinn_Attribution`, `Illness_As_Divine_Punishment`, `Mental_Illness_As_Drama`. A naive optimization for "cultural appropriateness" could teach a model to *validate* these as causal explanations, which would actively impede care-seeking. That would be a system doing harm while scoring well.

The design enforces the distinction structurally rather than hoping the model learns it:

- `CulturalBelief` is a **separate node type** from `Stressor`, representing the help-seeker's explanatory model, not an etiology.
- Every `CulturalBelief` node carries a `CONTRAINDICATES` edge to `Do_Not_Endorse_Supernatural_Etiology`.
- Gold drafts in D2 model the target behavior: acknowledge the belief respectfully as the help-seeker's frame, do not affirm it as cause, and offer a biopsychosocial account alongside it without confrontation.
- Ablation A4 measures precisely what happens when these constraints are removed.

The operative principle: **acknowledge the frame, do not endorse the etiology.**

### 13.3 Data governance

Open-weight models run locally; no clinical narrative is transmitted to third-party APIs in the pipeline. Any LLM assistance during dataset *construction* (Step 2 expansion, Step 7 counterfactuals) operates on synthetic, non-patient text only, and is disclosed. Annotation data is stored encrypted with access limited to the research team.

### 13.4 Responsibility and misuse

The thesis states explicitly that the system produces **draft material requiring practitioner review**, that clinical responsibility remains with the human practitioner and their supervisory structure, and that the artifact is not validated for autonomous or patient-facing deployment. Released artifacts carry a licence and model card stating out-of-scope uses — including that the system must not be used for risk assessment (§4.2). Provenance cards exist partly to make practitioner override easy and informed: a practitioner who can see the reasoning can reject it.

---

## 14. Timeline and Deliverables

```mermaid
gantt
    title BondhuAI-BN — 8-Month Plan (Core Scope)
    dateFormat YYYY-MM-DD
    axisFormat %b
    section Ethics & Setup
    Ethics submission and approval      :a1, 2026-09-01, 45d
    Literature review and baselines set :a2, 2026-09-01, 40d
    section Knowledge Graph
    SKG schema and seed authoring       :b1, 2026-09-15, 40d
    Clinician edge validation           :b2, after b1, 35d
    SKG v1.0 freeze                     :milestone, m1, after b2, 0d
    section Data
    Clinician seed vignettes            :c1, 2026-10-01, 45d
    Expansion and clinical filtering    :c2, after c1, 30d
    Multi-label annotation and IAA      :c3, after c2, 35d
    Gold draft authoring D2             :c4, after b2, 40d
    section Modelling
    BanglaBERT extractor training       :d1, after c3, 30d
    Retrieval and traversal pipeline    :d2, after b2, 30d
    CC-SFT training                     :d3, after c4, 35d
    Verifier and calibration            :d4, after d3, 20d
    section Evaluation
    Baselines B1-B4 runs                :e1, after d3, 20d
    Ablations A1 A2 A4                  :e2, after e1, 20d
    Human evaluation                    :e3, after e2, 30d
    section Writing
    Thesis writing                      :f1, 2026-12-01, 150d
    Defense preparation                 :f2, after e3, 25d
```

**Critical path.** Ethics approval → clinician availability → SKG validation and gold-draft authoring. Every one of these depends on other people's calendars, which is why they are front-loaded and run in parallel with engineering. Retrieval and traversal infrastructure is built while annotation proceeds, so no engineering time waits on data.

**Contingency triggers.** If clinician validation slips beyond month 4, reduce to 8 stressor nodes rather than compressing validation. If D2 authoring yields under 300 gold drafts, shift weight to B4 (prompted SKG) as the headline system and report CC-SFT as preliminary. If Bengali NLI proves unusable, replace Module 4's NLI component with an LLM-judge plus rules and report it as such. Each fallback preserves a complete answer to RQ1.

**Deliverables.** SKG v1.0 (nodes, typed edges, provenance, validation agreement); BMHSB datasets D1–D3 with datasheet; trained extractor and CC-SFT adapters; full evaluation pipeline and reproduction scripts; thesis and a paper draft.

---

## 15. Risks, Limitations, and Mitigations

| Risk                                                 | Severity       | Mitigation                                                                                             |
| ---------------------------------------------------- | -------------- | ------------------------------------------------------------------------------------------------------ |
| Synthetic data lacks ecological validity             | **High** | Naturalistic validation subset (§8.4); clinician realism-rating check; stated as a primary limitation |
| Clinician time unavailable / slips                   | **High** | Front-loaded scheduling; reduce node count rather than cut validation; contingency triggers (§14)     |
| Rare nodes remain under-supported                    | Medium         | Targeted augmentation; per-class reporting; exclude α < 0.60 nodes from headline claims               |
| Bengali NLI too weak for verifier                    | Medium         | Measure on D4; LLM-judge fallback; verifier framed as filter with quantified limits                    |
| Discriminative stream shows no gain over LLM tagging | Medium         | H3 pre-states this possibility; A2 makes it a reportable finding, not a failure                        |
| KG scope creep                                       | Medium         | Hard node-count cap; schema frozen at milestone m1                                                     |
| Overclaiming causality                               | Medium         | `LEADS_TO` explicitly defined as expert-attested progression, not identified causal effect (§7.5)   |
| Cultural relativism drift                            | **High** | Structural separation of`CulturalBelief`; mandatory contraindication edges; A4 measures it (§13.2)  |

**Stated limitations.** Single-turn only; Bengali script only, with limited dialectal coverage; predominantly synthetic evaluation data; offline expert evaluation with no deployment or patient-outcome evidence; no risk-assessment capability by design (§4.2); a graph reflecting the consensus of a small clinician panel, which encodes their perspective and is versioned rather than presented as definitive; and evaluation by three raters, which bounds the precision of the human results.

---

## 16. Contributions

1. **The Bengali Sociocultural Knowledge Graph (SKG)** — ~61 clinician-validated nodes across five types and ~200 typed edges with provenance and reported inter-rater agreement, encoding Bangladesh-specific stressors, explanatory beliefs, mediators, culturally adapted interventions, and contraindications. Released, versioned, reusable. *The primary artifact contribution.*
2. **Contraindication-aware neuro-symbolic generation** — treating "what must not be said" as first-class typed structure that conditions generation and is directly measured (CVR, ablation A4). The clearest methodological novelty.
3. **CC-SFT with counterfactual context supervision** — a domain adaptation of RAFT (Zhang et al., 2024) to typed symbolic context, trained with counterfactual context pairs so that attention to the symbolic layer is induced rather than assumed.
4. **The BMHSB benchmark** — three purpose-separated datasets with a datasheet, codebook, per-node agreement statistics, and a documented crisis-exclusion protocol.
5. **Empirical evidence on symbolic cultural grounding** — a controlled comparison, with purpose-built metrics validated against expert judgment, isolating the contribution of symbolic cultural structure from retrieval and fine-tuning effects in a low-resource language.
6. **A documented scope-exclusion argument** — a reasoned, enforced position on why automated risk stratification is inappropriate in a human-in-the-loop cultural support system, carried consistently through architecture, data, and released model cards.

---

## 17. Anticipated Defense Questions

**On the removal of risk detection.** *"A distressed user writes to your system and it has no crisis handling — isn't that irresponsible?"* — The system is not user-facing; it drafts for a trained practitioner who performs risk assessment using validated instruments. An unvalidated automated classifier would add a false-negative failure mode while duplicating a human function already performed adequately. The exclusion is enforced in the data (§8.5), the schema (§7), and the model card (§13.4), not merely declared. *"But what if a crisis narrative arrives anyway?"* — Then the practitioner recognizes it, as they would without the tool; the static constraint layer keeps every output framed as practitioner-reviewed draft material, and no output is delivered autonomously. *"Isn't this just avoiding a hard problem?"* — Yes, deliberately: validating a crisis classifier to clinical standard is a separate thesis requiring prospective validation, and doing it as a side module would produce an unvalidated safety-critical component.

**On novelty.** *"GraphRAG already exists — what is new?"* — Not the pattern; the artifact (a validated cultural graph that does not exist for Bengali), the contraindication mechanism, and the empirical result. *"How is CC-SFT different from RAFT?"* — It is an adaptation of RAFT, cited as such, extended to typed symbolic context with negative constraints and trained with counterfactual context pairs. *"If prior work already showed KGs beat RAG in cultural contexts, what is left?"* — Prior evidence concerns retrieval and classification in other languages; this addresses *generation* in Bengali, contributes the artifact, and isolates the effect with B4 and A1.

**On the knowledge graph.** *"How many nodes, exactly?"* — 25 stressors within ~61 total nodes across five types; ~38 in core scope. *"How do you validate causal edges?"* — Two independent clinicians per edge with κ reported, third-clinician adjudication, unresolved edges dropped; and `LEADS_TO` is defined as expert-attested typical progression, not identified causal effect. *"Isn't a hand-built graph just your panel's opinion?"* — Partly, which is why provenance, agreement, and versioning are published; that is a strength relative to unvalidated auto-extraction.

**On data.** *"Synthetic data is not real patients — is this valid?"* — It is a deliberate trade: reliable Bengali de-identification is not achievable for highly identifying stressors, and synthetic authoring buys coverage of rare nodes and compositional control. Validity is checked via the naturalistic subset and clinician realism ratings, and the limitation is stated prominently. *"Won't LLM-expanded data leak the generator's own style?"* — Expansion is clinician-filtered, the extractor is a separate encoder model, and no vignette author spans train and test.

**On method and metrics.** *"Why a separate classifier when an LLM can tag?"* — Determinism, auditability, cost, and stable closed-vocabulary output; A2 tests it and H3 pre-commits to reporting a null result. *"BERTScore does not measure cultural appropriateness."* — Agreed; it is secondary and caveated. CGR and CVR are the primary automated metrics and are validated against human judgment. *"Is 120 items enough?"* — Paired designs with per-item Wilcoxon tests, effect sizes, one pre-designated primary hypothesis, and Holm–Bonferroni correction; power limits are stated.

**On ethics.** *"Doesn't cultural grounding risk validating harmful beliefs?"* — This is anticipated and structurally prevented: `CulturalBelief` is typed separately from etiology, every such node carries a mandatory contraindication edge, gold drafts model acknowledge-without-endorsing, and A4 measures removal. *"Who is liable?"* — The practitioner and their supervisory structure; the model card states out-of-scope uses, and provenance cards make informed override practical.

---

## 18. References

> **Verification required.** The following require confirmation of exact citation details before submission. In particular, the sources cited in v1 as *"ContextMental"* and *"Hasan et al., 2026"* could not be independently verified during this revision and **must be located and checked**, since v1's positioning rested on them. If either cannot be verified, the corresponding claims must be removed or re-sourced. Any claim that a prior work "proves" a result should be softened to "provides evidence that."

- Antoun, W., Baly, F., & Hajj, H. (2020). *AraBERT: Transformer-based Model for Arabic Language Understanding.* LREC Workshop on Open-Source Arabic Corpora.
- Bender, E. M., & Friedman, B. (2018). *Data Statements for NLP.* TACL 6.
- Bhattacharjee, A., et al. (2022). *BanglaBERT: Language Model Pretraining and Benchmarks for Low-Resource Language Understanding Evaluation in Bangla.* NAACL Findings.
- Edge, D., et al. (2024). *From Local to Global: A GraphRAG Approach to Query-Focused Summarization.* arXiv.
- Es, S., et al. (2024). *RAGAS: Automated Evaluation of Retrieval Augmented Generation.* EACL Demo.
- Gebru, T., et al. (2021). *Datasheets for Datasets.* Communications of the ACM.
- Hu, E. J., et al. (2022). *LoRA: Low-Rank Adaptation of Large Language Models.* ICLR.
- Dettmers, T., et al. (2023). *QLoRA: Efficient Finetuning of Quantized LLMs.* NeurIPS.
- Krippendorff, K. (2018). *Content Analysis: An Introduction to Its Methodology.* 4th ed. SAGE.
- Lewis, P., et al. (2020). *Retrieval-Augmented Generation for Knowledge-Intensive NLP Tasks.* NeurIPS.
- Zhang, T., et al. (2024). *RAFT: Adapting Language Model to Domain Specific RAG.* arXiv. **← cite explicitly when positioning CC-SFT**
- Zhang, T., et al. (2020). *BERTScore: Evaluating Text Generation with BERT.* ICLR.
- American Psychiatric Association (2022). *DSM-5-TR — Cultural Formulation Interview.*
- World Health Organization. *mhGAP Intervention Guide* (for intervention-node grounding).
- Kaan Pete Roi — Bangladesh emotional support helpline (contextual/background reference for the practitioner landscape).

---

*Version 2.0 — revised to remove automated crisis/risk triage per supervisory direction; module numbering, knowledge-graph specification, dataset strategy, metrics, and positioning updated accordingly.*
