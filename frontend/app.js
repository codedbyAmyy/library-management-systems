// State
let token = localStorage.getItem('token');
let user = null;

// Init
window.onload = async () => {
    if (token) {
        try {
            await loadUser();
            showApp();
        } catch (e) {
            logout();
        }
    }
};

// API
async function api(endpoint, method = 'GET', data = null) {
    const opts = { method, headers: { 'Content-Type': 'application/json' } };
    if (token) opts.headers['Authorization'] = `Bearer ${token}`;
    if (data) opts.body = JSON.stringify(data);

    const res = await fetch(`/api${endpoint}`, opts);
    if (!res.ok) {
        const err = await res.json().catch(() => ({ detail: 'Error' }));
        throw new Error(err.detail);
    }
    return res.json();
}

// Auth
function showTab(tab) {
    document.querySelectorAll('.tab').forEach(t => t.classList.remove('active'));
    event.target.classList.add('active');
    document.getElementById('login-form').classList.toggle('hidden', tab !== 'login');
    document.getElementById('register-form').classList.toggle('hidden', tab !== 'register');
    document.getElementById('error-msg').classList.add('hidden');
}

function showError(msg) {
    const el = document.getElementById('error-msg');
    el.textContent = msg;
    el.classList.remove('hidden');
}

async function login(e) {
    e.preventDefault();
    try {
        const formData = new URLSearchParams();
        formData.append('username', document.getElementById('login-email').value);
        formData.append('password', document.getElementById('login-password').value);

        const res = await fetch('/api/auth/login', {
            method: 'POST',
            headers: { 'Content-Type': 'application/x-www-form-urlencoded' },
            body: formData
        });

        if (!res.ok) throw new Error('Invalid credentials');

        const data = await res.json();
        token = data.access_token;
        localStorage.setItem('token', token);
        await loadUser();
        showApp();
    } catch (e) {
        showError(e.message);
    }
}

async function register(e) {
    e.preventDefault();
    try {
        await api('/auth/register', 'POST', {
            full_name: document.getElementById('reg-name').value,
            email: document.getElementById('reg-email').value,
            password: document.getElementById('reg-password').value,
            role: document.getElementById('reg-role').value,
            matric_or_staff_id: document.getElementById('reg-matric').value,
            department: document.getElementById('reg-dept').value,
            level_or_position: document.getElementById('reg-level').value
        });

        // Auto login
        const formData = new URLSearchParams();
        formData.append('username', document.getElementById('reg-email').value);
        formData.append('password', document.getElementById('reg-password').value);

        const res = await fetch('/api/auth/login', {
            method: 'POST',
            headers: { 'Content-Type': 'application/x-www-form-urlencoded' },
            body: formData
        });

        const data = await res.json();
        token = data.access_token;
        localStorage.setItem('token', token);
        await loadUser();
        showApp();
    } catch (e) {
        showError(e.message);
    }
}

async function loadUser() {
    user = await api('/auth/me');
}

function logout() {
    token = null;
    user = null;
    localStorage.removeItem('token');
    document.getElementById('auth-page').classList.remove('hidden');
    document.getElementById('app-page').classList.add('hidden');
}

// App
function showApp() {
    document.getElementById('auth-page').classList.add('hidden');
    document.getElementById('app-page').classList.remove('hidden');

    document.getElementById('user-name').textContent = user.full_name;
    document.getElementById('user-role').textContent = user.role;

    const isStaff = ['admin', 'librarian'].includes(user.role);
    document.getElementById('admin-nav').classList.toggle('hidden', !isStaff);
    document.getElementById('add-book-btn').classList.toggle('hidden', !isStaff);
    document.getElementById('add-book-btn2').classList.toggle('hidden', !isStaff);

    // Hide personal sections for staff (they use All Loans/All Reservations instead)
    document.getElementById('nav-my-loans').classList.toggle('hidden', isStaff);
    document.getElementById('nav-reservations').classList.toggle('hidden', isStaff);

    showSection('dashboard');
}

function showSection(section) {
    document.querySelectorAll('.section').forEach(s => s.classList.add('hidden'));
    document.getElementById(section).classList.remove('hidden');

    document.querySelectorAll('.nav-item').forEach(n => n.classList.remove('active'));
    event?.target?.classList.add('active');

    loadSection(section);
}

