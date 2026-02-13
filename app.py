import os
import cv2
import numpy as np
from flask import Flask, render_template, request, redirect, url_for
from dotenv import load_dotenv
from groq import Groq

load_dotenv()

app = Flask(__name__)

UPLOAD_FOLDER = "uploads"
ALLOWED_EXTENSIONS = {"png", "jpg", "jpeg", "webp"}

app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER
app.config["MAX_CONTENT_LENGTH"] = 10 * 1024 * 1024

if not os.path.exists(UPLOAD_FOLDER):
    os.makedirs(UPLOAD_FOLDER)

client = Groq(api_key=os.getenv("GROQ_API_KEY"))


# ---------- Helper Functions ----------

def allowed_file(filename):
    return "." in filename and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS


def detect_skin_tone(image_path):
    img = cv2.imread(image_path)
    img = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)

    avg = img.mean(axis=0).mean(axis=0)
    r, g, b = avg

    brightness = (0.299 * r + 0.587 * g + 0.114 * b)

    if brightness > 180:
        tone = "Fair"
    elif brightness > 140:
        tone = "Medium"
    elif brightness > 100:
        tone = "Olive"
    else:
        tone = "Deep"

    return tone, int(r), int(g), int(b)


def get_ai_recommendation(gender, tone):
    prompt = f"""
Provide fashion recommendations for a {gender} with {tone} skin tone.

Format exactly like this:

DRESS CODE:
- Formal
- Casual
- Party

OUTFIT:
- ...

DETAILS:
- ...

HAIRSTYLE:
- ...

ACCESSORIES:
- ...

PALETTE:
- ...

WHY IT WORKS:
- ...
"""

    response = client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        messages=[{"role": "user", "content": prompt}],
        max_tokens=800,
        temperature=0.7
    )

    return response.choices[0].message.content


# ---------- Routes ----------

@app.route("/")
def index():
    return render_template("index.html")


@app.route("/upload")
def upload():
    return render_template("upload.html")


@app.route("/analyze", methods=["POST"])
def analyze():
    file = request.files["photo"]
    gender = request.form.get("gender")

    if file and allowed_file(file.filename):

        filepath = os.path.join(app.config["UPLOAD_FOLDER"], file.filename)
        file.save(filepath)

        tone, r, g, b = detect_skin_tone(filepath)
        recommendation = get_ai_recommendation(gender, tone)

        return render_template(
            "result.html",
            tone=tone,
            r=r,
            g=g,
            b=b,
            recommendation=recommendation
        )

    return redirect(url_for("upload"))


@app.route("/shopping")
def shopping():
    return render_template("shopping.html")


if __name__ == "__main__":
    app.run(debug=True)
