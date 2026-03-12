# 🗞️ NewsTailor — Personalized News Recommender System

A production-ready personalized news recommendation platform with **hybrid AI recommendations** and **bias mitigation**. Built with FastAPI (Python ML Engine), Express.js (API Gateway), React (Frontend), and MongoDB.

```
═══════════════════════════════════════════════════════════════
                    ARCHITECTURE OVERVIEW
═══════════════════════════════════════════════════════════════

┌─────────────────┐     ┌──────────────────┐     ┌─────────────────┐
│                 │     │                  │     │                 │
│   React SPA     │────▶│  Express.js API  │────▶│  FastAPI ML     │
│   (Port 3000)   │     │  Gateway         │     │  Engine         │
│                 │     │  (Port 5000)     │     │  (Port 8000)    │
│  • Redux Store  │     │                  │     │                 │
│  • Recharts     │     │  • JWT Auth      │     │  • SBERT Embed  │
│  • Tailwind     │     │  • Rate Limit    │     │  • FAISS Index  │
│  • Inf. Scroll  │     │  • Mongoose ODM  │     │  • SVD (CF)     │
│                 │     │                  │     │  • LDA Topics   │
└─────────────────┘     └────────┬─────────┘     │  • Hybrid Blend │
                                 │               │  • Diversity    │
                                 │               │    Injector     │
                                 ▼               │                 │
                        ┌──────────────────┐     └────────┬────────┘
                        │                  │              │
                        │   MongoDB 7.0    │◀─────────────┘
                        │   (Port 27017)   │
                        │                  │
                        │  • users         │
                        │  • articles      │
                        │  • interactions  │
                        │  • rec_logs      │
                        │  • topics        │
                        └──────────────────┘
```

## ✨ Key Features

- **Hybrid Recommendation Engine**: 70/30 blend of Collaborative Filtering (SVD) and Content-Based Filtering (FAISS + SBERT)
- **Bias Mitigation**: Shannon entropy-based diversity injection detects filter bubbles and injects articles from underrepresented topics
- **Cold Start Handling**: Gracefully handles new users with popularity-based and topic-preference fallbacks
- **Real-time Metrics**: NDCG@10, diversity scores, and topic distribution dashboards
- **Adaptive Weights**: User CF/CBF weights automatically adjust based on feedback patterns
- **10,000 Synthetic Articles**: Realistic dataset across 7 categories with political lean annotations

---

## 📋 Prerequisites

| Tool     | Version  |
|----------|----------|
| Python   | 3.11+    |
| Node.js  | 18+      |
| MongoDB  | 7.0+     |
| Docker   | 24+      |
| npm      | 9+       |

---

## 🚀 Quick Start (Docker)

```bash
# 1. Clone and enter project
cd NewsTailor

# 2. Build and start all services
docker-compose up --build -d

# 3. Run the ML pipeline (inside ml-engine container)
docker exec -it newstailor-ml-engine bash -c "
  python scripts/generate_dataset.py && \
  python scripts/build_embeddings.py && \
  python scripts/build_faiss_index.py && \
  python scripts/train_lda.py && \
  python scripts/seed_interactions.py
"
```

Then visit: **http://localhost:3000**

---

## 🔧 Manual Setup

### 1. Start MongoDB

```bash
# Using Docker
docker run -d --name mongo -p 27017:27017 mongo:7

# Or install locally: https://www.mongodb.com/docs/manual/installation/
```

### 2. ML Engine (Python)

```bash
cd ml-engine

# Create virtual environment
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Copy env file
cp .env.example .env

# Run ML pipeline (in order!)
python scripts/generate_dataset.py     # Step 1: Generate 10K articles
python scripts/build_embeddings.py     # Step 2: Build SBERT embeddings
python scripts/build_faiss_index.py    # Step 3: Build FAISS index
python scripts/train_lda.py            # Step 4: Train LDA topic model
python scripts/seed_interactions.py    # Step 5: Seed user interactions

# Start FastAPI server
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

### 3. Backend (Node.js)

```bash
cd backend

# Install dependencies
npm install

# Copy env file
cp .env.example .env

# Start Express server
npm run dev
```

### 4. Frontend (React)

```bash
cd frontend

# Install dependencies
npm install

# Copy env file
cp .env.example .env

