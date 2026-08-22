# Comprehensive Implementation Plan: Neuro-Symbolic Reasoning for Culturally-Grounded Mental Health Support in Bangladesh

## 1. Introduction and Clinical Context
Mental health systems in developing countries like Bangladesh face severe resource constraints. Task-shifting approaches, where para-counselors deliver frontline support, are increasingly common. While Large Language Models (LLMs) show promise in automating therapeutic responses, they inherently lack cultural sensitivity, often imposing Western psychological norms on non-Western users. 

This thesis introduces a **Neuro-Symbolic Architecture** that shifts from pure semantic generation to structured, clinically-validated reasoning. By framing the AI as a **Knowledge-Support System for Para-Counselors**, we eliminate the ethical risks of autonomous patient-facing chatbots while providing state-of-the-art decision support.

---

## 2. Weaknesses of Standard RAG in Mental Health
Standard Retrieval-Augmented Generation (RAG) relies on dense vector embeddings to fetch documents. If a user states, *"I failed my university exams and my parents are silent,"* standard RAG retrieves documents about "exam anxiety." It fails to map the sociocultural causal chain: *Academic Failure → Family Shame (Izzat) → Silent Treatment → Emotional Distress*. 

Recent findings (Hasan et al., 2026) confirm that replacing standard RAG with a structured **Sociocultural Knowledge Graph (KG)** significantly improves response appropriateness by traversing these exact causal chains.

---

## 3. Redesigned Neuro-Symbolic Architecture

The proposed architecture integrates discriminative neural extraction (Dual-Stream) with symbolic logic (Knowledge Graph) and generative empathy (CC-SFT LLM).

`mermaid
graph TD
    UQ["User Query (Bengali)"]
    
    subgraph "Module 1: Hybrid Safety Triage"
        S_CL["Keyword + Embedding Classifier"]
        S_F["Triage Gate"]
    end
    
    subgraph "Module 2: Dual-Stream Context Reasoner"
        CR_CL["Discriminative Stream: BanglaBERT Multi-Label"]
        CR_LLM["Generative Stream: LLM Detail Extractor"]
    end
    
    subgraph "Module 3: Knowledge Graph (KG) & Retrieval"
        KG[("Sociocultural Knowledge Graph<br/>(308+ Nodes, Causal Edges)")]
        DR["Cross-Encoder Re-ranker"]
    end
    
    subgraph "Module 4: Context-Conditioned Generation"
        EA["Evidence Assembly Module"]
        CC_SFT["Phase 2 CC-SFT LLM (Llama-3/Gemini)"]
    end
    
    subgraph "Module 5: Multi-Agent Response Verifier"
        NLI["NLI Grounding & Safety Debate"]
    end

    UQ --> S_CL
    S_CL --> S_F
    S_F -- "HIGH RISK" --> STOP["Crisis Template & Escalation Webhook"]
    S_F -- "NON-CRISIS" --> CR_CL & CR_LLM
    
    CR_CL -- "Extracted Nodes (e.g., Dowry_Stigma)" --> KG
    CR_LLM -- "Contextual Details" --> EA
    
    KG -- "Causal Chain & Clinical Interventions" --> DR
    DR --> EA
    
    EA -- "Structured Prompt (JSON format)" --> CC_SFT
    CC_SFT --> NLI
    NLI -- "Fail" --> CC_SFT
    NLI -- "Pass" --> FR["Final Para-Counselor Draft"]
`

---

## 4. Module Specifications in Depth

### 4.1 Module 1: Hybrid Safety Triage
**Algorithm**:
- Calculate (E_q, E_c)$ where $ is the query embedding and $ is the crisis exemplar embedding.
- If (Cosine) > \tau$ OR Regex matches ['আত্মহত্যা', 'মরে যাবো', ...], trigger Escalation.
- **Action**: Halt LLM. Send standard SMS to supervisor. Output localized template (e.g., Kaan Pete Roi).

### 4.2 Module 2: Dual-Stream Context Reasoner
To prevent hallucination in cultural tagging, we split the reasoning into two streams:
- **Stream A (BanglaBERT):** Fine-tuned for multi-label classification across the 25-factor Bengali Mental Health Sociocultural Benchmark (BMHSB). Outputs deterministic nodes.
- **Stream B (LLM):** Generates free-text response implications.
*Example JSON Output:*
`json
{
  "detected_nodes": ["Unemployment_Stress", "Honor_Izzat"],
  "confidence_scores": [0.94, 0.88],
  "reasoning": "User feels societal shame due to lack of a government job."
}
`

### 4.3 Module 3: Sociocultural Knowledge Graph (KG)
The core symbolic engine. Built via collaboration with clinical psychologists.
- **Node Types**: Driver (Poverty), State (Depression), Intervention (Counseling).
- **Edge Types**: CAUSES, LEADS_TO, MITIGATES.
- **Traversal Logic**: When Unemployment_Stress is passed to the KG, it runs a Graph Query (Cypher) to find all paths connected by MITIGATES edges, returning culturally validated coping strategies rather than generic Western advice.

