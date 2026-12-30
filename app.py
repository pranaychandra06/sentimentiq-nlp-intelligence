
from flask import (
    Flask,
    render_template,
    request,
    jsonify,
    send_file
)

import io
import csv
import pandas as pd

from sentiment_engine import analyze_sentiment

from database import (
    init_db,
    save_analysis,
    get_history,
    get_statistics,
    clear_history
)

app = Flask(__name__)

app.config["MAX_CONTENT_LENGTH"] = 5 * 1024 * 1024

init_db()


@app.route("/")
def home():

    return render_template("index.html")


@app.route("/api/health")
def health():

    return jsonify({
        "status": "online",
        "application": "SentimentIQ",
        "version": "1.0.0"
    })


@app.route("/api/analyze", methods=["POST"])
def analyze():

    data = request.get_json(silent=True)

    if not isinstance(data, dict):

        return jsonify({
            "error": "Invalid JSON request."
        }), 400

    text = data.get("text", "")

    if not isinstance(text, str) or not text.strip():

        return jsonify({
            "error": "Please enter valid text."
        }), 400

    if len(text) > 10000:

        return jsonify({
            "error": "Maximum 10,000 characters allowed."
        }), 400

    result = analyze_sentiment(text)

    result["id"] = save_analysis(result)

    return jsonify(result)


@app.route("/api/bulk", methods=["POST"])
def bulk_analysis():

    if "file" not in request.files:

        return jsonify({
            "error": "Please upload a CSV file."
        }), 400

    file = request.files["file"]

    if not file.filename.lower().endswith(".csv"):

        return jsonify({
            "error": "Only CSV files are supported."
        }), 400

    try:

        df = pd.read_csv(file)

    except Exception:

        return jsonify({
            "error": "Unable to read CSV file."
        }), 400

    df.columns = df.columns.str.strip().str.lower()

    if "text" not in df.columns:

        return jsonify({
            "error": "CSV must contain a column named text."
        }), 400

    if len(df) > 1000:

        return jsonify({
            "error": "Maximum 1,000 rows allowed."
        }), 400

    results = []

    for text in df["text"].dropna():

        text = str(text).strip()

        if not text or len(text) > 10000:
            continue

        result = analyze_sentiment(text)

        result["id"] = save_analysis(result)

        results.append(result)

    if not results:

        return jsonify({
            "error": "No valid text records found."
        }), 400

    return jsonify({
        "total": len(results),
        "positive": sum(
            r["sentiment"] == "Positive" for r in results
        ),
        "negative": sum(
            r["sentiment"] == "Negative" for r in results
        ),
        "neutral": sum(
            r["sentiment"] == "Neutral" for r in results
        ),
        "results": results
    })


@app.route("/api/history")
def history():

    return jsonify(get_history())


@app.route("/api/statistics")
def statistics():

    return jsonify(get_statistics())


@app.route("/api/history", methods=["DELETE"])
def delete_history():

    clear_history()

    return jsonify({
        "message": "History cleared successfully."
    })


@app.route("/api/export")
def export():

    records = get_history()

    if not records:

        return jsonify({
            "error": "No analysis records available."
        }), 400

    output = io.StringIO()

    writer = csv.DictWriter(
        output,
        fieldnames=list(records[0].keys())
    )

    writer.writeheader()

    for record in records:

        safe_record = record.copy()

        for key, value in safe_record.items():

            if isinstance(value, str):

                if value.lstrip().startswith(
                    ("=", "+", "-", "@")
                ):

                    safe_record[key] = "'" + value

        writer.writerow(safe_record)

    buffer = io.BytesIO(
        output.getvalue().encode("utf-8-sig")
    )

    return send_file(
        buffer,
        mimetype="text/csv",
        as_attachment=True,
        download_name="sentimentiq_report.csv"
    )


@app.errorhandler(413)
def file_too_large(error):

    return jsonify({
        "error": "Maximum upload size is 5 MB."
    }), 413


if __name__ == "__main__":

    app.run(
        host="127.0.0.1",
        port=5000,
        debug=False
    )
