import click
import pyperclip
import pydantic
from google import genai
from dotenv import load_dotenv
import os
import json
import docx
from datetime import datetime
from copy import deepcopy
from docx2pdf import convert

load_dotenv()

class CoverLetter(pydantic.BaseModel):
    job_title: str
    company_name: str
    paragraphs: list[str]

@click.command()
# Required argument for resume file
@click.argument('resume', type=click.Path(exists=True))
@click.option('--clipboard', "-c", is_flag=True, help='Obtain the input from the clipboard')
@click.option('--file', "-f", type=click.Path(exists=True), help='Obtain the input from a file')
# Path to resume file is required for generating a cover letter.
@click.option('--output', "-o", type=click.Path(), help='Output file path')
def generate_cover_letter(resume, clipboard, file, output):
    """
    Generate a cover letter based on the input from the clipboard or a file.
    """
    if clipboard == (file is not None):
        click.echo("Please provide either --clipboard or --file option, not both.")
        return
    if clipboard:
        job_description = pyperclip.paste()
    else:
        with open(file, 'r') as f:
            job_description = f.read()
    with open(resume, 'r') as f:
        resume_content = f.read()

    prompt = f"""
        Using the given resume and job description, generate a cover letter.
        Make sure that the resume is tailored to the job description.
        Make sure to highlight the skills and experiences that are relevant to the job.
        Make sure to show the enthusiasm for the job and the company.
        Keep it professional and concise.
        Max word count is 400 words.
        Do not include any Salutation or closings, such as "Dear Hiring Manager" or "Sincerely". I just want the body of the cover letter.

        Resume:
        {resume_content}

        Job Description:
        {job_description}
    """
    client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))
    response = client.models.generate_content(
        model='gemini-2.0-flash',
        contents=prompt,
        config={
            'response_mime_type': 'application/json',
            'response_schema': CoverLetter,
        },
    )
    data = json.loads(response.text)
    create_cover_letter(data)

def create_cover_letter(data):
    """
    Create a cover letter based on the generated content.
    """
    document = docx.Document("Template.docx")

    document.paragraphs[7].runs[0].text = data['company_name']
    document.paragraphs[9].runs[0].text = datetime.now().strftime("%B %d, %Y")

    for i, paragraph in enumerate(data['paragraphs']):
        para_content = deepcopy(document.paragraphs[11]._element)
        document.paragraphs[12 + (2 * i)]._element.addnext(para_content)
        document.paragraphs[13 + (2 * i)].text = paragraph
        para_empty = deepcopy(document.paragraphs[12]._element)
        document.paragraphs[13 + (2 * i)]._element.addnext(para_empty)
    
    document.save("/Users/supradparashar/Documents/Suprad/Personal/Resume/July 2025/Cover Letter.docx")
    # convert("Cover Letter.docx", "/Users/supradparashar/Documents/Suprad/Personal/Resume/April 2025/Cover Letter.pdf")


if __name__ == "__main__":
    generate_cover_letter()