import json
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from .db import books_collection

def serialize_book(doc):
    """Converts MongoDB BSON document to a JSON-serializable dictionary."""
    if not doc:
        return None
    doc_copy = doc.copy()
    if "_id" in doc_copy:
        doc_copy["id"] = str(doc_copy["_id"])
        del doc_copy["_id"]
    return doc_copy

@csrf_exempt
def get_books(request):
    """GET /books/ - Display all books."""
    if request.method != 'GET':
        return JsonResponse({"error": "Method not allowed. Use GET."}, status=405)
    
    try:
        books = list(books_collection.find())
        serialized_books = [serialize_book(b) for b in books]
        return JsonResponse(serialized_books, safe=False, status=200)
    except Exception as e:
        return JsonResponse({"error": str(e)}, status=500)

@csrf_exempt
def add_book(request):
    """POST /books/add/ - Add a new book."""
    if request.method != 'POST':
        return JsonResponse({"error": "Method not allowed. Use POST."}, status=405)
    
    try:
        data = json.loads(request.body)
        
        # Extract fields
        book_id = data.get("book_id")
        title = data.get("title")
        author = data.get("author")
        category = data.get("category")
        price = data.get("price")
        quantity = data.get("quantity")
        publisher = data.get("publisher")
        
        # Basic validation
        if None in (book_id, title, author, category, price, quantity, publisher) or "" in (title, author, category, publisher):
            return JsonResponse({"error": "All fields are required and cannot be empty."}, status=400)
        
        # Cast types and validate numeric values
        try:
            book_id = int(book_id)
            price = float(price)
            quantity = int(quantity)
        except ValueError:
            return JsonResponse({"error": "Book ID and Quantity must be integers. Price must be a number."}, status=400)
            
        if book_id <= 0 or price < 0 or quantity < 0:
            return JsonResponse({"error": "Book ID, Price, and Quantity must be non-negative values."}, status=400)
            
        # Check uniqueness of book_id
        existing = books_collection.find_one({"book_id": book_id})
        if existing:
            return JsonResponse({"error": f"Book with ID {book_id} already exists."}, status=400)
            
        new_book = {
            "book_id": book_id,
            "title": title,
            "author": author,
            "category": category,
            "price": price,
            "quantity": quantity,
            "publisher": publisher
        }
        
        books_collection.insert_one(new_book)
        return JsonResponse(serialize_book(new_book), status=201)
        
    except json.JSONDecodeError:
        return JsonResponse({"error": "Invalid JSON format in request body."}, status=400)
    except Exception as e:
        return JsonResponse({"error": str(e)}, status=500)

@csrf_exempt
def update_book(request, book_id):
    """PUT /books/update/<book_id>/ - Update the selected book."""
    if request.method != 'PUT':
        return JsonResponse({"error": "Method not allowed. Use PUT."}, status=405)
        
    try:
        # Validate existence of the book
        existing = books_collection.find_one({"book_id": book_id})
        if not existing:
            return JsonResponse({"error": f"Book with ID {book_id} not found."}, status=404)
            
        data = json.loads(request.body)
        update_fields = {}
        
        # Extract fields to update
        if "title" in data and data["title"].strip():
            update_fields["title"] = data["title"].strip()
        if "author" in data and data["author"].strip():
            update_fields["author"] = data["author"].strip()
        if "category" in data and data["category"].strip():
            update_fields["category"] = data["category"].strip()
        if "publisher" in data and data["publisher"].strip():
            update_fields["publisher"] = data["publisher"].strip()
            
        if "price" in data:
            try:
                price = float(data["price"])
                if price < 0:
                    return JsonResponse({"error": "Price must be a non-negative number."}, status=400)
                update_fields["price"] = price
            except ValueError:
                return JsonResponse({"error": "Price must be a valid number."}, status=400)
                
        if "quantity" in data:
            try:
                quantity = int(data["quantity"])
                if quantity < 0:
                    return JsonResponse({"error": "Quantity must be a non-negative integer."}, status=400)
                update_fields["quantity"] = quantity
            except ValueError:
                return JsonResponse({"error": "Quantity must be a valid integer."}, status=400)
                
        if not update_fields:
            return JsonResponse({"error": "No valid fields provided for update."}, status=400)
            
        books_collection.update_one({"book_id": book_id}, {"$set": update_fields})
        
        updated_book = books_collection.find_one({"book_id": book_id})
        return JsonResponse(serialize_book(updated_book), status=200)
        
    except json.JSONDecodeError:
        return JsonResponse({"error": "Invalid JSON format in request body."}, status=400)
    except Exception as e:
        return JsonResponse({"error": str(e)}, status=500)

@csrf_exempt
def delete_book(request, book_id):
    """DELETE /books/delete/<book_id>/ - Delete the selected book."""
    if request.method != 'DELETE':
        return JsonResponse({"error": "Method not allowed. Use DELETE."}, status=405)
        
    try:
        result = books_collection.delete_one({"book_id": book_id})
        if result.deleted_count == 0:
            return JsonResponse({"error": f"Book with ID {book_id} not found."}, status=404)
            
        return JsonResponse({"message": f"Book with ID {book_id} deleted successfully."}, status=200)
    except Exception as e:
        return JsonResponse({"error": str(e)}, status=500)
