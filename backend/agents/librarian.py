import asyncio
import os
import re

import pymupdf4llm
from duckduckgo_search import DDGS
from groq import Groq

from state import VideoGenState

GROQ_MODEL = os.getenv("GROQ_MODEL", "llama-3.3-70b-versatile")

def _clean_markdown(md_text: str) -> str:
    md_text = re.sub(r"\n{3,}", "\n\n", md_text)
    return md_text.strip()

async def run_librarian(state: VideoGenState) -> VideoGenState:
    state["status"] = "extracting"

    # 1) PDF to Markdown (extract full text)
    try:
        md_text = pymupdf4llm.to_markdown(state["pdf_path"])
        md_text = _clean_markdown(md_text)
        # Keep roughly the first ~8000 words to fit within context limits safely
        if len(md_text) > 40000:
            md_text = md_text[:40000] + "\n...[TRUNCATED]..."
    except Exception as e:
        state["status"] = "failed"
        state["error"] = f"Failed to extract PDF: {str(e)}"
        return state

    if not md_text:
        state["status"] = "failed"
        state["error"] = "No content extracted from PDF"
        return state

    client = Groq(api_key=os.environ["GROQ_API_KEY"])

    # 2) Step 1: Identify concept and formulate search query
    identify_prompt = f"""You are a mathematical researcher. Read the following excerpt from a document.
    
    1. Identify the primary mathematical theorem, concept, or proof being discussed.
    2. Formulate a highly specific search query to find the rigorous definition and standard formula for this theorem on the web.
    
    Output ONLY the search query string. No quotes, no markdown, no explanation.
    
    Document Excerpt:
    {md_text[:5000]}
    """
    
    try:
        query_response = client.chat.completions.create(
            model=GROQ_MODEL,
            messages=[{"role": "user", "content": identify_prompt}],
            temperature=0.1,
            max_tokens=100,
        )
        search_query = (query_response.choices[0].message.content or "").strip().strip('"').strip("'")
    except Exception as e:
        state["status"] = "failed"
        state["error"] = f"Failed to identify concept via Groq: {str(e)}"
        return state

    # 3) Step 2: Web Search Augmentation
    web_context = ""
    try:
        if search_query:
            print(f"Librarian searching web for: {search_query}")
            with DDGS() as ddgs:
                results = list(ddgs.text(search_query, max_results=3))
                for res in results:
                    web_context += f"- {res.get('title')}: {res.get('body')}\n"
    except Exception as e:
        print(f"Web search failed (ignoring): {str(e)}")
        web_context = "Web search failed. Rely on your internal knowledge."

    # 4) Step 3: Comprehensive Profile Generation
    synthesis_prompt = f"""You are a university mathematics professor. 
    You have been provided with an excerpt from a source document and some supplementary context from a web search.
    
    Your task: Create a Comprehensive Theorem Profile for the MAIN concept discussed.
    
    CRITICAL INSTRUCTION: Use your own vast internal mathematical knowledge. Do NOT just summarize the text. 
    If the document or web search skips or assumes knowledge of the rigorous formulas, YOU MUST provide them from your internal knowledge.
    
    Your output must be a rich, textbook-style explanation that includes:
    1. The rigorous mathematical definition/statement.
    2. All necessary variables clearly defined.
    3. The standard, accurate LaTeX formulas and equations.
    4. The standard proof outline or logical intuition behind it.
    5. A highly intuitive, real-world example to explain the concept to a beginner.
    
    Source Document Excerpt:
    ===
    {md_text}
    ===
    
    Supplementary Web Search Context:
    ===
    {web_context}
    ===
    
    Write the Comprehensive Theorem Profile now in Markdown format:"""

    try:
        profile_response = client.chat.completions.create(
            model=GROQ_MODEL,
            messages=[{"role": "user", "content": synthesis_prompt}],
            temperature=0.2,
            max_tokens=4000,
        )
        theorem_profile = (profile_response.choices[0].message.content or "").strip()
    except Exception as e:
        state["status"] = "failed"
        state["error"] = f"Failed to generate comprehensive profile via Groq: {str(e)}"
        return state

    if not theorem_profile:
        state["status"] = "failed"
        state["error"] = "Failed to generate theorem profile (empty output)"
        return state

    # 5) Package as a single comprehensive "theorem" for the screenwriter
    state["extracted_theorems"] = [
        {
            "title": "Comprehensive Concept Profile",
            "body": theorem_profile,
            "axioms": [],
            "example": "",
        }
    ]
    
    state["status"] = "scripting"
    return state
