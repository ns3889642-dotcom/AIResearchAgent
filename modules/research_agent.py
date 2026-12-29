import os
import re
from pathlib import Path
from typing import TypedDict

from dotenv import load_dotenv
from tavily import TavilyClient
from langchain_google_genai import ChatGoogleGenerativeAI
from langgraph.graph import StateGraph, START, END


# 1. Load API keys
BASE_DIR = Path(__file__).resolve().parents[1]
load_dotenv(BASE_DIR / ".env", override=True)

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
TAVILY_API_KEY = os.getenv("TAVILY_API_KEY")

if not GEMINI_API_KEY:
    raise ValueError("Gemini API key missing. Check your .env file.")

if not TAVILY_API_KEY:
    raise ValueError("Tavily API key missing. Check your .env file.")


# 2. Initialize Gemini AI
llm = ChatGoogleGenerativeAI(
    model="gemini-3.5-flash-lite",
    google_api_key=GEMINI_API_KEY,
    temperature=0.3
)


# 3. Initialize Tavily
tavily = TavilyClient(api_key=TAVILY_API_KEY)


# 4. Clean AI response
def extract_text(content):

    if isinstance(content, str):
        text = content

    elif isinstance(content, list):

        parts = []

        for item in content:

            if isinstance(item, dict):

                if item.get("type") == "text":
                    parts.append(item.get("text", ""))

            elif isinstance(item, str):
                parts.append(item)

        text = "\n".join(parts)

    else:
        text = str(content)

    # Convert escaped newlines into actual line breaks
    text = text.replace("\\n", "\n")
    text = text.replace("\\t", "    ")

    return text.strip()


# 5. Research State
class ResearchState(TypedDict):
    topic: str
    research_tasks: list[str]
    search_results: str
    source_review: str
    report: str


# 6. Research Planning Agent
def plan_research(state: ResearchState):

    prompt = f"""
You are an expert research planning agent.

Research topic: {state['topic']}

Create exactly 3 different research questions.

Rules:
- Each question must cover a different aspect.
- Keep questions clear and specific.
- Return only 3 numbered questions.
- Do not add an introduction.
"""

    response = llm.invoke(prompt)
    content = extract_text(response.content)

    tasks = []

    for line in content.splitlines():

        match = re.match(
            r"^\s*(?:\d+[.)]|[-*])\s+(.+)$",
            line
        )

        if match:
            task = match.group(1).strip()

            if task:
                tasks.append(task)

    if len(tasks) < 3:

        tasks = [
            f"What is {state['topic']} and its background?",
            f"What are the benefits and challenges of {state['topic']}?",
            f"What is the future scope of {state['topic']}?"
        ]

    return {
        "research_tasks": tasks[:3]
    }


# 7. Web Search Agent
def search_web(state: ResearchState):

    all_information = ""

    for task in state["research_tasks"]:

        results = tavily.search(
            query=task,
            max_results=3,
            search_depth="basic"
        )

        all_information += (
            f"\n\nRESEARCH QUESTION: {task}\n"
        )

        for result in results.get("results", []):

            all_information += (
                f"\nTitle: {result.get('title', 'No title')}\n"
                f"Content: {result.get('content', 'No content')}\n"
                f"URL: {result.get('url', 'No URL')}\n"
            )

    if not all_information.strip():
        raise ValueError("No research results found.")

    return {
        "search_results": all_information
    }


# 8. Source Verification Agent
def verify_sources(state: ResearchState):

    prompt = f"""
You are an AI Source Verification Agent.

Research topic:
{state['topic']}

Research evidence:
{state['search_results']}

Review the supplied sources.

For each source:
1. Identify its title and URL.
2. Check whether its content is relevant.
3. Identify what information it supports.
4. Flag weak or unclear evidence.
5. Mention verification limitations.

Use these headings:

- Relevant Sources
- Evidence Supported
- Weak or Unclear Sources
- Verification Limitations
- Overall Source Assessment

Important:
- Use only supplied search results.
- Do not invent source details.
- Do not claim that a website is authentic
  unless the evidence establishes this.
- A search result does not prove factual accuracy.
"""

    response = llm.invoke(prompt)
    review = extract_text(response.content)

    return {
        "source_review": review
    }


# 9. Research Analysis Agent
def analyse_research(state: ResearchState):

    prompt = f"""
You are an expert AI research analyst.

Research topic:
{state['topic']}

Research questions:
{state['research_tasks']}

Web search evidence:
{state['search_results']}

Source verification review:
{state['source_review']}

Create a detailed research report containing:

1. Introduction
2. Research Objectives
3. Key Findings
4. Advantages
5. Challenges
6. Future Scope
7. Source Verification Summary
8. Conclusion
9. Sources

Instructions:
- Use the supplied search evidence.
- Give priority to relevant and supported evidence.
- Do not invent facts or statistics.
- Do not present uncertain claims as facts.
- Include source URLs.
- Mention verification limitations.
- Write in simple professional English.
- Use clear headings and bullet points.
- Do not include technical API metadata.
"""

    response = llm.invoke(prompt)
    report = extract_text(response.content)

    return {
        "report": report
    }


# 10. Build LangGraph Workflow
workflow = StateGraph(ResearchState)

workflow.add_node("planning", plan_research)
workflow.add_node("search", search_web)
workflow.add_node("verification", verify_sources)
workflow.add_node("analysis", analyse_research)

workflow.add_edge(START, "planning")
workflow.add_edge("planning", "search")
workflow.add_edge("search", "verification")
workflow.add_edge("verification", "analysis")
workflow.add_edge("analysis", END)

research_agent = workflow.compile()


# 11. Run Research Agent
def run_research(topic: str):

    topic = topic.strip()

    if not topic:
        raise ValueError("Please enter a research topic.")

    result = research_agent.invoke({

        "topic": topic,
        "research_tasks": [],
        "search_results": "",
        "source_review": "",
        "report": ""

    })

    return {
        "research_tasks": result.get("research_tasks", []),
        "source_review": result.get("source_review", ""),
        "report": result["report"]
    }