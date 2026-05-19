# ULTRON AI — Brain Discussion Notes
# Date: Session in progress
# Participants: Developer + Kiro (AI)
# Status: ACTIVE — being updated

═══════════════════════════════════════════════════════════════
## SECTION 1: PERSONALITY & EVOLUTION
═══════════════════════════════════════════════════════════════

### ✅ DECIDED: Personality Evolution
- Starts FORMAL: "Yes sir, understood sir, right away sir"
- After 50 interactions → CASUAL: "Got it, on it, sure"
- After 200 interactions → FAMILIAR: uses name, references past convos, occasional humor
- After 500 interactions → COMPANION: warm, personal, like a real partner
- Familiarity score stored in SQLite, increases every session
- NEVER loses respect — just gets warmer and more natural
- BUILD: familiarity_score in persistent_memory.py

### ✅ DECIDED: Mood Memory & Adaptation
- Detects STRESS: short commands, repeated questions, "why isn't this working", late night
- Detects HAPPINESS: "great", "awesome", "thanks", positive words
- Detects TIREDNESS: late night usage (after 11pm), slow/short commands
- Detects FOCUS: technical commands, no small talk
- Response changes:
  → Stressed: shorter answers, no jokes, "I'll handle it sir"
  → Happy: can be playful, add light humor
  → Tired: softer tone, "you should rest sir", shorter responses
  → Focused: pure execution, no filler
- BUILD: mood_detector.py in brain/

### ✅ DECIDED: Predict Next Query (Sequence Predictor)
- Tracks command sequences in SQLite
- Morning pattern: briefing → weather → calendar → news
- Work pattern: vscode → search → stackoverflow
- After detecting same pattern 3+ times → proactively offers next step
- "Sir, you usually check news after weather — want me to?"
- BUILD: sequence_predictor.py in brain/

### ✅ DECIDED: Debate / Push Back
- If user says something factually wrong → Ultron corrects politely
- "Actually sir, based on what I know, that's not quite right. [correct fact]"
- If user insists → "I understand your view sir, but my sources say otherwise"
- Never aggressive — always respectful but honest
- Only pushes back if confidence > 85%
- BUILD: add to reasoning_engine.py

### ✅ DECIDED: Confidence Levels
- High (>85%): speaks directly — "The speed of light is 300,000 km/s"
- Medium (55-85%): "I believe..." / "From what I know..."
- Low (<55%): "I'm not certain, but..." / "You may want to verify this sir"
- Unknown: "I don't have that yet sir, but I'm adding it to my study queue"
- Already partially built in response_generator.py — needs full integration

═══════════════════════════════════════════════════════════════
## SECTION 2: KNOWLEDGE & LEARNING
═══════════════════════════════════════════════════════════════

### ✅ DECIDED: How Ultron Should Learn (Full Vision)

CURRENT (what we built):
  - Wikipedia scraping every 60s (background thread)
  - Wolfram Alpha for factual queries (cached permanently)
  - Silent extraction from every conversation
  - Curiosity queue (topics added automatically)
  - Forgetting engine (decays old low-confidence facts)
  - SQLite knowledge store with confidence scoring

WHAT IT SHOULD BECOME:
  Layer 1 — PASSIVE (always running):
    Every 60s  → study curiosity queue topic (Wikipedia)
    Every 5min → scan BBC/Reuters/HN for new events
    Every 10min → check stock/crypto prices
    Every 1hr  → deep-dive one topic (full Wikipedia article)
    Every 6hr  → arXiv for latest science papers

  Layer 2 — TRIGGERED (when user asks):
    User asks about X → immediately learn X deeply
    User asks news → fetch + analyze + explain + solve
    User asks stock → fetch + analyze trend + predict

  Layer 3 — SELF-DIRECTED (curiosity engine):
    After learning Python → auto-queue: Django, Flask, NumPy
    After learning Einstein → auto-queue: Relativity, Quantum, CERN
    After learning Apple stock → auto-queue: NASDAQ, tech sector, competitors
    Generates its OWN questions without user asking

  Layer 4 — CROSS-DOMAIN CONNECTIONS:
    News event + Economic knowledge → "this will affect markets because..."
    Medical news + Biology knowledge → "this works because..."
    Tech news + Programming knowledge → "this is significant because..."

### ✅ DECIDED: Knowledge Domains to Master

