# BondhuAI-BN: A Neuro-Symbolic Architecture for Culturally-Grounded Mental Health Support

## 1. Abstract
Large Language Models (LLMs) have demonstrated significant potential in automating mental health support. However, generic LLMs often suffer from cultural hallucination, imposing Western psychotherapeutic norms (e.g., rigid boundary setting) on non-Western users while failing to recognize localized idioms of distress (e.g., *Lok-lojja*, *Jinn* attribution). 
This thesis introduces **BondhuAI-BN**, a Neuro-Symbolic architecture designed as a knowledge-support system for **Para-Counselors** in Bangladesh. By moving away from direct-to-patient deployment, we mitigate critical ethical risks. Technically, we replace standard semantic Retrieval-Augmented Generation (RAG) with a Dual-Stream Context Reasoner and a Sociocultural Knowledge Graph (KG). The system deterministically maps user distress to culturally validated interventions, conditioning a fine-tuned LLM to generate safe, empathetic, and sociologically grounded responses.

---

## 2. Problem Statement & Motivation
Mental health systems in developing countries like Bangladesh face severe resource constraints, leading to the adoption of task-shifting models where non-specialist para-counselors deliver frontline support. While LLMs could assist these workers, standard models lack explicit cultural reasoning. Standard RAG systems retrieve documents based on semantic overlap (e.g., retrieving generic "exam anxiety" guidelines for a query about "BCS failure and community shame"), completely missing the underlying sociocultural causal chains.

Recent literature (Hasan et al., 2026) confirms that integrating structured Knowledge Graphs (KG) significantly outperforms standard RAG in clinical appropriateness. BondhuAI-BN advances this by introducing a Neuro-Symbolic pipeline that extracts cultural tags deterministically and traverses a KG for logical intervention mapping.

---

## 3. The Neuro-Symbolic Architecture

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
        KG[("Sociocultural Knowledge Graph<br/>(308+ Nodes, Causal Edges)")]:::symbolic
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


The core innovation of BondhuAI-BN is the integration of Neural extraction (BanglaBERT) with Symbolic logic (Knowledge Graph). The architecture consists of five distinct modules:

### 3.1 Module 1: Hybrid Safety Triage (The Guardrail)
Before any generative processing occurs, incoming queries are screened for acute crisis signals (e.g., active suicidal ideation).
*   **Mechanism**: A hybrid classifier utilizing deterministic keyword matching (Regex) and dense embedding cosine similarity against a database of extreme crisis exemplars.
*   **Action**: If triggered, the system halts LLM generation, issues a localized Crisis Response Template (e.g., Kaan Pete Roi hotline), and fires an Escalation Webhook to human supervisors.

### 3.2 Module 2: Dual-Stream Context Reasoner (Neural Extraction)
To prevent the LLM from hallucinating cultural context, we utilize a Dual-Stream approach to explicitly extract the "What" and the "Why".
*   **Stream A (Discriminative)**: A fine-tuned BanglaBERT multi-label classifier. It predicts the presence of specific nodes from our 25-factor Bengali Mental Health Sociocultural Benchmark (BMHSB). Example output: [Govt_Job_Stress, Lok_Lojja].
*   **Stream B (Generative)**: A lightweight LLM explicitly prompted to summarize the contextual background (e.g., "The user is being mocked by villagers for failing the BCS exam").

### 3.3 Module 3: Sociocultural Knowledge Graph (KG) & Retrieval (Symbolic Logic)
This module replaces standard semantic RAG. It operates on a curated graph database mapping sociocultural causes to clinical interventions.
*   **Graph Structure**: Nodes represent Stressors, Psychological States, and Interventions. Edges represent relationships like CAUSES, LEADS_TO, and MITIGATES.
*   **Traversal**: The nodes extracted by Stream A (e.g., Lok_Lojja) are used to query the KG. 
*   **Output**: The KG returns a causal chain. Example: [Govt_Job_Stress] → LEADS_TO → [Social Isolation] → MITIGATES → [Normalize failure, Separate self-worth from career].
*   **Retrieval**: A Cross-Encoder retrieves specific clinical texts (e.g., WHO mhGAP guidelines) matching this exact causal chain.

