
from flask import Flask, jsonify, render_template, request, redirect, url_for
from pymongo import MongoClient
from dotenv import load_dotenv
import json
import os

app = Flask(__name__)

load_dotenv()

MONGO_URI = os.getenv("MONGO_URI")

client = MongoClient(
    MONGO_URI,
    serverSelectionTimeoutMS=5000
)

db = client["StudentDB"]
collection = db["students"]

@app.route('/api')
def api():

    try:
        with open("data.json", "r") as file:
            data = json.load(file)

        return jsonify(data)

    except Exception:
        return jsonify({"error": "Unable to read JSON file"}), 500

@app.route('/', methods=['GET', 'POST'])
def home():

    if request.method == 'POST':

        name = request.form.get('name', '').strip()
        email = request.form.get('email', '').strip()
        course = request.form.get('course', '').strip()

        if not name or not email or not course:
            return render_template(
                'index.html',
                error="Please fill in all fields."
            )

        try:
            student = {
                "name": name,
                "email": email,
                "course": course
            }

            collection.insert_one(student)

            return redirect(url_for('success'))

        except Exception:

            return render_template(
                'index.html',
                error="Database connection or submission failed. Please try again."
            ), 500

    return render_template('index.html')

@app.route('/submittodoitem', methods=['POST'])
def submit_todo_item():


    data = request.get_json(silent=True) or request.form

    item_name = data.get('itemName', '').strip()
    item_description = data.get('itemDescription', '').strip()

    if not item_name or not item_description:
        return jsonify({
            "error": "Item Name and Item Description are required"
        }), 400

    try:
        todo_item = {
            "itemName": item_name,
            "itemDescription": item_description
        }

        result = db["todo_items"].insert_one(todo_item)

        return jsonify({
            "message": "To-Do item submitted successfully",
            "itemId": str(result.inserted_id)
        }), 201

    except Exception as e:
        app.logger.exception("To-Do submission failed")

        return jsonify({
            "error": "Unable to save To-Do item"
        }), 500


@app.route('/success')
def success():
    return render_template('success.html')


if __name__ == '__main__':
    app.run(debug=True)
