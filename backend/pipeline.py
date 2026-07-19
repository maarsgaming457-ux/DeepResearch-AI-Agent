import re
from backend.tools import web_search, scrape_url, fetch_relevant_images
from backend.agents import get_llm, WRITER_PROMPT_TEMPLATE, CRITIC_PROMPT_TEMPLATE, generate_fallback_report, generate_fallback_critique

def run_research_pipeline(topic: str, progress_callback=None) -> dict:
    """Executes the full multi-agent research pipeline:
    1. Search Web for topic
    2. Extract relevant visual photos
    3. Scrape relevant URLs for deep reading
    4. Generate research report via Research Writer
    5. Evaluate research report via Research Critic
    """
    state = {
        "topic": topic,
        "search_results": "",
        "scraped_content": "",
        "images": [],
        "report": "",
        "critic": ""
    }

    # Step 1: Web Search
    if progress_callback:
        progress_callback("search", f"Searching web for recent and reliable information on '{topic}'...")
    
    state["search_results"] = web_search(topic)
    print(f"\n[Pipeline] Search Completed. Length: {len(state['search_results'])}")

    # Step 2: Extract Relevant Images
    if progress_callback:
        progress_callback("images", f"Fetching relevant high-definition visual media and photos...")
    state["images"] = fetch_relevant_images(topic)

    # Step 3: Scrape Content
    if progress_callback:
        progress_callback("scrape", "Extracting deep content from primary search source URL...")

    # Extract first http/https URL from search results
    urls = re.findall(r'https?://[^\s\n]+', state["search_results"])
    target_url = urls[0] if urls else f"https://en.wikipedia.org/wiki/{topic.replace(' ', '_')}"
    
    state["scraped_content"] = scrape_url(target_url)
    print(f"[Pipeline] Scraping Completed from {target_url}. Length: {len(state['scraped_content'])}")

    # Step 4: Generate Report via LLM or Fallback Generator
    if progress_callback:
        progress_callback("write", "Synthesizing research report via Research Writer Agent...")

    llm = get_llm()
    combined_research = (
        f"Search Results:\n{state['search_results']}\n\n"
        f"Detailed Scraped Content:\n{state['scraped_content']}"
    )

    if llm:
        try:
            from langchain_core.prompts import ChatPromptTemplate
            from langchain_core.output_parsers import StrOutputParser
            
            writer_prompt = ChatPromptTemplate.from_messages([
                ("system", "You are an expert research writer. Write clear, structured, and insightful reports."),
                ("human", WRITER_PROMPT_TEMPLATE)
            ])
            writer_chain = writer_prompt | llm | StrOutputParser()
            state["report"] = writer_chain.invoke({
                "topic": topic,
                "research": combined_research
            })
        except Exception as e:
            print(f"[Pipeline] LLM Writer error: {e}, using fallback generator")
            state["report"] = generate_fallback_report(topic, state["search_results"], state["scraped_content"])
    else:
        state["report"] = generate_fallback_report(topic, state["search_results"], state["scraped_content"])

    # Step 5: Critic Evaluation
    if progress_callback:
        progress_callback("critic", "Evaluating research quality & factual rigor via Research Critic...")

    if llm:
        try:
            from langchain_core.prompts import ChatPromptTemplate
            from langchain_core.output_parsers import StrOutputParser

            critic_prompt = ChatPromptTemplate.from_messages([
                ("system", "You are a sharp and constructive research critic. Be honest and specific."),
                ("human", CRITIC_PROMPT_TEMPLATE)
            ])
            critic_chain = critic_prompt | llm | StrOutputParser()
            state["critic"] = critic_chain.invoke({
                "report": state["report"]
            })
        except Exception as e:
            print(f"[Pipeline] LLM Critic error: {e}, using fallback critique")
            state["critic"] = generate_fallback_critique(state["report"])
    else:
        state["critic"] = generate_fallback_critique(state["report"])

    if progress_callback:
        progress_callback("complete", "Research pipeline completed successfully.")

    return state

if __name__ == "__main__":
    test_topic = "Quantum Computing in 2026"
    res = run_research_pipeline(test_topic, lambda step, msg: print(f"[{step.upper()}] {msg}"))
    print("\n--- FINAL REPORT ---")
    print(res["report"])
    print("\n--- CRITIC REVIEW ---")
    print(res["critic"])
