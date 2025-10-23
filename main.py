import io
from pathlib import Path
import requests
import json
import pandas as pd
from prompts import translation, qa
from openpyxl import Workbook

# API function
def ollamaAPI():
    response = requests.post(
        "http://localhost:11434/api/chat",
        json={
            "model": "gemma3:12b",
            "messages": [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": text}
            ],
            "stream": False,
            "format": "json",
            "options": {
                "temperature": 0.3
            }
        }
    )
    return response

# Read a text file
filePath = input(r"Please paste the file path here: ").strip('"')
translation_path = Path(filePath.rsplit('.', 1)[0] + "_translated.xlsx")
translation_path.parent.mkdir(parents=True, exist_ok=True)
qa_path = Path(filePath.rsplit('.', 1)[0] + "_qa.xlsx")
qa_path.parent.mkdir(parents=True, exist_ok=True)

wb = Workbook()
ws = wb.active
ws.append(["Source Text", "Target Text"])

with open(filePath, "r", encoding='utf-8') as f:
    text = f.read()
    source_text = [p.strip() for p in text.split('\n\n') if p.strip()]

# Perform Translation
system_prompt = translation
translation_result = ollamaAPI().json()["message"]["content"]
# print(translation_result)

# Save translated text as str
for key, value in json.loads(translation_result).items():
    outcome = value

# Split translated text into segments
target_text = outcome.rsplit('\n\n')

# Save to Excel
for source_segment, target_segement in zip(source_text, target_text):
    ws.append([source_segment, target_segement])

wb.save(translation_path)

print("Translation finished.")

# Perform QA
system_prompt = qa
text = "\n\n".join(f"{x}\n{y}" for x, y in zip(source_text, target_text))
qa_result = ollamaAPI().json()["message"]["content"]
print(qa_result)

df = (
    pd.read_csv(io.StringIO(qa_result), sep="|", header=0, skipinitialspace=True)
      .dropna(how="all", axis=1)
      .apply(lambda s: s.str.strip())
)

# # Save QA file
df.to_excel(qa_path, index=False)

print("QA finished.")