async function loadSection(section) {
    switch (section) {
        case 'dashboard': await loadDashboard(); break;
        case 'books': await loadBooks(); break;
        case 'my-loans': await loadMyLoans(); break;
        case 'reservations': await loadReservations(); break;
        case 'all-loans': await loadAllLoans(); break;
        case 'all-reservations': await loadAllReservations(); break;
        case 'users': await loadUsers(); break;
    }
}

// Dashboard
async function loadDashboard() {
    try {
        // Update welcome message
        document.getElementById('welcome-msg').textContent = `Welcome back, ${user.full_name.split(' ')[0]}!`;

        const roleMessages = {
            admin: "You have full access to manage the library system",
            librarian: "Manage loans, books, and help students today",
            student: "Explore our collection and manage your borrowed books",
            lecturer: "Access extended borrowing privileges for your research"
        };
        document.getElementById('welcome-sub').textContent = roleMessages[user.role] || "Here's what's happening today";

        // Update date
        const now = new Date();
        const options = { weekday: 'long', year: 'numeric', month: 'long', day: 'numeric' };
        document.getElementById('current-date').textContent = now.toLocaleDateString('en-US', options);

        const isStaff = ['admin', 'librarian'].includes(user.role);

        if (isStaff) {
            // Staff see system-wide stats
            const stats = await api('/stats');
            document.getElementById('stats').innerHTML = `
                <div class="stat-card">
                    <div class="stat-icon">📚</div>
                    <h3>Total Books</h3>
                    <div class="value">${stats.total_books}</div>
                </div>
                <div class="stat-card">
                    <div class="stat-icon">👥</div>
                    <h3>Total Users</h3>
                    <div class="value">${stats.total_users}</div>
                </div>
                <div class="stat-card">
                    <div class="stat-icon">📖</div>
                    <h3>Active Loans</h3>
                    <div class="value">${stats.active_loans}</div>
                </div>
                <div class="stat-card">
                    <div class="stat-icon">⚠️</div>
                    <h3>Overdue</h3>
                    <div class="value">${stats.overdue_loans}</div>
                </div>
            `;
        } else {
            // Students/Lecturers see personal stats
            const loans = await api('/loans/my');
            const reservations = await api('/reservations/my');
            const stats = await api('/stats');

            const activeLoans = loans.filter(l => l.status !== 'returned').length;
            const today = new Date().toISOString().split('T')[0];
            const overdueLoans = loans.filter(l => l.status === 'active' && l.due_date < today).length;
            const borrowLimit = user.role === 'lecturer' ? 10 : 3;
            const remainingSlots = borrowLimit - activeLoans;

            document.getElementById('stats').innerHTML = `
                <div class="stat-card">
                    <div class="stat-icon">📖</div>
                    <h3>My Active Loans</h3>
                    <div class="value">${activeLoans}</div>
                </div>
                <div class="stat-card">
                    <div class="stat-icon">✅</div>
                    <h3>Can Borrow</h3>
                    <div class="value">${remainingSlots > 0 ? remainingSlots : 0}</div>
                </div>
                <div class="stat-card">
                    <div class="stat-icon">🔖</div>
                    <h3>Reservations</h3>
                    <div class="value">${reservations.length}</div>
                </div>
                <div class="stat-card">
                    <div class="stat-icon">📚</div>
                    <h3>Books Available</h3>
                    <div class="value">${stats.total_books}</div>
                </div>
            `;
        }

        // Load my activity
        await loadMyActivity();

    } catch (e) { console.error(e); }
}

