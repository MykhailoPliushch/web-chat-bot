import pandas as pd
import docx
import io
from pdfminer.high_level import extract_text

async def parse_file(file):
    filename = file.filename
    content = await file.read()

    if filename.endswith(".pdf"):
        text = extract_text(io.BytesIO(content))
    elif filename.endswith(".docx"):
        doc = docx.Document(io.BytesIO(content))
        text = "\n".join([p.text for p in doc.paragraphs])
    elif filename.endswith(".csv"):
        df = pd.read_csv(io.BytesIO(content))
        text = df.to_string()
    else:
        text = content.decode("utf-8")

    return [chunk.strip() for chunk in text.split("\n\n") if chunk.strip()]