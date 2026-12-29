import streamlit as st

from modules.research_agent import run_research
from report_generator import create_pdf_report

st.set_page_config(
    page_title="AI Research Agent",
    page_icon="🔬",
    layout="wide"
)

st.title("🔬 AI Research Agent")
st.write(
    "An AI-powered research assistant built with "
    "LangGraph, Gemini and Tavily."
)

st.divider()

topic = st.text_input(
    "Enter your research topic",
    placeholder="Example: Artificial Intelligence in Education"
)

if st.button("Start Research", type="primary"):

    if not topic.strip():
        st.warning("Please enter a research topic.")

    else:
        try:
            with st.spinner("AI Agent is planning and researching..."):
                result = run_research(topic)

            st.success("Research completed successfully!")

            st.subheader("📋 Research Plan")

            for i, task in enumerate(
                result["research_tasks"], start=1
            ):
                st.write(f"**{i}.** {task}")

            st.divider()

            st.subheader("📚 Research Report")
            st.markdown(result["report"])

            pdf_file = create_pdf_report(
                topic,
                result["research_tasks"],
                result["report"]
            )

            st.download_button(
                label="📥 Download PDF Report",
                data=pdf_file,
                file_name="AI_Research_Report.pdf",
                mime="application/pdf"
            )

        except Exception as e:
            st.error(f"Error: {e}")

st.divider()

st.caption(
    "Built with Python | LangGraph | Gemini | Tavily | ReportLab"
)