async function loadMyActivity() {
    try {
        const loans = await api('/loans/my');
        const reservations = await api('/reservations/my');

        const activeLoans = loans.filter(l => l.status !== 'returned');
        const overdueLoans = loans.filter(l => l.status === 'overdue' || (l.status === 'active' && new Date(l.due_date) < new Date()));

        let html = '';

        if (activeLoans.length > 0) {
            html += `
                <div class="activity-item">
                    <div class="activity-icon loans">📖</div>
                    <div class="activity-text">
                        <strong>${activeLoans.length} Active Loan${activeLoans.length > 1 ? 's' : ''}</strong>
                        <span>You have books to return</span>
                    </div>
                </div>
            `;
        }

        if (overdueLoans.length > 0) {
            html += `
                <div class="activity-item">
                    <div class="activity-icon overdue">⚠️</div>
                    <div class="activity-text">
                        <strong>${overdueLoans.length} Overdue!</strong>
                        <span>Please return these books ASAP</span>
                    </div>
                </div>
            `;
        }

        // Check for available reservations (books ready to borrow)
        const availableReservations = reservations.filter(r => r.available_copies > 0);

        if (availableReservations.length > 0) {
            html += `
                <div class="activity-item notification-item">
                    <div class="activity-icon notification">🔔</div>
                    <div class="activity-text">
                        <strong>${availableReservations.length} Book${availableReservations.length > 1 ? 's' : ''} Available!</strong>
                        <span>Your reserved books are ready - go to Reservations to borrow</span>
                    </div>
                    <button class="btn-small btn-primary" onclick="showSection('reservations')">Borrow Now</button>
                </div>
            `;
        } else if (reservations.length > 0) {
            html += `
                <div class="activity-item">
                    <div class="activity-icon reservations">🔖</div>
                    <div class="activity-text">
                        <strong>${reservations.length} Reservation${reservations.length > 1 ? 's' : ''}</strong>
                        <span>Waiting for books to be available</span>
                    </div>
                </div>
            `;
        }

        if (!html) {
            html = `
                <div class="activity-item">
                    <div class="activity-icon books">✨</div>
                    <div class="activity-text">
                        <strong>All Clear!</strong>
                        <span>No pending loans or reservations</span>
                    </div>
                </div>
            `;
        }

        document.getElementById('my-activity').innerHTML = html;

    } catch (e) { console.error(e); }
}

// Books
let allBooks = [];
async function loadBooks() {
    try {
        allBooks = await api('/books/');
        renderBooks(allBooks);
    } catch (e) { console.error(e); }
}

function searchBooks() {
    const q = document.getElementById('book-search').value.toLowerCase();
    const filtered = allBooks.filter(b =>
        b.title.toLowerCase().includes(q) || b.author.toLowerCase().includes(q)
    );
    renderBooks(filtered);
}

