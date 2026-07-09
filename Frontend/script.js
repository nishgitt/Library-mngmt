const API_BASE_URL = 'http://127.0.0.1:8000';
let booksData = []; // Local cache of loaded books
let editMode = false;
let editingBookId = null;

// DOM Elements
const bookForm = document.getElementById('book-form');
const submitBtn = document.getElementById('submit-btn');
const cancelBtn = document.getElementById('cancel-btn');
const formTitle = document.getElementById('form-title');
const editIndicator = document.getElementById('edit-indicator');
const booksList = document.getElementById('books-list');
const searchInput = document.getElementById('search-input');
const emptyState = document.getElementById('empty-state');
const loadingRow = document.getElementById('loading-row');

// Form Input Elements
const bookIdInput = document.getElementById('book_id');
const titleInput = document.getElementById('title');
const authorInput = document.getElementById('author');
const categoryInput = document.getElementById('category');
const priceInput = document.getElementById('price');
const quantityInput = document.getElementById('quantity');
const publisherInput = document.getElementById('publisher');

// Initialize
document.addEventListener('DOMContentLoaded', () => {
    fetchBooks();
    
    // Event listeners
    bookForm.addEventListener('submit', handleFormSubmit);
    cancelBtn.addEventListener('click', exitEditMode);
    searchInput.addEventListener('input', handleSearch);
});

// Toast notification helper
function showToast(message, type = 'success') {
    const container = document.getElementById('toast-container');
    const toast = document.createElement('div');
    toast.className = `toast ${type}`;
    
    toast.innerHTML = `
        <span class="toast-msg">${message}</span>
        <span class="toast-close">&times;</span>
    `;
    
    // Attach close event
    toast.querySelector('.toast-close').addEventListener('click', () => {
        toast.remove();
    });
    
    container.appendChild(toast);
    
    // Auto remove after 4 seconds (aligns with CSS fadeout animation)
    setTimeout(() => {
        toast.remove();
    }, 4000);
}

// Fetch all books from backend
async function fetchBooks() {
    try {
        if (loadingRow) loadingRow.classList.remove('hidden');
        
        const response = await fetch(`${API_BASE_URL}/books/`);
        if (!response.ok) {
            throw new Error(`Server returned code ${response.status}`);
        }
        
        booksData = await response.json();
        renderBooks(booksData);
    } catch (error) {
        console.error('Error fetching books:', error);
        showToast('Failed to load library books. Make sure the backend server is running.', 'error');
        
        // Hide loading spinner and show empty state
        if (loadingRow) loadingRow.classList.add('hidden');
        emptyState.classList.remove('hidden');
    }
}

// Render book list into table
function renderBooks(books) {
    if (loadingRow) loadingRow.classList.add('hidden');
    
    // Clear list
    booksList.innerHTML = '';
    
    if (books.length === 0) {
        emptyState.classList.remove('hidden');
        return;
    }
    
    emptyState.classList.add('hidden');
    
    books.forEach(book => {
        const tr = document.createElement('tr');
        tr.dataset.bookId = book.book_id;
        
        tr.innerHTML = `
            <td><strong>${book.book_id}</strong></td>
            <td>${escapeHtml(book.title)}</td>
            <td>${escapeHtml(book.author)}</td>
            <td><span class="category-tag">${escapeHtml(book.category)}</span></td>
            <td>₹${parseFloat(book.price).toFixed(2)}</td>
            <td>${book.quantity}</td>
            <td>${escapeHtml(book.publisher)}</td>
            <td class="actions-cell">
                <button class="btn-icon btn-edit" onclick="enterEditMode(${book.book_id})">Update</button>
                <button class="btn-icon btn-delete" onclick="handleDelete(${book.book_id})">Delete</button>
            </td>
        `;
        
        booksList.appendChild(tr);
    });
}

// Search/Filter function
function handleSearch(e) {
    const query = e.target.value.toLowerCase().trim();
    if (!query) {
        renderBooks(booksData);
        return;
    }
    
    const filtered = booksData.filter(book => 
        book.title.toLowerCase().includes(query) ||
        book.author.toLowerCase().includes(query) ||
        book.category.toLowerCase().includes(query) ||
        book.publisher.toLowerCase().includes(query) ||
        book.book_id.toString().includes(query)
    );
    
    renderBooks(filtered);
}