LIVE DATA (real-time):
  - News (world, tech, science, business)
  - Stock prices + analysis + trends
  - Crypto prices (Bitcoin, Ethereum, etc.)
  - Weather (already have)
  - Sports scores + analysis
  - Currency exchange rates
  - Trending topics (Twitter/Reddit trends)
  - Flight/traffic status

DEEP KNOWLEDGE (learned & stored):
  - History of every topic
  - Science (physics, biology, chemistry, astronomy)
  - Mathematics (all levels)
  - Technology & programming
  - Medicine & health
  - Law & legal concepts
  - Psychology & behavior
  - Philosophy
  - Economics & finance
  - Geography & culture
  - Art & music
  - Literature

### ✅ DECIDED: Multi-Source Learning
  Wikipedia → general knowledge (have)
  BBC RSS → current events (have)
  Reuters RSS → world news
  TechCrunch RSS → tech news
  arXiv → science papers (abstracts)
  Stack Overflow → programming Q&A
  PubMed → medical research
  Yahoo Finance → stocks
  CoinGecko → crypto
  Alpha Vantage → financial data (free tier)

═══════════════════════════════════════════════════════════════
## SECTION 3: NEWS INTELLIGENCE (KEY DECISION)
═══════════════════════════════════════════════════════════════

### ✅ DECIDED: News Should Be ANALYZED, Not Just Read

CURRENT (bad):
  User: "latest news"
  Ultron: reads BBC headline titles
  → "Apple reports record earnings." Done. No depth.

WHAT IT SHOULD BE:
  User: "latest news"
  Ultron:
    → Fetches headline + full article
    → Extracts: WHO, WHAT, WHERE, WHEN, WHY, HOW
    → Connects to existing knowledge base
    → Reasons: Why did this happen?
    → Analyzes: What does this mean? What is the impact?
    → Predicts: What might happen next?
    → Speaks: Full intelligent briefing

  EXAMPLE OUTPUT:
  "Sir, US inflation rose to 3.2% today.
   This is happening because the Federal Reserve kept interest rates high.
   The impact is that borrowing costs remain expensive for consumers.
   Based on historical patterns, this may ease in Q3 if employment data weakens."

### News Intelligence Engine Design:
  fetch(topic) → RSS feeds: BBC, Reuters, TechCrunch, Bloomberg
  analyze(article) → Extract WHO/WHAT/WHERE/WHEN/WHY/HOW
  explain(article, depth) → brief/full/deep
  solve(problem) → search knowledge for solutions, suggest approaches
  connect(article) → link to existing knowledge base

═══════════════════════════════════════════════════════════════
## SECTION 4: STOCK & FINANCE INTELLIGENCE
═══════════════════════════════════════════════════════════════

### ✅ DECIDED: Stock Analysis, Not Just Prices

Data sources (free):
  - Yahoo Finance → stock prices, history, fundamentals
  - CoinGecko API → crypto prices (free, no key)
  - Alpha Vantage → free tier (500 calls/day)
  - Investing.com RSS → financial news

What Ultron does:
  "AAPL stock" →
    Current price: $189.50 (+1.2% today)
    52-week range: $124 - $199
    Trend: Upward for 3 weeks
    Why: Strong iPhone sales + AI announcements
    Sentiment: Positive (from news analysis)
    Prediction: Likely to test $195 resistance

  "Should I be worried about inflation?" →
    Current CPI: 3.2%
    Historical context: Peak was 9.1% in 2022
    What it means: Purchasing power down ~3%
    What typically happens next: Fed may cut rates in Q4

═══════════════════════════════════════════════════════════════
## SECTION 5: OCR — ENHANCED VISION
═══════════════════════════════════════════════════════════════

### ✅ DECIDED: OCR Should UNDERSTAND, Not Just Read

LEVEL 1 (have): Read text from screen region
LEVEL 2 (need): Understand what it read
LEVEL 3 (need): Act on what it understood

USE CASES:
  Screenshot of error message →
    OCR reads it →
    Brain recognizes Python/JS/etc error →
    Explains what caused it →
    Suggests exact fix

  Screenshot of a document →
    OCR reads it →
    Summarizes key points →
    Answers questions about it

  Screenshot of a chart/graph →
    OCR reads numbers →
    Analyzes trend →
    Explains what it means

  Screenshot of code →
    OCR reads it →
    Reviews it →
    Suggests improvements

  Screenshot of news article →
    OCR reads it →
    Analyzes it (WHO/WHAT/WHY/HOW) →
    Speaks full analysis