function renderBooks(books) {
    if (!books.length) {
        document.getElementById('books-list').innerHTML = '<div class="empty">No books found</div>';
        return;
    }
    const isStaff = user && ['admin', 'librarian'].includes(user.role);
    document.getElementById('books-list').innerHTML = books.map(b => `
        <div class="book-card" onclick="showBookDetail(${b.id})">
            <div class="book-cover">📖</div>
            <div class="book-info">
                <div class="book-title">${b.title}</div>
                <div class="book-author">${b.author}</div>
                <div class="book-meta">
                    <span class="book-category">${b.category}</span>
                    <span class="${b.available_copies > 0 ? 'available' : 'unavailable'}">
                        ${b.available_copies}/${b.total_copies}
                    </span>
                </div>
                <div class="book-actions" onclick="event.stopPropagation()">
                    ${b.available_copies > 0
            ? `<button class="btn-small btn-borrow" onclick="requestBorrow(${b.id}, '${b.title.replace(/'/g, "\\'")}')">Borrow</button>`
            : `<button class="btn-small btn-reserve" onclick="reserveBook(${b.id}, '${b.title.replace(/'/g, "\\'")}')">Reserve</button>`
        }
                    ${isStaff ? `<button class="btn-small btn-danger" onclick="deleteBook(${b.id})">Delete</button>` : ''}
                </div>
            </div>
        </div>
    `).join('');
}

async function showBookDetail(bookId) {
    const book = allBooks.find(b => b.id === bookId);
    if (!book) return;

    const isStaff = user && ['admin', 'librarian'].includes(user.role);
    document.getElementById('book-detail-content').innerHTML = `
        <h3>${book.title}</h3>
        <p><strong>Book ID:</strong> ${book.id}</p>
        <p><strong>Author:</strong> ${book.author}</p>
        <p><strong>ISBN:</strong> ${book.isbn}</p>
        <p><strong>Category:</strong> ${book.category}</p>
        <p><strong>Shelf:</strong> ${book.shelf_location || 'Not specified'}</p>
        <p><strong>Description:</strong> ${book.description || 'No description'}</p>
        <p><strong>Availability:</strong> <span class="${book.available_copies > 0 ? 'available' : 'unavailable'}">${book.available_copies}/${book.total_copies} copies</span></p>
        <div class="modal-buttons">
            ${book.available_copies > 0
            ? `<button class="btn-primary" onclick="requestBorrow(${book.id}, '${book.title.replace(/'/g, "\\'")}'); closeBookDetail();">Borrow</button>`
            : `<button class="btn-primary" onclick="reserveBook(${book.id}, '${book.title.replace(/'/g, "\\'")}'); closeBookDetail();">Reserve</button>`
        }
            ${isStaff ? `<button class="btn-secondary" onclick="showEditBook(${book.id})">✏️ Edit</button>` : ''}
            <button class="btn-secondary" onclick="closeBookDetail()">Close</button>
        </div>
    `;
    document.getElementById('book-detail-modal').classList.remove('hidden');
}

function closeBookDetail() {
    document.getElementById('book-detail-modal').classList.add('hidden');
}

function showEditBook(bookId) {
    const book = allBooks.find(b => b.id === bookId);
    if (!book) return;

    closeBookDetail();

    document.getElementById('edit-book-content').innerHTML = `
        <h3>✏️ Edit Book</h3>
        <p><strong>ID:</strong> ${book.id} | <strong>ISBN:</strong> ${book.isbn}</p>
        <input type="hidden" id="edit-book-id" value="${book.id}">
        <label>Title</label>
        <input type="text" id="edit-book-title" value="${book.title}">
        <label>Author</label>
        <input type="text" id="edit-book-author" value="${book.author}">
        <label>Shelf Location</label>
        <input type="text" id="edit-book-shelf" value="${book.shelf_location || ''}">
        <label>Total Copies (current: ${book.total_copies}, available: ${book.available_copies})</label>
        <input type="number" id="edit-book-copies" value="${book.total_copies}" min="1">
        <label>Description</label>
        <textarea id="edit-book-desc" rows="3">${book.description || ''}</textarea>
        <div class="modal-buttons">
            <button class="btn-primary" onclick="saveBookEdit()">💾 Save Changes</button>
            <button class="btn-secondary" onclick="closeEditBook()">Cancel</button>
        </div>
    `;
    document.getElementById('edit-book-modal').classList.remove('hidden');
}

function closeEditBook() {
    document.getElementById('edit-book-modal').classList.add('hidden');
}

async function saveBookEdit() {
    const bookId = document.getElementById('edit-book-id').value;
    const data = {
        title: document.getElementById('edit-book-title').value,
        author: document.getElementById('edit-book-author').value,
        shelf_location: document.getElementById('edit-book-shelf').value || null,
        total_copies: parseInt(document.getElementById('edit-book-copies').value),
        description: document.getElementById('edit-book-desc').value || null
    };

    try {
        await api(`/books/${bookId}`, 'PUT', data);
        alert('Book updated successfully!');
        closeEditBook();
        loadBooks();
    } catch (e) {
        alert(e.message);
    }
}

async function requestBorrow(bookId, bookTitle) {
    try {
        const result = await api(`/loans/borrow/${bookId}`, 'POST');
        alert(`Successfully borrowed "${bookTitle}"!\n\nDue date: ${result.due_date}\n\nCheck "My Loans" to see your borrowed books.`);
        loadBooks();
        loadDashboard();
    } catch (e) {
        alert(e.message);
    }
}

async function reserveBook(bookId, bookTitle) {
    try {
        const res = await fetch(`/api/reservations/?book_id=${bookId}`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
                'Authorization': `Bearer ${token}`
            }
        });
        if (!res.ok) {
            const err = await res.json();
            throw new Error(err.detail || 'Failed to reserve');
        }
        alert(`Reserved "${bookTitle}"! You're in the queue.`);
        loadBooks();
        loadReservations();
    } catch (e) {
        alert(e.message);
    }
}

async function deleteBook(bookId) {
    if (!confirm('Delete this book?')) return;
    try {
        await api(`/books/${bookId}`, 'DELETE');
        loadBooks();
        loadDashboard();
    } catch (e) {
        alert(e.message);
    }
}

