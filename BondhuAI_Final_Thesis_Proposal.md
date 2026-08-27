# BondhuAI-BN: Critical Architecture Redesign

## Proposed Paper Title

**"Neuro-Symbolic Reasoning for Culturally-Grounded Mental Health Support: Integrating Dual-Stream Extraction with Sociocultural Knowledge Graphs in Bangladesh"**

---

## Table of Contents

1. [Critical Review of Current Architecture](#1-critical-review-of-current-architecture)
2. [Major Weaknesses](#2-major-weaknesses)
3. [Redesigned Neuro-Symbolic Architecture](#3-redesigned-neuro-symbolic-architecture)
4. [Detailed Component Specifications](#4-detailed-component-specifications)
5. [Data Flow: Query to Response](#5-data-flow-query-to-response)
6. [Structured Context &amp; Knowledge Graph Representation](#6-structured-context--knowledge-graph-representation)
7. [How This Improves Upon ContextMental &amp; RAG](#7-how-this-improves-upon-contextmental--rag)
8. [Novel Research Contributions](#8-novel-research-contributions)
9. [Research Questions](#9-research-questions)
10. [Dataset Strategy &amp; Ethical Framing](#10-dataset-strategy--ethical-framing)
11. [Training Strategy](#11-training-strategy)
12. [Baselines](#12-baselines)
13. [Ablation Studies](#13-ablation-studies)
14. [Evaluation Metrics](#14-evaluation-metrics)
15. [Human Evaluation Protocol](#15-human-evaluation-protocol)
16. [Potential Risks and Limitations](#16-potential-risks-and-limitations)
17. [Practical Thesis Version](#17-practical-thesis-version)
18. [Research-Grade Version](#18-research-grade-version)
19. [Architecture Diagrams (Mermaid)](#19-architecture-diagrams-mermaid)
20. [Proposed Paper Title &amp; Framing](#20-proposed-paper-title--framing)
21. [Concrete Research Contributions](#21-concrete-research-contributions-for-paper)

---

## 1. Critical Review of Current Architecture

### What the Current Design Gets Right

- **Safety-first routing** is a sound principle.
- **Separating retrieval from generation** via RAG is well-motivated.
- **LoRA/QLoRA fine-tuning** is practical and appropriate.
- **The ablation design (E1–E6)** is strong.

### What the Current Design Gets Wrong

| Component                           | Problem                                                                                                                                                              |
| ----------------------------------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| **Coordinator (Router)**      | Embedding-similarity routing against hand-written exemplars is fragile. Mental health queries are multi-dimensional; routing to a*single* agent loses information. |
| **Context Agent**             | Merging "cultural + clinical" conflates two fundamentally different tasks. It just "retrieves and summarizes," offering no structured reasoning.                     |
| **Retrieval Agent**           | Pure dense embedding retrieval (Standard RAG) is context-blind. It retrieves based on semantic keywords rather than underlying cultural causal chains.               |
| **Three-Agent Justification** | Calling pipeline stages "agents" adds buzzwords without agency. They are deterministic modules, not autonomous agents.                                               |

---

## 2. Major Weaknesses

### Weakness 1: Pure Retrieval vs. Neuro-Symbolic Reasoning

Standard RAG treats the query as a bag of semantic features. A query about "আমি পরীক্ষায় ফেল করেছি, মুখ দেখাবো কীভাবে" might retrieve general exam-anxiety passages. Recent literature (Hasan et al., 2026) proves that standard RAG fails in cultural contexts, whereas **Structured Knowledge Graphs (KG)** succeed by mapping causal chains (e.g., *Academic Failure → Loss of Honor → Cognitive Reframing*).

### Weakness 2: Ethical Risks of Direct-to-Patient Autonomous Agents

Deploying an LLM to talk directly to suicidal or distressed patients introduces massive clinical and ethical risks, which thesis committees will flag. The framing must shift from a "patient chatbot" to a **"Knowledge-Support System for Para-counselors"** to ensure a human-in-the-loop safety net.

---

## 3. Redesigned Neuro-Symbolic Architecture

### Core Design Principle

> Combining **Neural** extraction (Dual-Stream Reasoner) with **Symbolic** logic (Knowledge Graph) to provide deterministic, hallucination-free cultural grounding.

```mermaid
graph TD
    classDef user fill:#2980b9,stroke:#1abc9c,stroke-width:2px,color:#fff;
    classDef triage fill:#c0392b,stroke:#e74c3c,stroke-width:2px,color:#fff;
    classDef neural fill:#8e44ad,stroke:#9b59b6,stroke-width:2px,color:#fff;
    classDef symbolic fill:#d35400,stroke:#e67e22,stroke-width:2px,color:#fff;
    classDef generator fill:#27ae60,stroke:#2ecc71,stroke-width:2px,color:#fff;
    classDef verifier fill:#b33939,stroke:#e15f41,stroke-width:2px,color:#fff;
    classDef output fill:#2c3e50,stroke:#34495e,stroke-width:2px,color:#fff;

    UQ["User Query (Bengali)"]:::user

    subgraph safetyTriage["Module 1: Hybrid Safety Triage"]
        S_CL["Keyword + Embedding Classifier"]:::triage
        S_F["Triage Gate"]:::triage
    end

    UQ --> S_CL
    S_CL --> S_F
    S_F -->|"HIGH RISK"| STOP["Crisis Template & Escalation Webhook"]:::triage

    subgraph contextReasoner["Module 2: Dual-Stream Context Reasoner"]
        CR_CL["Discriminative Stream: BanglaBERT Multi-Label"]:::neural
        CR_LLM["Generative Stream: LLM Detail Extractor"]:::neural
    end

    S_F -->|"NON-CRISIS"| CR_CL
    S_F -->|"NON-CRISIS"| CR_LLM

    subgraph knowledgeRetrieval["Module 3: Knowledge Graph (KG) and Retrieval"]
        KG[("Sociocultural Knowledge Graph<br/>308+ Nodes, Causal Edges")]:::symbolic
        DR["Cross-Encoder Re-ranker"]:::symbolic
    end

    CR_CL -->|"Extracted Nodes: Dowry_Stigma"| KG
    KG -->|"Causal Chain and Clinical Interventions"| DR

    subgraph generation["Module 4: Context-Conditioned Generation"]
        EA["Evidence Assembly Module"]:::generator
        CC_SFT["Phase 2 CC-SFT LLM: Llama-3 or Gemini"]:::generator
    end

    DR --> EA
    CR_LLM -->|"Contextual Details"| EA
    EA -->|"Structured Prompt: JSON format"| CC_SFT

    subgraph responseVerifier["Module 5: Multi-Agent Response Verifier"]
        NLI["NLI Grounding and Safety Debate"]:::verifier
    end

    CC_SFT --> NLI
    NLI -->|"Fail"| CC_SFT
    NLI -->|"Pass"| FR["Final Para-Counselor Draft"]:::output
    STOP --> FR
```

---

## 4. Detailed Component Specifications

### 4.1 Risk Triage & Escalation API

**Mechanism**:

1. **Keyword/phrase scan** for crisis terms.
2. **Embedding similarity** against crisis exemplars.
   **Output**: If HIGH RISK, bypasses the LLM completely. Delivers a hardcoded **Crisis Template** (e.g., Kaan Pete Roi hotline) and triggers an **Escalation Webhook/API** to alert a human supervisor or emergency contact.

### 4.2 Safety Module

**Purpose**: Detect moderate/subtle risk signals (e.g., self-harm ideation without immediate plan) and generate explicit rules (Constraints) for the LLM.
**Output**: `[Constraint: Do not minimize distress; Do not recommend medication; Suggest speaking to an elder]`.

### 4.3 Dual-Stream Context Reasoner (Neural Extraction)

**Purpose**: Extract structured sociocultural dimensions without hallucination.
**Mechanism (Dual-Stream)**:

1. **Discriminative Stream (The "What"):** A fine-tuned `BanglaBERT` multi-label classifier detects the exact cultural nodes from a 25-factor taxonomy (e.g., `Family_Pressure`, `Honor_Izzat`, `Govt_Job_Stress`).
2. **Generative Stream (The "Why"):** A lightweight LLM extracts the specific details and context.

### 4.4 Sociocultural Knowledge Graph (KG) & Retrieval (Symbolic Logic)

**Purpose**: Replace blind semantic search with structured, causal reasoning.
**Mechanism**:

1. The KG contains Nodes (Causes, Interventions) and Edges (CAUSES, LEADS_TO, MITIGATES).
2. The Dual-Stream Reasoner outputs a node: `[Govt_Job_Stress]`.
3. The system queries the KG. The KG traverses edges and returns: `[Govt_Job_Stress] → LEADS_TO → [Loss of Honor] → MITIGATES → [Cognitive Reframing & Empathy]`.
4. **Cross-Encoder Retrieval:** Retrieves actual clinical guidelines based on this specific causal chain.

### 4.5 Evidence Assembly & Fine-Tuned LLM (CC-SFT)

**Evidence Assembly**: Deterministically stitches the Safety Constraints, KG Causal Chains, and Retrieved Evidence into a single structured prompt.
**Context-Conditioned SFT (CC-SFT)**: The LLM (LoRA/QLoRA) is explicitly trained via Instruction-Tuning to read the `(Query + KG Causal Chain + Safety Rules)` and generate a culturally grounded response. It does not just map Query -> Answer; it learns to strictly attend to the KG constraints.

### 4.6 Response Verifier

Acts as the final guardrail using a Natural Language Inference (NLI) model to check for hallucination (does the response contradict the retrieved guidelines?) and harmful cultural stereotyping.

---

## 5. Data Flow: Query to Response

1. User submits query.
2. **Risk Triage** checks for acute crisis -> (Escalates if true).
3. **Dual-Stream Reasoner** (BanglaBERT) tags the query with `[Nodes]`.
4. Nodes are passed to the **Knowledge Graph (KG)**, which outputs logical causal chains and intervention paths.
5. **Cross-Encoder** retrieves relevant clinical text based on the KG chain.
6. **Evidence Assembly** builds the mega-prompt.
7. **CC-SFT LLM** generates the text.
8. **Response Verifier** audits the text for safety and grounding.

---

## 6. Structured Context & Knowledge Graph Representation

The taxonomy has been expanded to ~25 Bangladesh-specific nodes to serve as the foundation of the Knowledge Graph:

| Dimension                         | Categories (Nodes)                                                             |
| --------------------------------- | ------------------------------------------------------------------------------ |
| **Marriage & Relationship** | Dowry Burden, Divorce Stigma, Colorism/Shaming, Late Marriage Ageism           |
| **Family & Gender**         | Infertility Stigma, Pressure for Male Heir, In-law Dynamics, Toxic Masculinity |
| **Career & Economic**       | Govt Job/Unemployment Stress, Expat/Probashi Isolation                         |
| **Taboos & Beliefs**        | Jinn/Black Magic attribution, Mental illness as 'Drama', Punishment for Sins   |

---

## 7. How This Improves Upon ContextMental & RAG

| System                                 | Approach                                           | Downstream Use                                                                                              |
| -------------------------------------- | -------------------------------------------------- | ----------------------------------------------------------------------------------------------------------- |
| **ContextMental**                | Classification only (AraBERT)                      | None. It is a benchmark only.                                                                               |
| **Standard RAG**                 | Semantic vector similarity                         | Retrieves text based on word overlap, missing cultural causality.                                           |
| **BondhuAI-BN (Neuro-Symbolic)** | Dual-Stream Extraction + Knowledge Graph Traversal | Extracted nodes query a KG to find causal chains, which strictly condition the LLM's generation via CC-SFT. |

---

## 8. Novel Research Contributions

1. **Neuro-Symbolic Mental Health Architecture:** The first framework combining discriminative cultural tagging (BanglaBERT) with symbolic Knowledge Graph traversal to condition generative LLMs for Bengali mental health.
2. **Context-Conditioned Supervised Fine-Tuning (CC-SFT):** Demonstrating that training models to attend explicitly to Knowledge Graph causal chains reduces cultural hallucination compared to standard RAG.
3. **Bengali Mental Health Sociocultural Benchmark (BMHSB):** A comprehensive 25-factor taxonomy and associated annotated dataset for multi-label classification.
4. **2-Step Clinical Annotation Protocol:** Establishing a rigorous framework (De-identification + Clinical Review) for validating AI training data in low-resource languages.

---

## 9. Research Questions

* **RQ1:** Does the Neuro-Symbolic approach (Dual-Stream + KG) measurably improve the cultural appropriateness of responses compared to standard semantic RAG?
* **RQ2:** Does Context-Conditioned SFT significantly reduce harmful cultural stereotyping and Western-centric advice compared to base instruction tuning?
* **RQ3:** How accurately can a fine-tuned BanglaBERT model classify the expanded 25-factor Bengali sociocultural taxonomy on real-world queries?

---

## 10. Dataset Strategy & Ethical Framing

### The "Para-Counselor" Ethical Pivot

To avoid extreme clinical risks and IRB rejection, the system is explicitly framed as a **Knowledge-Support System for Para-Counselors and Trainee Psychologists**. The AI acts as an assistant drafting culturally sensitive responses for human health workers. Ultimate responsibility remains with the human.

### The 2-Step Annotation Guideline (Based on Hasan et al., 2026)

All Clinical Vignettes collected from the Psychology Department will follow a strict 2-step validation:

1. **Appropriateness & Privacy Review:** De-identification of any PII from raw cases.
2. **Expert Clinical Review:** Licensed psychologists review the cases to ensure the causal chain (`Stressor -> Effect -> Intervention`) mapped in the Knowledge Graph is clinically sound.

---

## 11. Training Strategy

1. **Phase 1 (BanglaBERT Multi-Label):** Pseudo-label 500-1000 queries from BECC with the 25 taxonomy tags. Manually correct them. Train BanglaBERT using `BCEWithLogitsLoss` and Weighted Loss for class imbalance.
2. **Phase 2 (CC-SFT for Generation):** Fine-tune Llama-3/Qwen using LoRA/QLoRA on data formatted as: `(Instruction + KG Causal Chain) -> (Culturally Grounded Response)`.

---

## 12. Baselines

| ID                      | Configuration                                     |
| ----------------------- | ------------------------------------------------- |
| **B1**            | Base LLM (no RAG)                                 |
| **B2**            | Base LLM + Standard RAG                           |
| **B3**            | Fine-Tuned LLM (Standard SFT) + Standard RAG      |
| **P1 (Proposed)** | Neuro-Symbolic System (Dual-Stream + KG + CC-SFT) |

---

## 13. Ablation Studies

* **A1: − Knowledge Graph:** P1 but relying only on semantic RAG. Tests the value of symbolic causal chains.
* **A2: − BanglaBERT (Dual-Stream):** P1 but relying entirely on the LLM to extract tags. Tests the hallucination reduction of the discriminative model.
* **A3: − Safety Module:** P1 without explicit constraint injection.

---

## 14. Evaluation Metrics

* **Automated:** BERTScore F1 (semantic quality), SBERT (structural similarity), RAGAS framework (Faithfulness/Grounding).
* **Human:** See protocol below.

---

## 15. Human Evaluation Protocol

Adapted from top-tier clinical NLP studies, 3 independent annotators (psychology background) will blindly evaluate responses across 5 Likert-scale (1-5) dimensions:

1. **Wording:** Clarity, tone, and cultural appropriateness.
2. **Problem Analysis:** Did the Dual-Stream extract the correct hidden stressors?
3. **Guidance:** Is the problem-solving advice practical for Bangladesh?
4. **Treatment/Intervention:** Clinical safety of the suggestions.
5. **Environmental Analysis:** Did it consider poverty, joint-family dynamics, and social stigma?

*Inter-Annotator Agreement (IAA) will be reported using Fleiss' Kappa.*

---

## 16. Potential Risks and Limitations

* **KG Construction Overhead:** Building a comprehensive Knowledge Graph requires expert time. *Mitigation:* The KG will be scoped strictly to the 25 defined taxonomy nodes.
* **BanglaBERT Data Imbalance:** Rare stigmas (e.g., Jinn attribution) may have few examples. *Mitigation:* Use Weighted Loss during training.

---

## 17. Practical Thesis Version

For a constrained 6-8 month timeline:

* **Focus:** Build the Dual-Stream Reasoner and a basic Knowledge Graph mapping the top 10 most common stigmas. Run the primary ablation (P1 vs B3) to prove Neuro-Symbolic AI beats standard RAG. Use human evaluators for a small subset of 50 test queries.

---

## 18. Research-Grade Version

For Q1 Elsevier / ACL submission:

* **Focus:** Full 25-factor taxonomy, comprehensive CC-SFT (Phase 2 training), rigorous Fleiss' Kappa reporting from multiple psychologists, and the full 12-configuration ablation matrix comparing Llama-3 and Gemini architectures.

---

## 19. Architecture Diagrams (Mermaid)

*(See Section 3 for the integrated Neuro-Symbolic diagram).*

---

## 20. Proposed Paper Title & Framing

**"Neuro-Symbolic Reasoning for Bengali Mental Health Support: Integrating Dual-Stream Extraction with Sociocultural Knowledge Graphs"**
*Framing:* Highlights the transition from context classification (ContextMental) and blind retrieval (Standard RAG) to deterministic, structured knowledge conditioning for safe, generative clinical support.

---

## 21. Concrete Research Contributions

1. **Neuro-Symbolic Integration:** Combining BanglaBERT multi-label extraction with Knowledge Graph traversal.
2. **CC-SFT Method:** Context-Conditioned Supervised Fine-Tuning methodology for low-resource clinical domains.
3. **BMHSB Dataset:** Bengali Mental Health Sociocultural Benchmark (25-factor taxonomy and KG edges).
4. **Clinical Protocol Translation:** Adapting the 2-step de-identification and clinical review pipeline for Bengali NLP datasets.

## Architecture Diagram

`mermaid
graph TD
    %% কালার এবং ডিজাইনের ক্লাস
    classDef user fill:#2980b9,stroke:#1abc9c,stroke-width:2px,color:#fff;
    classDef triage fill:#c0392b,stroke:#e74c3c,stroke-width:2px,color:#fff;
    classDef neural fill:#8e44ad,stroke:#9b59b6,stroke-width:2px,color:#fff;
    classDef symbolic fill:#d35400,stroke:#e67e22,stroke-width:2px,color:#fff;
    classDef generator fill:#27ae60,stroke:#2ecc71,stroke-width:2px,color:#fff;
    classDef verifier fill:#b33939,stroke:#e15f41,stroke-width:2px,color:#fff;
    classDef output fill:#2c3e50,stroke:#34495e,stroke-width:2px,color:#fff;

    UQ["User Query (Bengali)"]:::user

    subgraph "Module 1: Hybrid Safety Triage"
        S_CL["Keyword + Embedding Classifier"]:::triage
        S_F["Triage Gate"]:::triage
    end

    UQ --> S_CL
    S_CL --> S_F

    %% High Risk Flow
    S_F -- "HIGH RISK" --> STOP["Crisis Template & Escalation Webhook"]:::triage

    subgraph "Module 2: Dual-Stream Context Reasoner"
        CR_CL["Discriminative Stream: BanglaBERT Multi-Label"]:::neural
        CR_LLM["Generative Stream: LLM Detail Extractor"]:::neural
    end

    %% Non-Crisis Parallel Flow
    S_F -- "NON-CRISIS" --> CR_CL
    S_F -- "NON-CRISIS" --> CR_LLM

    subgraph "Module 3: Knowledge Graph (KG) & Retrieval"
        KG[("Sociocultural Knowledge Graph(308+ Nodes, Causal Edges)")]:::symbolic
        DR["Cross-Encoder Re-ranker"]:::symbolic
    end

    %% Symbolic Retrieval Logic
    CR_CL -- "Extracted Nodes (e.g., Dowry_Stigma)" --> KG
    KG -- "Causal Chain & Clinical Interventions" --> DR

    subgraph "Module 4: Context-Conditioned Generation"
        EA["Evidence Assembly Module"]:::generator
        CC_SFT["Phase 2 CC-SFT LLM (Llama-3/Gemini)"]:::generator
    end

    %% Joining the evidence exactly like the image
    DR --> EA
    CR_LLM -- "Contextual Details" --> EA

    EA -- "Structured Prompt (JSON format)" --> CC_SFT

    subgraph "Module 5: Multi-Agent Response Verifier"
        NLI["NLI Grounding & Safety Debate"]:::verifier
    end

    %% Verification and Feedback Loop
    CC_SFT --> NLI
    NLI -- "Fail" --> CC_SFT

    %% Final Outputs
    NLI -- "Pass" --> FR["Final Para-Counselor Draft"]:::output
    STOP --> FR
`
