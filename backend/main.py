import os
import sys
from fastapi import FastAPI, HTTPException, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel
from typing import Optional, List, Dict, Any

# Ensure project directory is in python path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from backend.pipeline import run_research_pipeline

app = FastAPI(
    title="AI Research Agent API",
    description="Backend API powering Tavily search, URL web scraping, LLM research writer, and critic evaluation.",
    version="1.0.0"
)

# Enable CORS for frontend web application
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class ResearchRequest(BaseModel):
    topic: str
    tavily_api_key: Optional[str] = None
    mistral_api_key: Optional[str] = None
    openai_api_key: Optional[str] = None

class ResearchResponse(BaseModel):
    status: str
    topic: str
    search_results: str
    scraped_content: str
    images: List[Dict[str, Any]]
    report: str
    critic: str

@app.get("/api/health")
def health_check():
    return {
        "status": "online",
        "service": "AI Research Agent Pipeline",
        "tavily_key_configured": bool(os.getenv("TAVILY_API_KEY") or os.getenv("TAVILEY_API_KEY")),
        "mistral_key_configured": bool(os.getenv("MISTRAL_API_KEY")),
        "openai_key_configured": bool(os.getenv("OPENAI_API_KEY"))
    }

@app.post("/api/research", response_model=ResearchResponse)
def conduct_research(request: ResearchRequest):
    if not request.topic or len(request.topic.strip()) == 0:
        raise HTTPException(status_code=400, detail="Research topic cannot be empty.")

    # Temporarily set environment variables if passed in request
    if request.tavily_api_key:
        os.environ["TAVILY_API_KEY"] = request.tavily_api_key
    if request.mistral_api_key:
        os.environ["MISTRAL_API_KEY"] = request.mistral_api_key
    if request.openai_api_key:
        os.environ["OPENAI_API_KEY"] = request.openai_api_key

    try:
        results = run_research_pipeline(request.topic.strip())
        return ResearchResponse(
            status="success",
            topic=results["topic"],
            search_results=results["search_results"],
            scraped_content=results["scraped_content"],
            images=results["images"],
            report=results["report"],
            critic=results["critic"]
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Research pipeline failed: {str(e)}")

# Serve frontend root if hosted together
parent_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if os.path.exists(os.path.join(parent_dir, "index.html")):
    app.mount("/", StaticFiles(directory=parent_dir, html=True), name="static")

if __name__ == "__main__":
    import uvicorn
    print("\n🚀 Starting AI Research Agent FastAPI server on http://localhost:8000 ...")
    uvicorn.run(app, host="0.0.0.0", port=8000)