function showAddBook() {
    document.getElementById('modal').classList.remove('hidden');
}

function closeModal() {
    document.getElementById('modal').classList.add('hidden');
}

async function addBook(e) {
    e.preventDefault();
    try {
        await api('/books/', 'POST', {
            title: document.getElementById('book-title').value,
            author: document.getElementById('book-author').value,
            isbn: document.getElementById('book-isbn').value,
            category: document.getElementById('book-category').value,
            total_copies: parseInt(document.getElementById('book-copies').value),
            available_copies: parseInt(document.getElementById('book-copies').value),
            shelf_location: document.getElementById('book-shelf').value || null
        });
        closeModal();
        loadBooks();
        loadDashboard();
    } catch (e) {
        alert(e.message);
    }
}

// Loans
async function loadMyLoans() {
    try {
        const loans = await api('/loans/my');
        if (!loans.length) {
            document.getElementById('my-loans-list').innerHTML = '<div class="empty">No loans - browse books to borrow!</div>';
            return;
        }

        const today = new Date().toISOString().split('T')[0];
        document.getElementById('my-loans-list').innerHTML = loans.map(l => {
            const isOverdue = l.status === 'active' && l.due_date < today;
            const isReturned = l.status === 'returned';
            const daysLeft = Math.ceil((new Date(l.due_date) - new Date()) / (1000 * 60 * 60 * 24));

            return `
                <div class="loan-item ${isOverdue ? 'overdue-item' : ''}">
                    <div>
                        <strong>${l.book_title || 'Book #' + l.book_id}</strong>
                        <div class="loan-dates">
                            Issued: ${l.issue_date} | Due: ${l.due_date}
                            ${isOverdue ? '<span class="overdue-badge">OVERDUE</span>' : ''}
                            ${!isReturned && !isOverdue ? `<span class="days-left">(${daysLeft} days left)</span>` : ''}
                        </div>
                        ${l.fine_amount > 0 ? `<div class="fine-amount">Fine: ₦${l.fine_amount} ${l.fine_paid ? '✅ Paid' : '❌ Unpaid'}</div>` : ''}
                        ${l.ready_to_return && !isReturned ? '<div class="ready-badge">📦 Ready to return - bring to library</div>' : ''}
                    </div>
                    <div class="loan-actions">
                        <span class="status-${l.status}">${l.status}</span>
                        ${!isReturned && !l.ready_to_return ? `<button class="btn-small btn-ready" onclick="markReadyToReturn(${l.id})">📦 Ready to Return</button>` : ''}
                        ${!isReturned && !isOverdue && !l.ready_to_return ? `<button class="btn-small btn-renew" onclick="renewLoan(${l.id})">Renew (+7 days)</button>` : ''}
                    </div>
                </div>
            `;
        }).join('');
    } catch (e) { console.error(e); }
}

async function renewLoan(loanId) {
    try {
        const result = await api(`/loans/renew/${loanId}`, 'POST');
        alert(`Loan renewed! New due date: ${result.due_date}`);
        loadMyLoans();
    } catch (e) {
        alert(e.message);
    }
}

async function markReadyToReturn(loanId) {
    try {
        await api(`/loans/ready-to-return/${loanId}`, 'POST');
        alert('Marked as ready to return! Please bring the book to the library desk.');
        loadMyLoans();
        loadDashboard();
    } catch (e) {
        alert(e.message);
    }
}

let allLoansData = [];

async function loadAllLoans() {
    try {
        allLoansData = await api('/loans/');
        renderAllLoans(allLoansData);
    } catch (e) { console.error(e); }
}

function filterLoans(filter) {
    let filtered = allLoansData;
    if (filter === 'active') {
        filtered = allLoansData.filter(l => l.status === 'active');
    } else if (filter === 'overdue') {
        const today = new Date().toISOString().split('T')[0];
        filtered = allLoansData.filter(l => l.status !== 'returned' && l.due_date < today);
    } else if (filter === 'returned') {
        filtered = allLoansData.filter(l => l.status === 'returned');
    } else if (filter === 'fines') {
        filtered = allLoansData.filter(l => l.fine_amount > 0);
    }
    renderAllLoans(filtered);
}

