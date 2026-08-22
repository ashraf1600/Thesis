import re
import glob
import os

mermaid_code = '''`mermaid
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
`'''

md_files = [
    r'd:\Semester_4_1\Thesis\Thesis_resources\BondhuAI_Final_Thesis_Proposal.md',
    r'd:\Semester_4_1\Thesis\Thesis_resources\BondhuAI_Ultimate_Proposal.md'
]

for file_path in md_files:
    if os.path.exists(file_path):
        with open(file_path, 'r', encoding='utf-8') as f:
            content = f.read()
        
        # Check if mermaid exists to replace, otherwise append
        if '`mermaid' in content:
            new_content = re.sub(r'`mermaid.*?`', mermaid_code, content, flags=re.DOTALL)
        else:
            # If no mermaid, insert it after '## 3. The Neuro-Symbolic Architecture' or at the end
            if '## 3. The Neuro-Symbolic Architecture' in content:
                new_content = content.replace('## 3. The Neuro-Symbolic Architecture', '## 3. The Neuro-Symbolic Architecture\n\n' + mermaid_code + '\n')
            else:
                new_content = content + '\n\n## Architecture Diagram\n' + mermaid_code
                
        with open(file_path, 'w', encoding='utf-8') as f:
            f.write(new_content)
        print(f"Updated: {os.path.basename(file_path)}")

