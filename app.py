from flask import Flask, render_template, request

app = Flask(__name__)

@app.route("/")
def home():
    return render_template("index.html")

@app.route("/analyze", methods=["POST"])
def analyze():
    url = request.form["url"]

    # Example result
    result = {
        "score": 85,
        "error": None,
        "message": "Website is Safe"
    }

    return render_template("result.html", data=result)

if __name__ == "__main__":
    app.run(debug=True)