function searchLoans() {
    const q = document.getElementById('loan-search').value.toLowerCase();
    const filtered = allLoansData.filter(l =>
        (l.book_title && l.book_title.toLowerCase().includes(q)) ||
        (l.user_name && l.user_name.toLowerCase().includes(q))
    );
    renderAllLoans(filtered);
}

function renderAllLoans(loans) {
    if (!loans.length) {
        document.getElementById('all-loans-list').innerHTML = '<div class="empty">No loans found</div>';
        return;
    }

    const today = new Date().toISOString().split('T')[0];

    // Calculate totals
    const totalFines = loans.reduce((sum, l) => sum + (l.fine_amount || 0), 0);
    const activeCount = loans.filter(l => l.status === 'active').length;
    const overdueCount = loans.filter(l => l.status !== 'returned' && l.due_date < today).length;

    let html = `
        <div class="loans-summary">
            <span class="summary-item">📋 ${loans.length} loans</span>
            <span class="summary-item active">✅ ${activeCount} active</span>
            <span class="summary-item overdue">⚠️ ${overdueCount} overdue</span>
            ${totalFines > 0 ? `<span class="summary-item fines">💰 ₦${totalFines.toLocaleString()} in fines</span>` : ''}
        </div>
    `;

    html += loans.map(l => {
        const isOverdue = l.status !== 'returned' && l.due_date < today;
        const daysOverdue = isOverdue ? Math.ceil((new Date() - new Date(l.due_date)) / (1000 * 60 * 60 * 24)) : 0;
        const estimatedFine = isOverdue && l.status !== 'returned' ? daysOverdue * 50 : l.fine_amount;

        return `
            <div class="loan-item ${isOverdue ? 'overdue-item' : ''} ${l.status === 'returned' ? 'returned-item' : ''} ${l.ready_to_return ? 'ready-item' : ''}">
                <div class="loan-main-info">
                    <strong>📖 ${l.book_title || 'Book #' + l.book_id}</strong>
                    <div class="loan-user">👤 ${l.user_name || 'User #' + l.user_id}</div>
                    <div class="loan-dates-info">
                        📅 Issued: ${l.issue_date} | Due: ${l.due_date}
                        ${l.return_date ? ` | Returned: ${l.return_date}` : ''}
                    </div>
                    ${l.ready_to_return && l.status !== 'returned' ? '<div class="ready-badge">📦 STUDENT READY TO RETURN</div>' : ''}
                    ${isOverdue ? `<div class="overdue-warning">⚠️ ${daysOverdue} days overdue - Fine: ₦${estimatedFine}</div>` : ''}
                    ${l.fine_amount > 0 ? `<div class="fine-info">💰 Fine: ₦${l.fine_amount} ${l.fine_paid ? '<span class="paid-badge">✅ PAID</span>' : '<span class="unpaid-badge">❌ UNPAID</span>'}</div>` : ''}
                </div>
                <div class="loan-actions-col">
                    <span class="status-badge status-${l.status}">${l.status.toUpperCase()}</span>
                    ${l.status !== 'returned' ? `
                        <button onclick="returnBook(${l.id})" class="btn-small btn-return">Return Book</button>
                    ` : ''}
                    ${l.fine_amount > 0 && !l.fine_paid ? `
                        <button onclick="markFinePaid(${l.id})" class="btn-small btn-paid">Mark Paid</button>
                    ` : ''}
                </div>
            </div>
        `;
    }).join('');

    document.getElementById('all-loans-list').innerHTML = html;
}

async function issueBook() {
    const userId = document.getElementById('issue-user').value;
    const bookId = document.getElementById('issue-book').value;
    if (!userId || !bookId) return alert('Enter user and book ID');

    try {
        await api('/loans/issue', 'POST', { user_id: parseInt(userId), book_id: parseInt(bookId) });
        alert('Book issued!');
        document.getElementById('issue-user').value = '';
        document.getElementById('issue-book').value = '';
        loadAllLoans();
        loadDashboard();
    } catch (e) {
        alert(e.message);
    }
}

