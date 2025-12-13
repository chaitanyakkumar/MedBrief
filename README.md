# MedBrief — Summarizing Radiology Findings into Impressions

MedBrief is an LLM-based radiology report summarization project that generates concise, clinically aligned **Impression** text from the **Findings** section of chest X-ray radiology reports. The goal is to reduce radiologist cognitive load and time spent drafting impressions, while maintaining clinical fidelity. :contentReference[oaicite:0]{index=0}

---

## Why this matters

Radiology reports often include dense, specialized terminology. In high-volume workflows, radiologists may review large numbers of reports daily; automating *parts* of impression drafting can improve efficiency and consistency. This project focuses on **text-only summarization** (Findings → Impression), aligned to how reports are written in practice. :contentReference[oaicite:1]{index=1}

---

## What we built

- **Fine-tuned BioMistral-7B** using **(Q)LoRA** adapters for parameter-efficient training.
- **Baseline comparison** against a smaller model (**Flan-T5**).
- Standard summarization evaluation via **ROUGE** and a custom clinical-fidelity metric, **UuMPS**, that penalizes:
  - missing key clinical entities present in ground-truth impressions
  - hallucinated entities not supported by findings :contentReference[oaicite:2]{index=2}

---

## Datasets

### IU Open-I Chest X-Ray (text-only use)

Public dataset with paired chest radiographs and free-text reports. We use:
- **Findings** as source text
- **Impression** as target summary :contentReference[oaicite:3]{index=3}

Reported processed stats (summarization setup):
- Total reports: ~3,955
- Train: ~3,150
- Test: ~350
- Avg Findings length: 60–90 words
- Avg Impression length: 8–15 words :contentReference[oaicite:4]{index=4}

After cleaning/parsing for training readiness:
- Final IU dataset used for training readiness: **3,386 findings–impression pairs** in JSONL format:
  ```json
  {"findings": "...", "impression": "..."}
  ``` :contentReference[oaicite:5]{index=5}

### CheXpert Plus (text-only use)

Stanford dataset with reports and images; this project uses reports (not images). It provides a larger distribution of real-world report text and pathology labels/metadata. :contentReference[oaicite:6]{index=6}

---

## Methodology

### Model: BioMistral-7B + LoRA/QLoRA

BioMistral-7B is a decoder-only transformer further pre-trained on biomedical corpora. Fine-tuning full 7B parameters is typically impractical, so we use **parameter-efficient fine-tuning**:
- Load base model in **4-bit** quantized mode
- Train **LoRA adapters** (QLoRA-style) on projection layers (Q/K/V/O and up/down projections)
- Train only ~0.5% of parameters (~41.9M) :contentReference[oaicite:7]{index=7}

### Training setup (as reported)

- Optimizer: AdamW
- Epochs: 3
- LR schedule: cosine, LR ≈ 2e-4
- Max sequence length: 320 tokens
- Hardware: NVIDIA A100 (single GPU)
- Precision: 4-bit quantized backbone + bf16 adapter training :contentReference[oaicite:8]{index=8}

### Prompting (structured clinical prompts)

We use a structured prompt to reduce drift and encourage clinically styled impressions.

Example template:
```text
You are a radiology assistant. Convert the following FINDINGS into a concise IMPRESSION.
- Be factual and do not add unsupported conditions.
- Prefer radiology-style phrasing.
FINDINGS: {findings_text}
IMPRESSION:
```

### Evaluation
ROUGE (automatic summarization overlap)

ROUGE-1: unigram overlap

ROUGE-2: bigram overlap

ROUGE-L: longest common subsequence (structure-sensitive) UuMPS (Unified Unmatched Medical Phrase Score)

Custom metric intended to measure clinical fidelity, explicitly penalizing:

missing key entities in the reference impression

hallucinated entities not supported by findings

### Results
Automatic evaluation on the test dataset:

ROUGE-1: 0.431

ROUGE-2: 0.282

ROUGE-L: 0.379

UuMPS: 0.173 


