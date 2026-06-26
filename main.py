from PIL import Image, ImageDraw, ImageFont
import pandas as pd
import numpy as np
import random


def figure_to_draw():
    image = Image.open("postcard.png")
    w, h = image.size
    image = image.resize((w // 2, h // 2), Image.LANCZOS)
    return image


def add_receiver_name(image, name, i):
    draw = ImageDraw.Draw(image)
    font = ImageFont.truetype("KingsmanDemo-1GVgg.ttf", 60)
    draw.text((70, 100), "Dear:", font=font, fill="black")
    font = ImageFont.truetype("KingsmanDemo-1GVgg.ttf", 80)
    draw.text((200, 90), name, font=font, fill="black")

    font = ImageFont.truetype("Times New Roman.ttf", 35)
    try:
        draw.text((1680, 1170), f"{int(i)}", font=font, fill="grey")
    except:
        draw.text((1680, 1170), f"{i}", font=font, fill="grey")


def add_sender_name(image):
    offset = 220
    draw = ImageDraw.Draw(image)
    font = ImageFont.truetype("Times New Roman.ttf", 30)
    string = "From Sui San, May Yee &"
    offset_y = -50
    draw.text((140 + offset, 850 + offset_y), string, font=font, fill="black")
    string = "Kenanga Institutional Sales Team"
    draw.text((180 + offset, 900+offset_y), string, font=font, fill="black")


def add_quote_name(image, quotes):
    font_size = 28
    draw = ImageDraw.Draw(image)
    font = ImageFont.truetype("HanyiSentyPagoda Regular/HanyiSentyPagoda Regular.ttf", font_size)
    color = (160, 107, 15)
    for i, text in enumerate(quotes):
        string = "" if text is np.nan else f"{text}"
        draw.text((1000, 970 + i * font_size * 1.1), string, font=font, fill=color)


def add_cny(image):
    draw = ImageDraw.Draw(image)
    offset = 100
    font = ImageFont.truetype("ShortBaby-Mg2w.ttf", 80)
    string = "Happy Chinese"
    color = (255, 50, 255)
    draw.text((100 + offset, 300), string, font=font, fill=color)
    string = "New Year"
    draw.text((180 + offset, 400), string, font=font, fill=color)

    font = ImageFont.truetype("ShortBaby-Mg2w.ttf", 50)
    string = "Wishing you prosperity"
    draw.text((100 + offset, 500), string, font=font, fill="black")
    string = "and happiness"
    draw.text((180 + offset, 560), string, font=font, fill="black")

    font = ImageFont.truetype("HanyiSentyPagoda Regular/HanyiSentyPagoda Regular.ttf", 45)
    string = "祝福平安吉祥健康喜乐"
    draw.text((120 + offset, 650), string, font=font, fill="red")


def save_image(image, name):
    image.save(f"{name}.jpg")


def read_quotes():
    excel = pd.read_excel("quotes.xlsx", header=None)
    excel = excel.values
    quote_list = []
    for col in range(1):
        quote_list.append(excel[:, col])
    quote_list = np.concatenate(quote_list)
    quote_8row = []
    for i in range(0, len(quote_list), 8):
        quote_8row.append(quote_list[i : i + 8])
    return quote_8row


quote_list = read_quotes()

name_list = pd.read_csv("extracted_name.csv", index_col=[0])["0"]
a4_width, a4_height = 2480, 3508  # 300 DPI
half_width = int(a4_width / 2)
half_height = int(a4_height / 2)
positions = [(0, 0), (half_height, 0), (0, half_width), (half_height, half_width)]

a4_counter = 0
counter = 0
for i, name in enumerate(name_list):
    if counter == 0:
        a4_canvas = Image.new("RGB", (a4_height, a4_width), "white")
    image = figure_to_draw()
    add_receiver_name(image, f"{name}", i + 1)
    add_sender_name(image)
    add_cny(image)
    add_quote_name(image, random.choice(quote_list))
    a4_canvas.paste(image, positions[counter])

    if counter == 3 or i == len(name_list) - 1:
        counter = 0
        a4_counter += 1
        save_image(a4_canvas, f"output/output_{a4_counter}")
    else:
        counter += 1

a4_canvas = Image.new("RGB", (a4_height, a4_width), "white")
for i in range(4):
    image = figure_to_draw()
    add_receiver_name(image, f"", "")
    add_cny(image)
    add_quote_name(image, random.choice(quote_list))
    a4_canvas.paste(image, positions[i])
a4_counter += 1
save_image(a4_canvas, f"output/output_{a4_counter}")
