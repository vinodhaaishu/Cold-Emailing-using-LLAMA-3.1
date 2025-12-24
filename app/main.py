import streamlit as st
from langchain_community.document_loaders import WebBaseLoader

from chains import Chain
from portfolio import Portfolio
from utils import clean_text


def create_streamlit_app(llm, portfolio, clean_text):
    st.title("📧 Cold Mail Generator")

    # Default job link (Nike example, can be changed)
    url_input = st.text_input("Enter a URL:", value="https://jobs.nike.com/job/R-33460")
    submit_button = st.button("Submit")

    if submit_button:
        try:
            # Load and clean text from the job posting page
            loader = WebBaseLoader([url_input])
            raw_content = loader.load().pop().page_content
            data = clean_text(raw_content)

            # Load portfolio into vector DB
            portfolio.load_portfolio()

            # Extract jobs
            jobs = llm.extract_jobs(data)

            if not jobs:
                st.warning("No jobs could be extracted from this page. Try another link.")
                return

            # Loop over all jobs and generate emails
            for idx, job in enumerate(jobs, start=1):
                st.subheader(f"✉️ Cold Email for Job #{idx}")

                skills = job.get("skills", [])
                if not skills or not isinstance(skills, list):
                    skills = ["software engineering"]

                # Query portfolio links
                links = portfolio.query_links(skills)

                # Generate email
                email = llm.write_mail(job, links)

                # Display email
                st.code(email, language="markdown")

        except Exception as e:
            st.error(f"An Error Occurred: {e}")


if __name__ == "__main__":
    chain = Chain()
    portfolio = Portfolio()
    st.set_page_config(layout="wide", page_title="Cold Email Generator", page_icon="📧")
    create_streamlit_app(chain, portfolio, clean_text)
