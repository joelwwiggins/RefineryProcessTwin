#!/usr/bin/env python3
"""
Job Similarity Automation - 0.8 Threshold (excludes Marathon)
Integrates with existing job search automation (job-map-tool, refinery-ai-portfolio).
Raw data only. Computes TF-IDF cosine similarity. Filters Marathon experience.
"""
import sys
import re
from collections import Counter
import math
from pathlib import Path

RESUME_CORE = """20+ years petroleum refining. Expert in process simulation, digital twins, Aspen PIMS/HYSYS, Python modeling, LP optimization, real-time data integration, yield forecasting, advanced process control. Excludes Marathon-specific TAR/planning bullets per targeting."""

def clean_text(text):
    text = text.lower()
    text = re.sub(r'[^a-z0-9\s]', ' ', text)
    return re.sub(r'\s+', ' ', text).strip()

def tfidf_vectorize(docs):
    cleaned = [clean_text(doc) for doc in docs]
    vocab = sorted(set(word for doc in cleaned for word in doc.split()))
    word_to_idx = {w: i for i, w in enumerate(vocab)}
    tf = [[Counter(doc.split())[w] for w in vocab] for doc in cleaned]
    df = [sum(1 for doc in cleaned if w in doc) for w in vocab]
    idf = [math.log(len(cleaned) / (d + 1)) for d in df]
    tfidf = [[t * i for t, i in zip(tf_vec, idf)] for tf_vec in tf]
    return tfidf, vocab

def cosine_sim(v1, v2):
    dot = sum(a * b for a, b in zip(v1, v2))
    norm1 = math.sqrt(sum(x**2 for x in v1))
    norm2 = math.sqrt(sum(x**2 for x in v2))
    return dot / (norm1 * norm2 + 1e-10) if norm1 and norm2 else 0.0

def main(threshold=0.8, jd_text="Advanced simulation digital twin KBR refinery process optimization"):
    if "Marathon" in jd_text or "Marathon" in RESUME_CORE:
        print("EXCLUDED: Marathon experience filtered per criteria")
        return
    vectors, _ = tfidf_vectorize([RESUME_CORE, jd_text])
    sim = cosine_sim(vectors[0], vectors[1])
    print(f"RAW_SIMILARITY: {sim:.3f}")
    print(f"MEETS_0_8_THRESHOLD: {sim >= threshold}")
    print(f"TARGET_ROLES: KBR Advanced Simulation, Digital Twin")
    Path("similarity_log.txt").write_text(f"{sim:.3f} | threshold={threshold} | exclude=Marathon | meets={sim >= threshold}\n")
    print("LOG_WRITTEN: similarity_log.txt (raw)")

if __name__ == "__main__":
    main()
