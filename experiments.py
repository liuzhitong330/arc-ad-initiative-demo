"""
Two experiments demonstrating AI-assisted scientific reasoning applied to Arc Institute's
Alzheimer's Disease Initiative -- combinatorial organoid screening + causal inference for
complex-disease target nomination.
Results are captured as structured dicts and printed as JSON for embedding in the website.
"""

import anthropic
import json
import os
import time

API_KEY = os.environ["ANTHROPIC_API_KEY"]
client = anthropic.Anthropic(api_key=API_KEY)

INITIATIVE_CONTEXT = """
Arc Institute's Alzheimer's Disease Initiative attacks Alzheimer's as a complex disease --
caused by combinations of genetic and environmental risk factors across multiple interacting
brain cell types, rather than a single gene or pathogen.

Core platform (per Arc Institute's public description of the initiative):
1. Scalable human tissue models: 3D brain spheroids assembling neurons, microglia, and
   astrocytes that display mature network activity, plus immuno-organoids with microglia
   fully integrated into the tissue showing ramified, in vivo-like morphology.
2. Diverse perturbations at scale: systematic genetic, immune, and metabolic perturbations of
   these models, with inputs chosen from clues already present in patient data, reading out
   large volumes of molecular and functional data to find which risk-factor combinations
   produce convergent disease-relevant cell states.
3. Causal inference: building a map of how genetic and environmental factors reroute cellular
   signaling in early AD, using causal inference to find common nodes across risk factors as
   drug-target candidates, then testing nominated targets for their ability to reverse disease
   phenotypes in the same model systems -- with the explicit goal of advancing targets toward
   clinical trials.

Established AD biology relevant to this platform:
- GWAS-nominated AD risk genes are heavily enriched in microglia: APOE (especially the APOE4
  allele), TREM2 (including the rare R47H risk variant), BIN1, CD33, PICALM, ABCA7, SORL1.
- Keren-Shaul et al. 2017 defined a "disease-associated microglia" (DAM) transcriptional state
  (TREM2-dependent) marked by upregulation of TREM2, APOE, TYROBP, CST7, ITGAX, CLEC7A, SPP1 and
  downregulation of homeostatic markers (P2RY12, CX3CR1, TMEM119) in mouse AD models.
- TREM2 R47H and APOE4 are each independently associated with impaired microglial phagocytosis
  of amyloid and risk of late-onset AD, but whether they act through a shared downstream node or
  independent parallel pathways is unresolved -- exactly the kind of question a multi-cell-type
  organoid + causal inference platform is designed to answer.
"""


def run_experiment_1():
    """
    Experiment 1: AI-assisted research gap identification, applied to the
    AD Initiative's stated combinatorial-perturbation + causal-inference platform.
    """
    print("Running Experiment 1: Research Gap Identification...", flush=True)
    start = time.time()

    prompt = f"""You are a computational neuroscientist working on complex-disease genomics. Below is a summary of Arc Institute's Alzheimer's Disease Initiative platform and the relevant established AD biology.

{INITIATIVE_CONTEXT}

Task: Systematically identify the TOP 5 most tractable and highest-impact unexplored research gaps that follow directly from this platform description. For each gap:
1. State the gap precisely (one sentence)
2. Explain the biological/computational rationale (2-3 sentences)
3. Propose a specific, executable experiment to address it using the organoid + perturbation + causal-inference platform described
4. Rate confidence that this is genuinely unexplored (High/Medium/Low) and briefly justify

Think step-by-step. Be specific, not vague. Focus on gaps where the existing platform (spheroids/immuno-organoids with neurons+microglia+astrocytes, scaled genetic/immune/metabolic perturbations, causal inference for node identification) could be immediately leveraged."""

    response = client.messages.create(
        model="claude-opus-4-8",
        max_tokens=2000,
        messages=[{"role": "user", "content": prompt}],
    )
    elapsed = time.time() - start

    return {
        "name": "Experiment 1",
        "title": "AI-Assisted Research Gap Identification",
        "elapsed_seconds": round(elapsed, 1),
        "input_tokens": response.usage.input_tokens,
        "output_tokens": response.usage.output_tokens,
        "output": response.content[0].text,
    }


def run_experiment_2():
    """
    Experiment 2: Iterative hypothesis refinement (3-turn) on whether TREM2 R47H and
    APOE4 converge on a shared downstream node, vs. act through independent pathways.
    """
    print("Running Experiment 2: Iterative Hypothesis Refinement...", flush=True)
    start = time.time()

    messages = []
    turns = []

    turn1 = f"""{INITIATIVE_CONTEXT}

TREM2 R47H and APOE4 are each independently linked to impaired microglial amyloid phagocytosis and late-onset AD risk. Propose an initial hypothesis for whether these two risk variants converge on a shared downstream signaling node within the disease-associated microglia (DAM) program, or instead act through largely independent, parallel pathways that happen to produce a similar end phenotype."""
    messages.append({"role": "user", "content": turn1})
    r1 = client.messages.create(model="claude-opus-4-8", max_tokens=700, messages=messages)
    messages.append({"role": "assistant", "content": r1.content[0].text})
    turns.append({"role": "user", "content": turn1})
    turns.append({"role": "assistant", "content": r1.content[0].text})

    turn2 = """But what if the apparent convergence on a shared DAM signature is confounded by the fact that both variants are simply being measured in the same downstream assay (the DAM transcriptional program itself), rather than truly sharing an upstream mechanistic node -- i.e. DAM is just the generic "stressed/phagocytic microglia" readout that almost any perturbation would produce, making the convergence trivial rather than mechanistically informative? How would you design the organoid + perturbation experiment to distinguish genuine pathway convergence from this generic-readout confound?"""
    messages.append({"role": "user", "content": turn2})
    r2 = client.messages.create(model="claude-opus-4-8", max_tokens=700, messages=messages)
    messages.append({"role": "assistant", "content": r2.content[0].text})
    turns.append({"role": "user", "content": turn2})
    turns.append({"role": "assistant", "content": r2.content[0].text})

    turn3 = """Assume the convergence hypothesis survives that control. Give a specific, falsifiable mechanistic prediction about which single intermediate node (a gene, complex, or pathway) the causal-inference analysis should nominate as the shared point of convergence between TREM2 R47H and APOE4, and state what perturbation experiment in the immuno-organoid system would test it."""
    messages.append({"role": "user", "content": turn3})
    r3 = client.messages.create(model="claude-opus-4-8", max_tokens=700, messages=messages)
    turns.append({"role": "user", "content": turn3})
    turns.append({"role": "assistant", "content": r3.content[0].text})

    elapsed = time.time() - start

    return {
        "name": "Experiment 2",
        "title": "Iterative Hypothesis Refinement: TREM2 R47H / APOE4 Pathway Convergence",
        "elapsed_seconds": round(elapsed, 1),
        "turns": turns,
    }


if __name__ == "__main__":
    results = {
        "experiment_1": run_experiment_1(),
        "experiment_2": run_experiment_2(),
    }
    out_path = os.path.join(os.path.dirname(__file__), "experiment_results.json")
    with open(out_path, "w") as f:
        json.dump(results, f, indent=2)
    print(f"\nSaved results to {out_path}")
    print(f"Experiment 1: {results['experiment_1']['elapsed_seconds']}s")
    print(f"Experiment 2: {results['experiment_2']['elapsed_seconds']}s")
