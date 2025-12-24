import os
from langchain_groq import ChatGroq
from langchain_core.prompts import PromptTemplate
from langchain_core.output_parsers import JsonOutputParser
from langchain_core.exceptions import OutputParserException
from dotenv import load_dotenv

load_dotenv()


class Chain:
    def __init__(self):
        """Initialize LLM connection with Groq API"""
        self.llm = ChatGroq(
            temperature=0,
            groq_api_key=os.getenv("GROQ_API_KEY"),
            model_name="llama-3.1-8b-instant"
        )

    def extract_jobs(self, cleaned_text: str):
        """Extract job postings from scraped text and return JSON list."""

        # 🔹 Safety: avoid "context too big" errors
        max_length = 4000
        if len(cleaned_text) > max_length:
            cleaned_text = cleaned_text[:max_length]

        prompt_extract = PromptTemplate.from_template(
            """
            ### SCRAPED TEXT FROM WEBSITE:
            {page_data}

            ### INSTRUCTION:
            The scraped text is from the career's page of a website.
            Extract job postings and return them in JSON format with the following keys:
            - role
            - experience
            - skills
            - description

            Only return valid JSON. No extra text.
            ### VALID JSON (NO PREAMBLE):
            """
        )

        chain_extract = prompt_extract | self.llm
        res = chain_extract.invoke({"page_data": cleaned_text})

        try:
            json_parser = JsonOutputParser()
            parsed = json_parser.parse(res.content)
        except OutputParserException as e:
            print("❌ Parsing Error:", str(e))
            raise OutputParserException("Context too big. Unable to parse jobs.")

        # Always return a list
        return parsed if isinstance(parsed, list) else [parsed]

    def write_mail(self, job, links):
        """Generate cold email for a job using AtliQ portfolio."""

        # 🔹 Limit portfolio links to top 2
        selected_links = []
        if isinstance(links, list):
            for l in links:
                if isinstance(l, str):
                    selected_links.append(l)
                elif isinstance(l, dict) and "links" in l:
                    selected_links.append(l["links"])
        selected_links = selected_links[:2]

        # 🔹 Prepare job description
        if isinstance(job, dict):
            job_text = (
                f"Role: {job.get('role', '')}\n"
                f"Experience: {job.get('experience', '')}\n"
                f"Skills: {', '.join(job.get('skills', []))}\n"
                f"Description: {job.get('description', '')}"
            )
        else:
            job_text = str(job)

        prompt_email = PromptTemplate.from_template(
            """
            ### JOB DESCRIPTION:
            {job_description}

            ### INSTRUCTION:
            You are Mohan, a Business Development Executive at AtliQ. 
            AtliQ is an AI & Software Consulting company dedicated to integrating 
            business processes through automation and AI solutions. 
            We have empowered enterprises with tailored solutions, fostering scalability, 
            process optimization, cost reduction, and improved efficiency. 

            Write a professional cold email to the client about the above job. 
            Mention AtliQ's capability in fulfilling their needs. 
            Also include the most relevant items from the following portfolio links: {link_list}

            Remember: You are Mohan, BDE at AtliQ. 
            Do not include any preamble or explanation. 
            ### EMAIL (NO PREAMBLE):
            """
        )

        chain_email = prompt_email | self.llm
        res = chain_email.invoke(
            {
                "job_description": job_text,
                "link_list": ", ".join(selected_links) if selected_links else "No portfolio links available"
            }
        )
        return res.content


if __name__ == "__main__":
    # Debug check
    print("Groq API Key Loaded:", os.getenv("GROQ_API_KEY") is not None)
