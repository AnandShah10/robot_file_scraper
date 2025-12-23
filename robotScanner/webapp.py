# webapp.py

from flask import Flask, request, render_template, redirect, send_file
import os
from robotXplorer import start_scan

app = Flask(__name__)

@app.route("/", methods=["GET", "POST"])
def index():
    if request.method == "POST":
        domain = request.form.get("domain")
        if not domain:
            return "No domain provided", 400
        start_scan(domain)  # reuse CLI logic
        return redirect("/results")

    return render_template("index.html")

@app.route("/results")
def results():
    return send_file("output/scan_results.csv", as_attachment=True)

if __name__ == "__main__":
    app.run(debug=True)
