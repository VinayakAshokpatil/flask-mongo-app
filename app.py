from flask import Flask, render_template, request, redirect, url_for
import pymongo
from datetime import datetime
from dotenv import load_dotenv
import os

load_dotenv()

MONGO_URI = os.getenv("MONGO_URI")

# Keep the same client setup (you can change to lazy connect if you prefer)
client = pymongo.MongoClient(MONGO_URI)
db = client.test
collection = db['flask-tutorial']

app = Flask(__name__)

@app.route("/", methods=["GET"])
def home():
    # Render the form, no error by default, empty form_data
    day_of_week = datetime.today().strftime('%A')
    current_time = datetime.now().strftime('%H:%M:%S')
    return render_template(
        "index.html",
        day_of_week=day_of_week,
        current_time=current_time,
        error=None,
        form_data={}
    )

@app.route("/submit", methods=["POST"])
def submit():
    # read form values
    form_data = request.form.to_dict()

    # Basic validation: require name (adjust rules as needed)
    if not form_data.get("name"):
        day_of_week = datetime.today().strftime('%A')
        current_time = datetime.now().strftime('%H:%M:%S')
        return render_template(
            "index.html",
            day_of_week=day_of_week,
            current_time=current_time,
            error="Name is required.",
            form_data=form_data
        ), 400

    try:
        # Insert into MongoDB
        # For security, avoid storing raw password in plaintext in production.
        collection.insert_one(form_data)

        # On success redirect to a success page
        return redirect(url_for("success"))

    except Exception as e:
        # Log full exception server-side for debugging (not shown to user)
        app.logger.exception("Failed to insert document into MongoDB")

        # Show friendly error and preserve form values (except password if you prefer)
        day_of_week = datetime.today().strftime('%A')
        current_time = datetime.now().strftime('%H:%M:%S')
        return render_template(
            "index.html",
            day_of_week=day_of_week,
            current_time=current_time,
            error="Failed to submit data — please try again.",
            form_data=form_data
        ), 500

@app.route("/success", methods=["GET"])
def success():
    # Simple success page
    return render_template("success.html")

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)