### 3.4 Module 4: Context-Conditioned Generation (CC-SFT)
*   **Evidence Assembly**: A deterministic script aggregates the Safety Constraints, KG Causal Chains, and Retrieved Evidence into a single JSON-structured mega-prompt.
*   **Phase 2 CC-SFT LLM**: The core LLM (e.g., Llama-3 8B or Gemini) is fine-tuned using LoRA/QLoRA. Crucially, it is trained to *attend* to the assembled constraints rather than just answering the prompt natively. This forces the model to generate responses strictly within the boundaries of the Knowledge Graph logic.

### 3.5 Module 5: Multi-Agent Response Verifier
The final safety net before the response is shown to the Para-Counselor.
*   **Mechanism**: Uses Natural Language Inference (NLI) to check for contradiction against the retrieved clinical guidelines (Grounding Check) and runs a Safety Classifier to detect forbidden medical advice (e.g., prescribing medication).
*   **Action**: If the check fails, a "Debate" protocol triggers a forced regeneration with a penalty prompt.

---

## 4. Data Strategy & Ethical Framework

### 4.1 The "Para-Counselor" Ethical Pivot
To navigate strict Institutional Review Board (IRB) constraints, BondhuAI-BN is not a direct-to-patient chatbot. It is a decision-support system for para-counselors. The AI drafts the culturally grounded response, but a human health worker reviews, edits, and delivers it to the patient.

### 4.2 Dataset Curation (BMHSB & Clinical Vignettes)
The dataset comprises general empathetic conversations (BECC) and specialized Clinical Vignettes covering the 25-factor taxonomy (e.g., Dowry, Jinn attribution, Divorce Stigma).

### 4.3 Two-Step Clinical Annotation Protocol
Adopting the rigorous methodology from Hasan et al. (2026), our data collected from Psychology Departments will undergo:
1.  **Appropriateness & De-identification**: Persons with Lived Experience (PWLE) and annotators remove all Personally Identifiable Information (PII).
2.  **Expert Clinical Review**: Licensed psychologists evaluate the vignettes to ensure the mapped Causal Chains (Stressor → Effect → Intervention) are clinically sound and safe for Bangladesh.

---

## 5. Evaluation Methodology

To validate the Neuro-Symbolic architecture for top-tier venues (ACL, Elsevier), we employ both automated and human evaluation.

### 5.1 Automated Metrics
*   **BERTScore F1**: Evaluates the semantic contextual similarity of the generated response against psychologist-written gold standards.
*   **SBERT Cosine Similarity**: Measures overall sentence-level structural alignment.

### 5.2 Human Evaluation Protocol
Three independent psychologists will blindly evaluate model responses on a 5-point Likert scale across five dimensions:
1.  **Wording**: Clarity, tone, and cultural appropriateness.
2.  **Problem Analysis Accuracy**: Did the Dual-Stream accurately detect the cultural nodes?
3.  **Problem-Solving Guidance**: Is the advice practical for the user's socioeconomic status?
4.  **Treatment/Intervention**: Clinical safety of the suggestions.
5.  **Environmental Analysis**: Did the model account for external systemic factors (e.g., poverty, joint-family dynamics)?

*Statistical Reliability*: Inter-Annotator Agreement (IAA) will be reported using Fleiss' Kappa.

---

## 6. Ablation Studies Matrix
We will evaluate the system across four configurations to isolate the contribution of the Knowledge Graph:
*   **B1**: Base LLM (Zero-shot)
*   **B2**: Base LLM + Standard RAG
*   **A1**: Dual-Stream Reasoner + Standard RAG (No KG)
*   **P1**: Full Neuro-Symbolic Pipeline (Dual-Stream + KG + CC-SFT)

---

## 7. Expected Contributions
1. **Neuro-Symbolic Integration**: A novel architecture for low-resource clinical NLP combining BanglaBERT tagging with Knowledge Graph traversal.
2. **Context-Conditioned SFT (CC-SFT)**: Proving that symbolic constraint injection during fine-tuning reduces cultural hallucination.
3. **Bengali Mental Health Sociocultural Benchmark (BMHSB)**: Open-sourcing the 25-factor taxonomy and associated annotated dataset.
