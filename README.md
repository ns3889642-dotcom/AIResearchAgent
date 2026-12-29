AI Research Agent

An AI-powered research assistant built using Python, LangGraph, Gemini, Tavily and Streamlit.

Features

- AI-powered research planning
- Generates three research questions for a given topic
- Searches the web using Tavily
- AI-assisted source relevance review
- Generates a structured research report
- Downloads research reports as PDF

Tech Stack

- Python
- Streamlit
- LangGraph
- Google Gemini
- Tavily Search API
- ReportLab

Project Structure

AIResearchAgent/
├── app.py
├── report_generator.py
├── requirements.txt
├── README.md
├── modules/
│   └── research_agent.py
└── .gitignore

Installation

Install the required dependencies:

pip install -r requirements.txt

Environment Variables

Create a ".env" file in the project root:

GEMINI_API_KEY=AQ.Ab8RN6L4aTlZTcjIX7aiUGFFsce1E6_9YjEUsZCXDJDhryhq1w_
TAVILY_API_KEY=tvly-2PNYiW-Ig54ovO76loxmmfDgfrUD0S8tN0bsDQIDi5UvuH1z4

Run the Application

streamlit run app.py

Note

Never upload your ".env" file or API keys to GitHub.

Author

Neha Sharma