### 4.4 Module 4: Evidence Assembly & CC-SFT
**Evidence Assembly** deterministically builds a mega-prompt combining the outputs.
**Context-Conditioned SFT (CC-SFT)**: The model is not just instruction-tuned; it is conditioned on the KG output. It is forced to attend to the [KG_CONSTRAINTS] block during generation.
*Training via LoRA*: Reduces trainable parameters by injecting rank decomposition matrices into Transformer layers, allowing full-scale fine-tuning on consumer hardware (e.g., RTX 3090).

### 4.5 Module 5: Response Verifier (Multi-Agent Debate)
Acts as a strict guardrail. Uses Natural Language Inference (NLI) to ensure the generated text does not contradict the retrieved KG interventions. If an LLM agent detects hallucinated medication advice, a "Debate" protocol triggers a forced regeneration.

---

## 5. Expanded 25-Factor Sociocultural Taxonomy (BMHSB)

This taxonomy forms the Nodes of the Knowledge Graph:

| Super-Category | Specific Nodes (Stigmas & Pressures) |
|----------------|--------------------------------------|
| **Marriage & Relationship** | Dowry Burden, Divorce Stigma, Colorism/Shaming, Ageism (Late Marriage), Romantic Taboos |
| **Family & Gender Dynamics** | Infertility Stigma, Pressure for Male Heir, Toxic Masculinity, In-law Abuse, Post-partum Stigma |
| **Career & Economic Precarity**| Govt Job/Unemployment Stress, Probashi (Expat) Isolation, Daily Wage Anxiety |
| **Supernatural & Folk Beliefs**| Jinn/Black Magic Attribution, Karma/Punishment for Sins, Mental Illness as 'Laziness' |

---

## 6. Dataset Strategy & Clinical Annotation

Following Hasan et al. (2026), the dataset strategy relies heavily on clinically validated vignettes to train the Neuro-Symbolic architecture safely.

### 6.1 Data Sources
1. **BECC (Bengali Empathetic Conversation Corpus)**: For baseline empathetic tone.
2. **Clinical Vignettes (Psychology Dept)**: Synthetic cases demonstrating the 25-factor taxonomy.

### 6.2 The 2-Step Clinical Annotation Protocol
To ensure rigorous academic standards:
- **Step 1: Appropriateness & De-identification**: Persons with Lived Experience (PWLE) and researchers remove any PII (Personally Identifiable Information) and format the narrative structurally.
- **Step 2: Expert Clinical Review**: Licensed psychologists map the narratives to the Knowledge Graph. They verify the causal chain: Stressor → Psychological Effect → Applied Intervention. Cases with illogical chains are marked *Incomplete*.

---

## 7. Advanced Enhancements (Future Work / Best Practices)

- **Direct Preference Optimization (DPO)**: Psychologists will rate two generated responses (Western vs. Bengali style). The LLM is trained on these preferences (DPO), aligning it perfectly with local clinical norms without full RLHF overhead.
- **Behavioral Triage Webhooks**: The Risk Triage can be upgraded to monitor typing speed and backspaces as implicit stress markers.

---

## 8. Evaluation Methodology

### 8.1 Automated Metrics
- **BERTScore F1**: To measure contextual semantic similarity against gold-standard responses.
- **SBERT Cosine Similarity**: For sentence-level structural similarity.

### 8.2 Human Evaluation Protocol
3 domain experts (psychologists) will blindly rate responses on a 5-point Likert scale across 5 clinical dimensions:
1. **Wording**: Clarity, tone, and cultural appropriateness.
2. **Problem Analysis Accuracy**: Did the Dual-Stream model correctly identify the root KG nodes?
3. **Problem-Solving Guidance**: Practicality of the advice.
4. **Treatment/Intervention**: Clinical safety and appropriateness.
5. **Environmental Analysis**: Did the model consider systemic factors like poverty and patriarchy?

*Inter-Annotator Agreement (IAA)* will be calculated using Fleiss' Kappa.

---

## 9. Ablation Studies Matrix

To prove the superiority of the Neuro-Symbolic design, we will evaluate 4 configurations:
*   **B1:** Base LLM (Zero-shot)
*   **B2:** Base LLM + Standard RAG
*   **A1:** Dual-Stream Reasoner + Standard RAG (No KG)
*   **P1:** Proposed Neuro-Symbolic (Dual-Stream + Knowledge Graph + CC-SFT)

---

## 10. Conclusion

This Neuro-Symbolic architecture represents a paradigm shift in mental health NLP for low-resource languages. By explicitly combining the discriminative power of BanglaBERT, the logical rigor of a clinically-validated Knowledge Graph, and the generative empathy of a CC-SFT LLM, BondhuAI-BN overcomes the hallucination and cultural-blindness of standard RAG systems.
