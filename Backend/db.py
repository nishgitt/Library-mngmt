import os
import json
from pathlib import Path
from pymongo import MongoClient

# Build paths inside the project
BASE_DIR = Path(__file__).resolve().parent.parent
MOCK_FILE_PATH = BASE_DIR / 'mock_books.json'

DEFAULT_BOOKS = [
    {
        "book_id": 101,
        "title": "Python Programming",
        "author": "Guido Rossum",
        "category": "Programming",
        "price": 799,
        "quantity": 25,
        "publisher": "Tech Books"
    },
    {
        "book_id": 102,
        "title": "Learning Django",
        "author": "William Vincent",
        "category": "Web Development",
        "price": 950,
        "quantity": 15,
        "publisher": "Code Publications"
    },
    {
        "book_id": 103,
        "title": "MongoDB Basics",
        "author": "John Smith",
        "category": "Database",
        "price": 650,
        "quantity": 20,
        "publisher": "Database World"
    },
    {
        "book_id": 104,
        "title": "JavaScript Essentials",
        "author": "David Green",
        "category": "Programming",
        "price": 550,
        "quantity": 18,
        "publisher": "Web Tech"
    },
    {
        "book_id": 105,
        "title": "HTML & CSS Complete Guide",
        "author": "Sarah Johnson",
        "category": "Frontend",
        "price": 450,
        "quantity": 30,
        "publisher": "Frontend Academy"
    }
]

class MockCollection:
    """A mock PyMongo collection class that serializes book data to a local JSON file."""
    def __init__(self, filepath):
        self.filepath = filepath
        self._load_data()

    def _load_data(self):
        if not self.filepath.exists():
            self.data = [book.copy() for book in DEFAULT_BOOKS]
            self._save_data()
        else:
            try:
                with open(self.filepath, 'r') as f:
                    self.data = json.load(f)
            except Exception:
                self.data = []

    def _save_data(self):
        try:
            with open(self.filepath, 'w') as f:
                json.dump(self.data, f, indent=2)
        except Exception as e:
            print(f"Error saving mock database data: {e}")

    def find(self):
        self._load_data()
        return [item.copy() for item in self.data]

    def find_one(self, filter):
        self._load_data()
        target_id = filter.get("book_id")
        for item in self.data:
            if item["book_id"] == target_id:
                return item.copy()
        return None

    def insert_one(self, document):
        self._load_data()
        doc = document.copy()
        self.data.append(doc)
        self._save_data()
        
        class InsertOneResult:
            def __init__(self, inserted_id):
                self.inserted_id = inserted_id
        return InsertOneResult(doc.get("book_id"))

    def update_one(self, filter, update):
        self._load_data()
        target_id = filter.get("book_id")
        set_fields = update.get("$set", {})
        
        matched = 0
        for item in self.data:
            if item["book_id"] == target_id:
                matched = 1
                for k, v in set_fields.items():
                    item[k] = v
                break
        
        if matched:
            self._save_data()

        class UpdateResult:
            def __init__(self, matched_count):
                self.matched_count = matched_count
        return UpdateResult(matched)

    def delete_one(self, filter):
        self._load_data()
        target_id = filter.get("book_id")
        
        initial_len = len(self.data)
        self.data = [item for item in self.data if item["book_id"] != target_id]
        deleted = initial_len - len(self.data)
        
        if deleted:
            self._save_data()

        class DeleteResult:
            def __init__(self, deleted_count):
                self.deleted_count = deleted_count
        return DeleteResult(deleted)


# Fetch connection URI from environment or default to local MongoDB
MONGO_URI = os.getenv("MONGO_URI", "mongodb://localhost:27017/")

try:
    # Attempt to connect to local/Atlas MongoDB with a fast timeout
    client = MongoClient(MONGO_URI, serverSelectionTimeoutMS=1500)
    # Ping admin command to check connection availability
    client.admin.command('ping')
    db = client["library_db"]
    books_collection = db["books"]
    print("SUCCESS: Successfully connected to MongoDB database server!")
    
    # Prepopulate database if it's empty
    if books_collection.count_documents({}) == 0:
        books_collection.insert_many([book.copy() for book in DEFAULT_BOOKS])
        print("SUCCESS: Prepopulated MongoDB database with default testing books.")
except Exception as e:
    print(f"WARNING: Could not connect to MongoDB database ({e}). Falling back to local JSON Mock database.")
    client = None
    db = None
    books_collection = MockCollection(MOCK_FILE_PATH)
