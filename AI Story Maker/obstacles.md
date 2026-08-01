# AI Book Writer — Obstacles & Issues Log

This file documents the major problems encountered while developing the AI Book Writer system, especially around context retention and output stability.

---

## 1. Poor Long-Term Context Retention
- The AI frequently lost track of previous plot points.
- Characters, settings, and motivations were often forgotten mid‑chapter.
- This caused inconsistencies and forced manual correction.

---

## 2. Infinite Output Generation
- The model sometimes generated **pages upon pages** without stopping.
- It continued expanding scenes far beyond the intended length.
- Required manual interruption to prevent runaway output.

---

## 3. Extreme Repetition
- The AI occasionally repeated the **exact same lines** multiple times.
- Some sections looped entire paragraphs with slight variations.
- **Fix implemented:** manually canceled out duplicate lines and pruned repetitive segments.

---

## Summary
The AI Book Writer currently struggles with context retention, output boundaries, and repetition. These issues slow down development but provide clear direction for future improvements.
