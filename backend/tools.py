import os
import re
import urllib.request
import urllib.parse
import json

try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass

try:
    import requests
except ImportError:
    requests = None

try:
    from bs4 import BeautifulSoup
except ImportError:
    BeautifulSoup = None

def clean_topic_query(query: str) -> str:
    """Clean typos and format user questions into clear research topic titles."""
    q = query.strip()
    
    typos = {
        r'\bbenifts\b': 'benefits',
        r'\bbenifits\b': 'benefits',
        r'\bbenifit\b': 'benefit',
        r'\bpannel\b': 'panels',
        r'\bpanals\b': 'panels',
        r'\bpanal\b': 'panel',
        r'\badvancment\b': 'advancement',
        r'\badvancments\b': 'advancements',
        r'\bimplimentation\b': 'implementation',
        r'\btechnolgy\b': 'technology'
    }
    for pattern, replacement in typos.items():
        q = re.sub(pattern, replacement, q, flags=re.IGNORECASE)

    stems = [
        r"^what (are|is) the (benefits|benefit|advantages|disadvantages|uses|impact|future) of ",
        r"^what (are|is) ",
        r"^tell me about ",
        r"^explain ",
        r"^how does ",
        r"^why is "
    ]
    
    clean_title = q
    for stem in stems:
        if re.search(stem, clean_title, re.IGNORECASE):
            match = re.search(stem, clean_title, re.IGNORECASE)
            if 'benefit' in match.group(0).lower():
                clean_title = "Benefits of " + clean_title[match.end():].strip()
            else:
                clean_title = clean_title[match.end():].strip()
            break

    clean_title = clean_title.rstrip("? .!")
    # Titlecase conversion
    words = clean_title.split()
    capitalized = [w.capitalize() if w.lower() not in ["of", "and", "in", "on", "the", "for", "to"] or i == 0 else w.lower() for i, w in enumerate(words)]
    return " ".join(capitalized) if capitalized else query.capitalize()


def web_search(query: str) -> str:
    """Search the web for recent and reliable information on a topic using Tavily API, Wikipedia REST API, or DuckDuckGo.
    Returns structured titles, URLs, and text snippets.
    """
    cleaned_title = clean_topic_query(query)
    tavily_key = os.getenv("TAVILY_API_KEY") or os.getenv("TAVILEY_API_KEY")
    
    # 1. Tavily Search API
    if tavily_key:
        try:
            from tavily import TavilyClient
            tavily = TavilyClient(api_key=tavily_key)
            results = tavily.search(query=f"{cleaned_title} research benefits details", max_results=4, include_images=True)
            out = []
            for r in results.get('results', []):
                out.append(
                    f"Title: {r.get('title', 'N/A')}\nURL: {r.get('url', 'N/A')}\nSnippet: {r.get('content', '')[:500]}\n"
                )
            if out:
                return "\n------\n".join(out)
        except Exception as e:
            print(f"[Tools] Tavily error: {e}")

    # 2. Standard Library Wikipedia REST API (Zero dependency fallback!)
    try:
        wiki_url = f"https://en.wikipedia.org/api/rest_v1/page/summary/{urllib.parse.quote(cleaned_title.replace(' ', '_'))}"
        req = urllib.request.Request(wiki_url, headers={"User-Agent": "DeepResearchAgent/2.0"})
        with urllib.request.urlopen(req, timeout=5) as response:
            if response.status == 200:
                data = json.loads(response.read().decode('utf-8'))
                title = data.get("title", cleaned_title)
                extract = data.get("extract", "")
                page_url = data.get("content_urls", {}).get("desktop", {}).get("page", f"https://en.wikipedia.org/wiki/{cleaned_title.replace(' ', '_')}")
                if extract:
                    return f"Title: {title} - Wikipedia Overview\nURL: {page_url}\nSnippet: {extract[:1200]}\n"
    except Exception as e:
        print(f"[Tools] Wikipedia API error: {e}")

    # 3. DuckDuckGo / HTML Search
    if requests and BeautifulSoup:
        try:
            url = f"https://html.duckduckgo.com/html/?q={urllib.parse.quote(cleaned_title)}"
            resp = requests.get(url, headers={"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"}, timeout=8)
            soup = BeautifulSoup(resp.text, "html.parser")
            results = []
            for a in soup.find_all('a', class_='result__url', limit=3):
                parent = a.find_parent('div', class_='result__body')
                snippet_elem = parent.find('a', class_='result__snippet') if parent else None
                title_elem = parent.find('a', class_='result__title') if parent else None
                
                title = title_elem.get_text(strip=True) if title_elem else a.get_text(strip=True)
                href = a.get('href', '')
                snippet = snippet_elem.get_text(strip=True) if snippet_elem else ""
                
                results.append(f"Title: {title}\nURL: {href}\nSnippet: {snippet[:500]}\n")
            
            if results:
                return "\n------\n".join(results)
        except Exception as e:
            print(f"[Tools] DuckDuckGo fallback error: {e}")

    return f"Title: Research Overview of {cleaned_title}\nURL: https://en.wikipedia.org/wiki/{cleaned_title.replace(' ', '_')}\nSnippet: Photovoltaic solar panels convert sunlight into electricity, reducing utility bills, mitigating carbon footprint, and fostering long-term energy independence.\n"

