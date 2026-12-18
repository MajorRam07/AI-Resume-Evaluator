import os
from pathlib import Path
from dotenv import load_dotenv
from groq import Groq
from pydantic import BaseModel
import json
from pypdf import PdfReader
from docx import Document
from pypdf import PdfReader
from docx import Document


load_dotenv()
my_api_key=os.getenv("GROQ_API_KEY")

if not my_api_key:
    raise ValueError("Api key nhi hai baklol ")
client = Groq(api_key=my_api_key)
model= "openai/gpt-oss-120b" 


from pydantic import BaseModel


def read_pdf(file_path: Path) -> str:
    reader = PdfReader(file_path)
    text = ""

    for page in reader.pages:
        text += page.extract_text() or ""

    return text


def read_docx(file_path: Path) -> str:
    document = Document(file_path)
    text = ""

    for paragraph in document.paragraphs:
        text += paragraph.text + "\n"

    for table in document.tables:
        for row in table.rows:
            for cell in row.cells:
                text += cell.text + " "

    return text


def read_resume(file_path: Path) -> str | None:
    if file_path.suffix.lower() == ".pdf":
        return read_pdf(file_path)

    elif file_path.suffix.lower() == ".docx":
        return read_docx(file_path)

    return None



class JobD(BaseModel):
    role: str
    required: list[str]
    preferred: list[str]
    minimum_experience: str | None = None
    education: list[str]
    responsibilities: list[str]


class Experience(BaseModel):
    company: str
    role: str
    duration: str
    description: str
    skills_used: list[str]


class Resume(BaseModel):
    name: str
    email: str
    phone: str
    location: str
    total_experience_years: float
    skills: list[str]
    experiences: list[Experience]
    projects: list[str]
    certifications: list[str]


job_description = """
We are looking for a Software Development Engineer.

Required qualifications:
- Bachelor's degree in Computer Science or related field.
- Knowledge of Python or Java.
- Understanding of Data Structures and Algorithms.

Preferred qualifications:
- Knowledge of Git and Docker.
- Experience with cloud technologies.

Responsibilities:
- Develop and maintain software applications.
- Write clean and efficient code.
- Collaborate with engineering teams.
"""

system_prompt = f"""
You are an expert HR assistant.

Your task is to analyze a job description and extract
structured information according to this schema:

{json.dumps(JobD.model_json_schema(), indent=2)}

Return only valid JSON matching this schema.
Do not return the schema itself.
Do not include additional fields.
Extract actual information from the job description.
Do not invent any information.

If minimum experience is not mentioned, set it to null.
If a list field has no relevant information, return an empty list.
"""

user_prompt = f"""
Analyze the following job description:

{job_description}
"""

messages = [
    {"role": "system", "content": system_prompt},
    {"role": "user", "content": user_prompt}
]

response = client.chat.completions.create(
    model=model,
    messages=messages,
    response_format={"type": "json_object"},
    reasoning_format="hidden"
)

raw_response = response.choices[0].message.content

job_data = json.loads(raw_response)
job = JobD.model_validate(job_data)

resume_path = Path("resumes/your_resume.pdf")
resume_text = read_resume(resume_path)

print(resume_text)
