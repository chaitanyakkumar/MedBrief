import os
import re
import json
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
import xml.etree.ElementTree as ET
from collections import Counter
from tqdm import tqdm

data_dir = "data/ecgen-radiology"   # folder containing XML files

def parse_xml_report(filepath):
    """Extract Findings and Impression sections from IU XML."""
    try:
        tree = ET.parse(filepath)
        root = tree.getroot()

        findings, impression = "", ""

        for elem in root.iter("AbstractText"):
            label = elem.attrib.get("Label", "").lower()
            text = elem.text.strip() if elem.text else ""

            if "finding" in label:
                findings += text + " "
            elif "impression" in label:
                impression += text + " "

        findings, impression = findings.strip(), impression.strip()
        return findings, impression
    except:
        return "", ""
    
records = []
print("Parsing XML files...")
for file in tqdm(os.listdir(data_dir)):
    if file.endswith(".xml"):
        path = os.path.join(data_dir, file)
        findings, impression = parse_xml_report(path)
        if findings and impression:
            records.append({
                "file": file,
                "findings": findings,
                "impression": impression
            })

df = pd.DataFrame(records)
print(f"\nTotal valid reports: {len(df)}")

def clean_text(text):
    """Normalize spacing, punctuation, and remove weird characters."""
    text = text.lower()

    # remove weird unicode
    text = re.sub(r"[^\x00-\x7F]+", " ", text)

    # replace multiple spaces
    text = re.sub(r"\s+", " ", text)

    # remove stray punctuation spacing: " .", " ,"
    text = re.sub(r"\s+([.,!?;:])", r"\1", text)

    # trim spaces
    return text.strip()

df["findings"] = df["findings"].apply(clean_text)
df["impression"] = df["impression"].apply(clean_text)

jsonl_path = "iu_openi_cleaned.jsonl"

with open(jsonl_path, "w", encoding="utf-8") as f:
    for _, row in df.iterrows():
        record = {
            "findings": row["findings"],
            "impression": row["impression"]
        }
        f.write(json.dumps(record) + "\n")

print("parsed the IU dataset")
