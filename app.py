
import os
import json
from flask import Flask, jsonify, render_template, request
from pymongo import MongoClient
from pymongo.errors import PyMongoError
from dotenv import load_dotenv

load_dotenv()

app = Flask(__name__)

# MongoDB Atlas connection
MONGO_URI = os.getenv("MONGO_URI")
DB_NAME = os.getenv("DB_NAME", "TodoDB")

client = None
todo_collection = None

if MONGO_URI:
    try:
        client = MongoClient(MONGO_URI, serverSelectionTimeoutMS=5000)
        client.admin.command("ping")
        db = client[DB_NAME]
        todo_collection = db["todo_items"]
        print("MongoDB connected successfully!")
    except PyMongoError as e:
        print("MongoDB connection error:", e)


@app.route("/")
def home():
    return render_template("index.html")


@app.route("/api")
def api():
    with open("data.json", "r") as file:
        data = json.load(file)

    return jsonify(data)


@app.route("/submittodoitem", methods=["POST"])
def submit_todo_item():

    if todo_collection is None:
        return jsonify({
            "success": False,
            "message": "MongoDB is not connected"
        }), 503

    data = request.get_json(silent=True)

    if not data:
        return jsonify({
            "success": False,
            "message": "JSON data is required"
        }), 400

    item_name = data.get("itemName")
    item_description = data.get("itemDescription")

    if not item_name or not item_description:
        return jsonify({
            "success": False,
            "message": "Item Name and Item Description are required"
        }), 400

    todo_item = {
        "itemName": item_name,
        "itemDescription": item_description
    }

    try:
        result = todo_collection.insert_one(todo_item)

        return jsonify({
            "success": True,
            "message": "To-Do item saved successfully",
            "inserted_id": str(result.inserted_id)
        }), 201

    except PyMongoError as e:
        return jsonify({
            "success": False,
            "message": "Database error",
            "error": str(e)
        }), 500


if __name__ == "__main__":
    app.run(debug=True)
