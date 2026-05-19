# ULTRON — Domain Learning System

## How It Works

### The Smart Learning Behavior

When you tell Ultron to learn a domain, it:

1. **Learns ALL subfields** — not just the topic, but every branch of it
2. **Stores everything locally** in its SQLite + JSON knowledge base
3. **Answers from memory first** — fast, offline, no internet needed
4. **Only goes online to VERIFY** — if confidence is low or answer seems outdated
5. **Corrects itself** — if local answer is wrong, it updates from online and tells you

---

## Commands

### Learning a Full Domain
```
learn medicine
study medicine
master medicine
learn everything about medicine
deep study computer science
master physics
learn law
study psychology
```

### Checking What You Know
```
what domains do you know
what have you mastered
domain status
what fields do you know
how much do you know about medicine
your knowledge of physics
mastery level for law
```

### Asking Questions (After Learning)
```
what is diabetes
explain cardiology
what is the heart
tell me about antibiotics
what is hypertension
explain pharmacology
```

---

## Available Domains

| Domain | Subfields |
|--------|-----------|
| **medicine** | anatomy, physiology, pharmacology, cardiology, neurology, oncology, surgery, pediatrics, psychiatry, epidemiology, and 40+ more |
| **computer science** | algorithms, data structures, OS, networks, AI/ML, security, web dev, and 30+ more |
| **physics** | classical mechanics, quantum mechanics, relativity, astrophysics, and 20+ more |
| **law** | constitutional, criminal, civil, contract, corporate, IP, and 15+ more |
| **psychology** | cognitive, developmental, clinical, neuropsychology, and 12+ more |
| **biology** | cell biology, genetics, evolution, ecology, neuroscience, and 15+ more |
| **chemistry** | organic, inorganic, physical, analytical, biochemistry, and 12+ more |
| **mathematics** | algebra, calculus, statistics, topology, number theory, and 15+ more |
| **history** | ancient, medieval, modern, military, economic, cultural, and 10+ more |
| **engineering** | mechanical, electrical, civil, chemical, aerospace, biomedical, and 12+ more |

---

## Answer Priority System

```
User asks a question
        │
        ▼
1. Check local knowledge base (learned facts)
        │
        ├── Confidence ≥ 0.75 → Answer directly from memory ✓
        │
        ├── Confidence 0.5–0.75 → Answer + verify silently in background
        │
        └── Confidence < 0.5 → Verify online first, then answer
                │
                ├── Online confirms → Answer with updated confidence
                └── Online contradicts → "My info may be outdated, online says: ..."
        │
        ▼
2. Check built-in seed data (if not in learned KB)
        │
        └── Found → Answer + store to KB for next time
        │
        ▼
3. Nothing local → Fetch online, store, answer
        └── "I don't have that yet sir, let me look it up and learn it"
```

---

## Notes

- Domain learning runs in a **background thread** — Ultron stays responsive
- All learned facts are **persistent** — survive restarts
- The more you use Ultron, the more confident its answers become
- Ultron **never goes online just to answer** — only to verify or fill gaps