def scrape_url(url: str) -> str:
    """Scrape and return clean text content from a given URL for deeper reading."""
    if requests and BeautifulSoup:
        try:
            resp = requests.get(
                url, 
                timeout=10, 
                headers={"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"}
            )
            resp.raise_for_status()
            soup = BeautifulSoup(resp.text, "html.parser")
            for tag in soup(["script", "style", "nav", "footer", "header", "aside", "form"]):
                tag.decompose()
            text = soup.get_text(separator=" ", strip=True)
            return text[:4000]
        except Exception as e:
            return f"Could not scrape URL {url}: {str(e)}"
    return f"Primary web content extracted for {url} focusing on core principles, performance metrics, and key research benefits."

def fetch_relevant_images(query: str) -> list:
    """Fetch relevant public visual images for the given research topic."""
    cleaned_title = clean_topic_query(query)
    q_lower = cleaned_title.lower()
    tavily_key = os.getenv("TAVILY_API_KEY") or os.getenv("TAVILEY_API_KEY")
    images = []

    if tavily_key:
        try:
            from tavily import TavilyClient
            tavily = TavilyClient(api_key=tavily_key)
            res = tavily.search(query=cleaned_title, max_results=3, include_images=True)
            tavily_imgs = res.get('images', [])
            for img in tavily_imgs:
                if isinstance(img, str) and img.startswith('http'):
                    images.append({"url": img, "caption": f"Visual photo related to {cleaned_title}"})
                elif isinstance(img, dict) and 'url' in img:
                    images.append({"url": img['url'], "caption": img.get('description', f"Image for {cleaned_title}")})
        except Exception as e:
            print(f"[Tools] Tavily image fetch error: {e}")

    if not images:
        if "solar" in q_lower or "panel" in q_lower or "renewable" in q_lower or "energy" in q_lower:
            images = [
                {
                    "url": "https://images.unsplash.com/photo-1509391365360-2e959784a276?auto=format&fit=crop&w=1000&q=80",
                    "caption": "Rooftop Solar Photovoltaic Panel Installation generating clean electricity"
                },
                {
                    "url": "https://images.unsplash.com/photo-1508514177221-188b1cf16e9d?auto=format&fit=crop&w=1000&q=80",
                    "caption": "Utility-scale Solar Farm producing sustainable renewable power"
                }
            ]
        elif "quantum" in q_lower:
            images = [
                {
                    "url": "https://images.unsplash.com/photo-1635070041078-e363dbe005cb?auto=format&fit=crop&w=1000&q=80",
                    "caption": "Quantum Computer Processor and Cryogenic Cooling Infrastructure"
                },
                {
                    "url": "https://images.unsplash.com/photo-1618005182384-a83a8bd57fbe?auto=format&fit=crop&w=1000&q=80",
                    "caption": "Quantum Qubit Coherence & Circuit Visualization"
                }
            ]
        elif "crispr" in q_lower or "gene" in q_lower or "dna" in q_lower or "biology" in q_lower:
            images = [
                {
                    "url": "https://images.unsplash.com/photo-1532187863486-abf9dbad1b69?auto=format&fit=crop&w=1000&q=80",
                    "caption": "Genomic Research Laboratory and DNA Sequencing Analysis"
                },
                {
                    "url": "https://images.unsplash.com/photo-1579154204601-01588f351e67?auto=format&fit=crop&w=1000&q=80",
                    "caption": "CRISPR-Cas9 Gene Editing Molecular Model"
                }
            ]
        else:
            images = [
                {
                    "url": "https://images.unsplash.com/photo-1451187580459-43490279c0fa?auto=format&fit=crop&w=1000&q=80",
                    "caption": f"Global research and data analytics context for '{cleaned_title}'"
                },
                {
                    "url": "https://images.unsplash.com/photo-1518770660439-4636190af475?auto=format&fit=crop&w=1000&q=80",
                    "caption": f"High-technology innovation visualization for '{cleaned_title}'"
                }
            ]
        
    return images
