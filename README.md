# DeepResearch AI Agent (ChatGPT / Claude / Gemini Style Web Application)

An autonomous multi-agent AI research pipeline powered by LangChain, Tavily Web Search, BeautifulSoup web scraping, LLM research synthesis, and Critic Quality evaluation—packaged inside a modern web interface.

---

## 🌟 Key Features

1. **ChatGPT / Claude / Gemini Modern Interface**:
   - Sleek dark mode design system with sidebar history and query suggestions.
   - Interactive **Agent Execution Stepper**: Real-time progress monitoring (`🔍 Searching Web` → `📷 Fetching Photos` → `📰 Scraping Content` → `✍️ Writing Report` → `🧐 Critic Review`).
   - Rich Markdown output with structured headings, key findings callout boxes, and sources.

2. **Visual Media & Image Integration**:
   - Automatically extracts and displays relevant high-definition topic photos and visuals in an inline gallery with a full-screen Lightbox view.

3. **Multi-Agent Pipeline Structure**:
   - **Search Agent**: Queries Tavily Search API for primary search results & URLs.
   - **Scraper Agent**: Fetches and cleans full web text from primary sources using BeautifulSoup.
   - **Research Writer Agent**: Synthesizes structured research reports with Introduction, Key Findings (min 3 well-explained points), Conclusion, and Source links.
   - **Research Critic Agent**: Evaluates the report for factual rigor, score (out of 10), strengths, areas for improvement, and a one-line verdict.

4. **API & Offline Demonstration Flexibility**:
   - Fully supports custom `TAVILY_API_KEY`, `MISTRAL_API_KEY`, and `OPENAI_API_KEY`.
   - Includes fallback simulation so the interface functions seamlessly out-of-the-box.

---

## 📁 Project Structure

```
ai research agent/
├── backend/
│   ├── __init__.py
│   ├── tools.py          # Tavily search, URL scraping, and image fetcher tools
│   ├── agents.py         # LLM prompt templates (Writer & Critic chains)
│   ├── pipeline.py       # Multi-agent research pipeline orchestrator
│   └── main.py           # FastAPI backend server
├── index.html            # Main web application HTML (ChatGPT/Claude/Gemini style)
├── style.css             # Glassmorphism & dark theme CSS design system
├── app.js                # Frontend JavaScript (Agent stepper, Markdown, UI logic)
├── requirements.txt      # Python backend dependencies
└── .env.example          # Environment variables template
```

---

## 🚀 Quick Start Guide

### 1. Install Backend Dependencies
```bash
pip install -r requirements.txt
```

### 2. Set Environment Variables (Optional)
Copy `.env.example` to `.env` and fill in your keys:
```env
TAVILY_API_KEY=tvly-xxxxxxxxxxxxxxxx
MISTRAL_API_KEY=xxxxxxxxxxxxxxxx
```
*(Or enter your keys directly in the UI **API & Pipeline Settings** modal)*

### 3. Run the FastAPI Backend Server
```bash
python -m backend.main
```
The FastAPI backend server will start on `http://localhost:8000`.

### 4. Launch the Web Interface
Open `index.html` directly in your browser or navigate to `http://localhost:8000`.

---

## 🧪 Testing the Agent Pipeline via Command Line

You can also run the Python pipeline directly in CLI mode:
```bash
python -m backend.pipeline
```