// Handle Form Submission (Add or Update)
async function handleFormSubmit(e) {
    e.preventDefault();
    
    const payload = {
        book_id: parseInt(bookIdInput.value),
        title: titleInput.value.trim(),
        author: authorInput.value.trim(),
        category: categoryInput.value.trim(),
        price: parseFloat(priceInput.value),
        quantity: parseInt(quantityInput.value),
        publisher: publisherInput.value.trim()
    };

    // Validations
    if (isNaN(payload.book_id) || payload.book_id <= 0) {
        showToast('Book ID must be a positive integer.', 'error');
        return;
    }
    if (isNaN(payload.price) || payload.price < 0) {
        showToast('Price cannot be negative.', 'error');
        return;
    }
    if (isNaN(payload.quantity) || payload.quantity < 0) {
        showToast('Quantity cannot be negative.', 'error');
        return;
    }

    try {
        let url = `${API_BASE_URL}/books/add/`;
        let method = 'POST';
        
        if (editMode) {
            url = `${API_BASE_URL}/books/update/${editingBookId}/`;
            method = 'PUT';
        }
        
        const response = await fetch(url, {
            method: method,
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify(payload)
        });
        
        const result = await response.json();
        
        if (!response.ok) {
            throw new Error(result.error || 'Something went wrong');
        }
        
        if (editMode) {
            showToast(`Book ID ${editingBookId} updated successfully!`, 'success');
            exitEditMode();
        } else {
            showToast(`Book "${payload.title}" added successfully!`, 'success');
            bookForm.reset();
        }
        
        fetchBooks(); // Refresh list
    } catch (error) {
        console.error('API Error:', error);
        showToast(error.message || 'Operation failed. Please try again.', 'error');
    }
}

// Enter edit mode
function enterEditMode(bookId) {
    const book = booksData.find(b => b.book_id === bookId);
    if (!book) return;
    
    editMode = true;
    editingBookId = bookId;
    
    // Populate form
    bookIdInput.value = book.book_id;
    bookIdInput.disabled = true; // Book ID cannot be modified once set
    
    titleInput.value = book.title;
    authorInput.value = book.author;
    categoryInput.value = book.category;
    priceInput.value = book.price;
    quantityInput.value = book.quantity;
    publisherInput.value = book.publisher;
    
    // Update layout
    formTitle.textContent = 'Update Book Details';
    submitBtn.textContent = 'Save Changes';
    submitBtn.className = 'btn btn-primary';
    cancelBtn.classList.remove('hidden');
    editIndicator.classList.remove('hidden');
    
    // Scroll to form on mobile devices
    bookForm.scrollIntoView({ behavior: 'smooth' });
}

// Exit edit mode
function exitEditMode() {
    editMode = false;
    editingBookId = null;
    
    // Reset form
    bookForm.reset();
    bookIdInput.disabled = false;
    
    // Restore layout
    formTitle.textContent = 'Add a New Book';
    submitBtn.textContent = 'Add Book';
    cancelBtn.classList.add('hidden');
    editIndicator.classList.add('hidden');
}

// Delete a book record
async function handleDelete(bookId) {
    if (!confirm(`Are you sure you want to delete Book ID ${bookId}?`)) {
        return;
    }
    
    try {
        const response = await fetch(`${API_BASE_URL}/books/delete/${bookId}/`, {
            method: 'DELETE'
        });
        
        const result = await response.json();
        
        if (!response.ok) {
            throw new Error(result.error || 'Failed to delete book');
        }
        
        showToast(`Book ID ${bookId} deleted successfully!`, 'success');
        
        // If we are currently editing this book, exit edit mode
        if (editMode && editingBookId === bookId) {
            exitEditMode();
        }
        
        fetchBooks(); // Refresh list
    } catch (error) {
        console.error('Delete Error:', error);
        showToast(error.message || 'Failed to delete book.', 'error');
    }
}

// HTML Escaper helper
function escapeHtml(str) {
    if (!str) return '';
    return str
        .replace(/&/g, "&amp;")
        .replace(/</g, "&lt;")
        .replace(/>/g, "&gt;")
        .replace(/"/g, "&quot;")
        .replace(/'/g, "&#039;");
}