═══════════════════════════════════════════════════════════════
## SECTION 6: CORE INTELLIGENCE PHILOSOPHY
═══════════════════════════════════════════════════════════════

### ✅ THE FUNDAMENTAL PRINCIPLE (most important note)

Every piece of information Ultron receives must go through:
  RAW DATA → UNDERSTAND → CONNECT → ANALYZE → PREDICT → RESPOND

NOT just read. THINK.

When Tony asks Jarvis "what's happening with the reactor?" —
Jarvis doesn't just read a sensor value. It:
  1. Reads the data
  2. Understands what it means
  3. Connects it to what it knows about reactors
  4. Predicts what will happen
  5. Suggests what to do
  6. Speaks it naturally

THAT is what we are building.

### ✅ INTELLIGENCE GAPS TO FIX:
  1. Wikipedia only → Add BBC, Reuters, arXiv, Stack Overflow, PubMed
  2. No real-time data → Add stocks, crypto, live news
  3. Learning is slow (1 topic/min) → Increase to 3 topics per cycle
  4. No self-directed curiosity → Add curiosity engine
  5. No cross-domain reasoning → Connect news to economics, tech to code
  6. OCR reads but doesn't understand → Add OCR intelligence layer

═══════════════════════════════════════════════════════════════
## SECTION 7: BUILD ROADMAP (AGREED)
═══════════════════════════════════════════════════════════════

PHASE 1 — Intelligence Core (NOW):
  [ ] News Intelligence Engine (fetch + analyze + explain + solve)
  [ ] Stock/Finance Engine (Yahoo Finance + CoinGecko + analysis)
  [ ] Enhanced OCR (read → understand → act)
  [ ] Self-directed curiosity engine
  [ ] Cross-domain connection engine

PHASE 2 — Personality & Evolution:
  [ ] Familiarity system (formal → casual → companion)
  [ ] Mood detector (stress/happy/tired/focused)
  [ ] Sequence predictor (predict next command)
  [ ] Debate/pushback system (polite correction)

PHASE 3 — Deep Learning:
  [ ] Multi-source learning (arXiv, Stack Overflow, PubMed)
  [ ] Knowledge connection graph (auto-expand related topics)
  [ ] Real-time data feeds (stocks, crypto, news, weather)

PHASE 4 — Voice & GUI:
  [ ] Voice schematics (to be discussed)
  [ ] GUI (Three.js orb + chat — to be discussed)

═══════════════════════════════════════════════════════════════
## SECTION 8: STILL TO DISCUSS
═══════════════════════════════════════════════════════════════

  [ ] Voice schematics — frequency, tone, emotional variation, wake word
  [ ] GUI — layout, features, connection to brain
  [ ] Any other intelligence topics

═══════════════════════════════════════════════════════════════
## WHAT WE HAVE BUILT SO FAR (STATUS)
═══════════════════════════════════════════════════════════════

BUILT & WORKING:
  ✅ Voice I/O (simultaneous mic + keyboard)
  ✅ Wikipedia learning (background thread)
  ✅ Wolfram Alpha (spoken + short APIs, permanent cache)
  ✅ SQLite persistent memory (survives restart)
  ✅ Silent learning from every conversation
  ✅ Habit tracking
  ✅ Persistent reminders (survive restart)
  ✅ Background learner (always-on daemon)
  ✅ Proactive engine (battery, time alerts)
  ✅ TF-IDF intent matching (our own, no ML framework)
  ✅ Multi-hop reasoning engine (our own)
  ✅ Response generator (natural language, templates)
  ✅ NLP engine (30+ intents, entity extraction, sentiment)
  ✅ Email reader (IMAP Gmail)
  ✅ Calendar manager (natural language, SQLite, repeating)
  ✅ Clipboard history (monitors + SQLite)
  ✅ App usage tracker
  ✅ System control (volume, brightness, mouse, keyboard)
  ✅ PC automation (notepad, vscode, windows, browser)
  ✅ Vision/OCR (basic — reads screen text)
  ✅ 24 modules, 15,000+ lines of code

NEEDS BUILDING (from this discussion):
  ❌ News Intelligence Engine
  ❌ Stock/Finance Engine
  ❌ Enhanced OCR (understand + act)
  ❌ Self-directed curiosity
  ❌ Cross-domain reasoning
  ❌ Familiarity/personality evolution
  ❌ Mood detector
  ❌ Sequence predictor
  ❌ Multi-source learning (arXiv, SO, PubMed)
  ❌ Voice schematics upgrade
  ❌ GUI completion