async function returnBook(loanId) {
    try {
        const result = await api(`/loans/return/${loanId}`, 'POST');
        if (result.fine_amount > 0) {
            alert(`Book returned!\n\nFine: ₦${result.fine_amount}\n\nPlease collect the fine from the student and click "Mark Paid".`);
        } else {
            alert('Book returned successfully!');
        }
        loadAllLoans();
        loadDashboard();
    } catch (e) {
        alert(e.message);
    }
}

async function markFinePaid(loanId) {
    if (!confirm('Confirm that you have collected the fine payment?')) return;
    try {
        await api(`/loans/mark-paid/${loanId}`, 'POST');
        alert('Fine marked as paid!');
        loadAllLoans();
    } catch (e) {
        alert(e.message);
    }
}

// Reservations
async function loadReservations() {
    try {
        const res = await api('/reservations/my');
        if (!res.length) {
            document.getElementById('reservations-list').innerHTML = '<div class="empty">No reservations</div>';
            return;
        }
        document.getElementById('reservations-list').innerHTML = res.map(r => `
            <div class="loan-item">
                <div class="loan-main-info">
                    <strong>📖 ${r.book_title || 'Book #' + r.book_id}</strong>
                    <div class="res-info">Status: #${r.queue_position} in queue | ${r.available_copies > 0 ? `<span class="available">✅ ${r.available_copies} copies available!</span>` : '<span class="unavailable">❌ Out of stock</span>'}</div>
                </div>
                <div class="loan-actions-col">
                    ${r.available_copies > 0 ? `
                        <button onclick="requestBorrow(${r.book_id}, '${(r.book_title || 'Book').replace(/'/g, "\\'")}')" class="btn-small btn-borrow">Borrow Now</button>
                    ` : ''}
                    <button onclick="cancelReservation(${r.id})" class="btn-small btn-secondary">Cancel</button>
                </div>
            </div>
        `).join('');
    } catch (e) { console.error(e); }
}

async function loadAllReservations() {
    try {
        const res = await api('/reservations/');
        if (!res.length) {
            document.getElementById('all-reservations-list').innerHTML = '<div class="empty">No active reservations</div>';
            return;
        }
        document.getElementById('all-reservations-list').innerHTML = res.map(r => `
            <div class="loan-item ${r.available_copies > 0 ? 'ready-item' : ''}">
                <div class="loan-main-info">
                    <strong>📖 ${r.book_title || 'Book #' + r.book_id}</strong>
                    <div class="loan-user">👤 ${r.user_name} (${r.user_email})</div>
                    <div class="res-info">
                        Queue: #${r.queue_position} | Reserved: ${new Date(r.reserved_at).toLocaleDateString()}
                        ${r.available_copies > 0 ? `<div class="available">✅ ${r.available_copies} copies available!</div>` : ''}
                    </div>
                </div>
                <div class="loan-actions-col">
                    ${r.available_copies > 0 ? `
                        <button onclick="notifyUser('${r.user_email}', '${(r.book_title || 'Book').replace(/'/g, "\\'")}')" class="btn-small btn-notify">🔔 Notify User</button>
                    ` : ''}
                    <button onclick="cancelReservation(${r.id})" class="btn-small btn-danger">Cancel</button>
                </div>
            </div>
        `).join('');
    } catch (e) { console.error(e); }
}

function notifyUser(email, bookTitle) {
    // In a real app, this would send an email or push notification
    alert(`Notification sent to ${email}!\n\nMessage: The book "${bookTitle}" you reserved is now available for borrowing.`);
}

async function cancelReservation(id) {
    try {
        await api(`/reservations/${id}`, 'DELETE');
        const isStaff = ['admin', 'librarian'].includes(user.role);
        if (isStaff) {
            loadAllReservations();
        } else {
            loadReservations();
        }
    } catch (e) {
        alert(e.message);
    }
}

// Users
async function loadUsers() {
    try {
        const users = await api('/users/');
        document.getElementById('users-list').innerHTML = users.map(u => `
            <div class="user-item">
                <div>
                    <strong>${u.full_name}</strong>
                    <div>${u.email} | ${u.matric_or_staff_id}</div>
                </div>
                <span class="role-badge">${u.role}</span>
            </div>
        `).join('');
    } catch (e) { console.error(e); }
}
