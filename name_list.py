import pandas as pd
import numpy as np
import re
from reportlab.lib.pagesizes import landscape, A4
from reportlab.pdfgen import canvas
import unicodedata


def capture_atten(string):
    pattern1 = r"ATTN[ :]+(.*)"
    pattern2 = r"ATTN[: ]+(.*)"
    pattern3 = r"ATTN[ ]+(.*)"
    atten = string.replace("：", ":")
    atten = atten.replace("（", "(")
    atten = atten.replace("）", ")")
    match = re.findall(pattern1, atten, re.IGNORECASE)
    if len(match) == 0:
        match = re.findall(pattern2, atten, re.IGNORECASE)
    if len(match) == 0:
        match = re.findall(pattern3, atten, re.IGNORECASE)
    return match


def draw_multiline_text(canvas, text, page_width, page_height):
    line_spacing = 22
    font_name = "Helvetica"
    font_size = 20
    # Split text into lines
    # Calculate total height of the text block
    total_text_height = len(text) * line_spacing
    # Starting y-coordinate (center vertically)
    canvas.setFont("Helvetica", font_size)
    start_y = (page_height + total_text_height) / 2 - line_spacing
    for i, line in enumerate(text):
        # Calculate the width of the current line
        text_width = canvas.stringWidth(line, font_name, font_size)
        # Center horizontally
        text_x = (page_width - text_width) / 2
        # Draw the line
        text_y = start_y - i * line_spacing

        canvas.drawString(text_x, text_y, line)


data = pd.read_excel("name_list.xlsx", sheet_name="Sheet1", header=None, usecols="B")
data = data[1]

for i, string in enumerate(data):
    if pd.isna(string):
        continue
    if not string.strip():
        data.loc[i] = np.nan
    else:
        string = string.strip()
        string = re.sub(r"\s{2,}", " ", string)
        data.loc[i] = string.replace("\n", "")

data.dropna(inplace=True)
data.reset_index(inplace=True, drop=True)

pdf_file = "output/address.pdf"
c = canvas.Canvas(pdf_file, pagesize=landscape(A4))
page_width, page_height = landscape(A4)
address_list = None
name_list = []
names = []
start_idx = 0
name_list_idx = 0

for i, string in enumerate(data):
    match = capture_atten(string)
    if len(match) == 0:
        if len(names) > 0 and address_list is not None:
            for name in names:
                new_name = re.sub(r"\(.*?\)", "", name)
                new_name = new_name.strip()
                name_list.append(new_name)
                normalized_text = []
                for line, address in enumerate(address_list):
                    normalized_text.append(unicodedata.normalize("NFKD", address.strip()))
                normalized_text.append(unicodedata.normalize("NFKD", f"ATTN: {name.strip()}"))
                draw_multiline_text(c, normalized_text, page_width, page_height)
                name_list_idx += 1
                c.setFont("Helvetica", 12)
                c.drawString(page_width - 50, 50, f"{name_list_idx}")
                c.showPage()
            start_idx = i
            address_list = None
            names = []
        continue
    elif address_list is None:
        address_list = data.loc[start_idx : i - 1]
        names += match[0].split("/")
    else:
        names += match[0].split("/")

c.save()
pd.Series(name_list).to_csv("extracted_name.csv")