# Start Vite dev server
npm run dev
```

---

## 📊 ML Pipeline Steps

| Step | Script | Description | Output |
|------|--------|-------------|--------|
| 1 | `generate_dataset.py` | Creates 10,000 synthetic news articles across 7 categories | `data/articles.json` |
| 2 | `build_embeddings.py` | Encodes articles with SBERT (all-MiniLM-L6-v2, 384-dim) | `data/embeddings.npy` |
| 3 | `build_faiss_index.py` | Builds FAISS IndexFlatIP + IndexIVFFlat | `data/faiss_index.bin` |
| 4 | `train_lda.py` | Trains 10-topic LDA model, updates articles with topic weights | `data/lda_model.pkl` |
| 5 | `seed_interactions.py` | Creates 500 users with 20-100 interactions each | MongoDB + `data/interactions.json` |

---

## 📡 API Documentation

### Authentication

| Method | Endpoint | Description | Auth |
|--------|----------|-------------|------|
| POST | `/api/auth/register` | Register new user | No |
| POST | `/api/auth/login` | Login, returns JWT | No |
| GET | `/api/auth/me` | Get current user | Yes |
| POST | `/api/auth/refresh-token` | Refresh JWT | Yes |

### Feed & Recommendations

| Method | Endpoint | Description | Auth |
|--------|----------|-------------|------|
| GET | `/api/feed` | Get personalized feed | Yes |
| GET | `/api/feed/trending` | Get trending articles | Yes |
| GET | `/api/feed/article/:id` | Get single article | Yes |

### Feedback

| Method | Endpoint | Description | Auth |
|--------|----------|-------------|------|
| POST | `/api/feedback` | Submit vote (+1/-1/0) | Yes |
| GET | `/api/feedback/history` | Get interaction history | Yes |

### Metrics

| Method | Endpoint | Description | Auth |
|--------|----------|-------------|------|
| GET | `/api/metrics` | Get user analytics | Yes |

### ML Engine (Internal)

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/health` | Health check |
| GET | `/recommend/:userId` | Get ML recommendations |
| POST | `/feedback` | Process feedback for model |

---

## 🛡️ How Bias Mitigation Works

### The Problem: Filter Bubbles
Recommendation systems tend to create **echo chambers** by only showing content similar to what users have already consumed. This reinforces existing biases.

### Our Solution: Diversity Injection

1. **Topic Modeling**: 10-topic LDA model assigns topic distributions to every article
2. **Entropy Measurement**: For each recommendation set, we compute **Shannon entropy**:

```
H(X) = -Σ p(xᵢ) · log₂(p(xᵢ))
```

Where `p(xᵢ)` is the proportion of topic `i` in the recommended articles.

3. **Bubble Detection**: If entropy falls below **0.6** (indicating topic concentration), the system flags a potential filter bubble
4. **Diversity Injection**: The system identifies **underrepresented topics** (< 10% share) and replaces the bottom 3 candidates with high-scoring articles from those topics
5. **Transparency**: Injected articles are marked with a "✨ Diversity Pick" badge so users understand why they're seeing them

### Diversity Score Scale
| Score | Label | Meaning |
|-------|-------|---------|
| ≥ 0.7 | ✅ Diverse Feed | Good topic coverage |
| 0.4 – 0.7 | ◐ Moderately Diverse | Some topics underrepresented |
| < 0.4 | ⚠️ Filter Bubble | Poor diversity, injection active |

---

## 📈 Evaluation Metrics

### NDCG@K (Normalized Discounted Cumulative Gain)
Measures recommendation relevance quality. Articles the user liked are treated as relevant.

```
DCG@K = Σᵢ₌₁ᴷ relᵢ / log₂(i + 1)
NDCG@K = DCG@K / IDCG@K
```

### Shannon Entropy
Measures diversity of topic distribution. Higher entropy = more diverse.

```
H = -Σ pᵢ · log₂(pᵢ)
Normalized: H / log₂(num_topics)
```

### Intra-List Diversity (ILD)
Average pairwise cosine distance between recommended article embeddings. Higher = more diverse content.

---

## 🚢 Deployment Guide

### Vercel (Frontend)

```bash
cd frontend
npx vercel --prod
```

Set environment variable: `VITE_API_URL=https://your-backend.onrender.com/api`

### Render (Backend + ML Engine)

1. **Backend**: Create a Web Service, connect repo, set root directory to `backend/`, start command `node src/app.js`
2. **ML Engine**: Create a Web Service, set root directory to `ml-engine/`, start command `uvicorn app.main:app --host 0.0.0.0 --port 8000`
3. **MongoDB**: Use MongoDB Atlas (free tier) and update `MONGO_URI` in both services

---

## 📁 Project Structure

```
NewsTailor/
├── ml-engine/              # Python FastAPI ML Service
│   ├── app/
│   │   ├── main.py         # FastAPI entry point
│   │   ├── config.py       # Environment config
│   │   ├── models/         # ML models (SBERT, FAISS, SVD, LDA, Hybrid)
│   │   ├── routes/         # API endpoints
│   │   ├── services/       # Business logic
│   │   ├── database/       # PyMongo connection
│   │   └── utils/          # Helpers
│   ├── scripts/            # ML pipeline scripts
│   ├── data/               # Generated data files
│   └── requirements.txt
├── backend/                # Node.js Express API Gateway
│   └── src/
│       ├── app.js          # Express entry point
│       ├── config/         # DB + env config
│       ├── models/         # Mongoose schemas
│       ├── controllers/    # Request handlers
│       ├── routes/         # Route definitions
│       ├── middleware/      # Auth, rate limit, errors
│       └── utils/          # API client
├── frontend/               # React + Vite + Tailwind
│   └── src/
│       ├── App.jsx         # Routes + auth guards
│       ├── api/            # Axios API layer
│       ├── components/     # UI components
│       ├── pages/          # Page views
│       ├── store/          # Redux slices
│       └── hooks/          # Custom React hooks
├── docker-compose.yml      # Full stack orchestration
└── README.md
```

---

## 📝 License

MIT License. Built for educational and portfolio purposes.
