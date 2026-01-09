from flask import Flask, render_template, redirect, url_for, request, flash, jsonify, send_from_directory
from flask_login import LoginManager, login_user, logout_user, login_required, current_user
from werkzeug.utils import secure_filename
from models import db, User, Book, Purchase
import os
from datetime import datetime
import uuid
import json

app = Flask(__name__)
app.config['SECRET_KEY'] = 'codesnap_secret_key_change_in_production'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///database.db'
app.config['UPLOAD_FOLDER'] = 'uploads/books'
app.config['MAX_CONTENT_LENGTH'] = 50 * 1024 * 1024  # 50MB max file size
ALLOWED_EXTENSIONS = {'pdf'}

# Create upload folder if it doesn't exist
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

# Ensure instance folder exists for simple settings
os.makedirs('instance', exist_ok=True)

# Simple settings storage path
SETTINGS_PATH = os.path.join('instance', 'settings.json')


def read_settings():
    try:
        with open(SETTINGS_PATH, 'r', encoding='utf-8') as f:
            return json.load(f)
    except Exception:
        return {}


def write_settings(data):
    with open(SETTINGS_PATH, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

# Initialize database and auth
db.init_app(app)
login_manager = LoginManager()
login_manager.login_view = 'login'
login_manager.login_message = 'Please log in to access this page.'
login_manager.init_app(app)

# ==================== LOGIN MANAGER ====================

@login_manager.user_loader
def load_user(user_id):
    """Load user by ID for session management"""
    return User.query.get(int(user_id))


# ==================== HELPER FUNCTIONS ====================

def allowed_file(filename):
    """Check if file extension is allowed"""
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS


def save_uploaded_file(file):
    """Save uploaded file with secure filename"""
    if file and allowed_file(file.filename):
        # Create unique filename
        ext = file.filename.rsplit('.', 1)[1].lower()
        filename = f"{uuid.uuid4().hex}.{ext}"
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        file.save(filepath)
        return filename
    return None


def is_admin(user):
    """Check if user is admin"""
    return user and user.id == 1


# ==================== ROUTES ====================

@app.route('/')
def index():
    """Home page with book listing"""
    books = Book.query.all()
    return render_template('index.html', books=books)


@app.route('/register', methods=['GET', 'POST'])
def register():
    """User registration"""
    if request.method == 'POST':
        email = request.form.get('email', '').strip()
        password = request.form.get('password', '').strip()
        
        # Validation
        if not email or not password:
            flash('Email and password are required.', 'danger')
            return redirect(url_for('register'))
        
        if len(password) < 6:
            flash('Password must be at least 6 characters long.', 'danger')
            return redirect(url_for('register'))
        
        # Check if user already exists
        if User.query.filter_by(email=email).first():
            flash('Email already registered. Please login.', 'warning')
            return redirect(url_for('login'))
        
        # Create new user
        user = User(email=email)
        user.set_password(password)
        
        db.session.add(user)
        db.session.commit()
        
        flash('Account created successfully! Please login.', 'success')
        return redirect(url_for('login'))
    
    return render_template('register.html')


@app.route('/login', methods=['GET', 'POST'])
def login():
    """User login"""
    if current_user.is_authenticated:
        return redirect(url_for('library'))
    
    if request.method == 'POST':
        email = request.form.get('email', '').strip()
        password = request.form.get('password', '').strip()
        
        user = User.query.filter_by(email=email).first()
        
        if user and user.check_password(password):
            login_user(user)
            flash(f'Welcome back, {user.email.split("@")[0]}!', 'success')
            return redirect(url_for('library'))
        else:
            flash('Invalid email or password.', 'danger')
    
    return render_template('login.html')


@app.route('/library')
@login_required
def library():
    """User's personal library with purchased books"""
    # Get all books purchased by current user
    purchases = Purchase.query.filter_by(user_id=current_user.id).all()
    books = [purchase.book for purchase in purchases]
    
    return render_template('library.html', books=books)


@app.route('/logout')
@login_required
def logout():
    """User logout"""
    logout_user()
    flash('You have been logged out.', 'info')
    return redirect(url_for('index'))


# ==================== ADMIN ROUTES ====================

@app.route('/admin', methods=['GET', 'POST'])
@login_required
def admin():
    """Admin dashboard for managing books"""
    # Check if user is admin
    if not is_admin(current_user):
        flash('You do not have admin access.', 'danger')
        return redirect(url_for('index'))
    
    if request.method == 'POST':
        # Allow admin to set seller UPI for receiving payments
        seller_upi = request.form.get('seller_upi', '').strip()
        if seller_upi:
            settings = read_settings()
            settings['seller_upi'] = seller_upi
            write_settings(settings)
            flash('Seller UPI updated.', 'success')
            return redirect(url_for('admin'))

        title = request.form.get('title', '').strip()
        description = request.form.get('description', '').strip()
        price = request.form.get('price', 0, type=int)
        category = request.form.get('category', 'other')
        file = request.files.get('file')
        
        # Validation
        if not all([title, description, price, file]):
            flash('All fields are required.', 'danger')
            return redirect(url_for('admin'))
        
        if price < 10 or price > 100:
            flash('Price must be between ₹10 and ₹100.', 'danger')
            return redirect(url_for('admin'))
        
        if not allowed_file(file.filename):
            flash('Only PDF files are allowed.', 'danger')
            return redirect(url_for('admin'))
        
        # Check if book already exists
        if Book.query.filter_by(title=title).first():
            flash('A book with this title already exists.', 'warning')
            return redirect(url_for('admin'))
        
        # Save file
        filename = save_uploaded_file(file)
        if not filename:
            flash('Error uploading file.', 'danger')
            return redirect(url_for('admin'))
        
        # Create book
        book = Book(
            title=title,
            description=description,
            price=price,
            category=category,
            file=filename
        )
        
        db.session.add(book)
        db.session.commit()
        
        flash(f'Book "{title}" published successfully!', 'success')
        return redirect(url_for('admin'))
    
    # Get all books for admin display
    books = Book.query.all()
    total_sales = db.session.query(db.func.sum(Purchase.amount)).scalar() or 0
    total_users = User.query.count()
    
    settings = read_settings()
    seller_upi = settings.get('seller_upi', '')
    return render_template('admin.html', books=books, total_sales=total_sales, total_users=total_users, seller_upi=seller_upi)


@app.route('/admin/delete/<int:book_id>', methods=['POST'])
@login_required
def delete_book(book_id):
    """Delete a book (admin only)"""
    if not is_admin(current_user):
        flash('You do not have permission to delete books.', 'danger')
        return redirect(url_for('index'))
    
    book = Book.query.get_or_404(book_id)
    title = book.title
    
    db.session.delete(book)
    db.session.commit()
    
    flash(f'Book "{title}" has been deleted.', 'success')
    return redirect(url_for('admin'))


@app.route('/purchase/<int:book_id>', methods=['GET', 'POST'])
@login_required
def purchase_book(book_id):
    """Process book purchase with UPI payment"""
    book = Book.query.get_or_404(book_id)
    
    # Check if user already owns this book
    existing_purchase = Purchase.query.filter_by(
        user_id=current_user.id,
        book_id=book_id
    ).first()
    
    if existing_purchase:
        flash('You already own this book.', 'info')
        return redirect(url_for('library'))
    
    if request.method == 'POST':
        # Create purchase record (payment assumed successful for demo)
        purchase = Purchase(
            user_id=current_user.id,
            book_id=book_id,
            amount=book.price
        )
        
        db.session.add(purchase)
        db.session.commit()
        
        flash(f'✅ Successfully purchased "{book.title}" for ₹{book.price}!', 'success')
        return redirect(url_for('library'))
    
    settings = read_settings()
    seller_upi = settings.get('seller_upi', '')
    return render_template('purchase.html', book=book, seller_upi=seller_upi)


@app.route('/api/upi-payment', methods=['POST'])
@login_required
def upi_payment():
    """API endpoint for UPI payment processing"""
    data = request.get_json()
    book_id = data.get('book_id')
    upi_id = data.get('upi_id')
    
    book = Book.query.get_or_404(book_id)
    
    # Check if already purchased
    existing = Purchase.query.filter_by(
        user_id=current_user.id,
        book_id=book_id
    ).first()
    
    if existing:
        return jsonify({'success': False, 'message': 'Already purchased'}), 400
    
    # Validate UPI ID format
    if not upi_id or '@' not in upi_id:
        return jsonify({'success': False, 'message': 'Invalid UPI ID'}), 400
    
    # Create purchase
    purchase = Purchase(
        user_id=current_user.id,
        book_id=book_id,
        amount=book.price
    )
    
    db.session.add(purchase)
    db.session.commit()
    
    return jsonify({
        'success': True,
        'message': f'Payment successful! You now have access to {book.title}',
        'book_id': book_id
    })


@app.route('/download/<int:book_id>')
@login_required
def download_book(book_id):
    """Download purchased book"""
    book = Book.query.get_or_404(book_id)
    
    # Check if user owns the book
    purchase = Purchase.query.filter_by(
        user_id=current_user.id,
        book_id=book_id
    ).first()
    
    if not purchase:
        flash('You do not have access to this book.', 'danger')
        return redirect(url_for('library'))
    
    from flask import send_from_directory
    try:
        return send_from_directory(
            app.config['UPLOAD_FOLDER'],
            book.file,
            as_attachment=True,
            download_name=f'{book.title}.pdf'
        )
    except Exception as e:
        flash('Error downloading book. Please try again.', 'danger')
        return redirect(url_for('library'))


# ==================== ERROR HANDLERS ====================

@app.errorhandler(404)
def not_found_error(error):
    """Handle 404 errors"""
    return render_template('404.html'), 404


@app.errorhandler(500)
def internal_error(error):
    """Handle 500 errors"""
    db.session.rollback()
    return render_template('500.html'), 500


# ==================== TEMPLATE FILTERS ====================

@app.template_filter('currency')
def currency_filter(value):
    """Format value as Indian Rupees"""
    return f"₹{value}"


# ==================== INITIALIZATION ====================

def init_db():
    """Initialize database with sample data"""
    with app.app_context():
        db.create_all()
        
        # Check if admin user exists and update credentials if needed
        admin_user = User.query.filter_by(email='dusanikhil3@gmail.com').first()
        
        # If old admin exists from previous branding, remove it
        old_admin = User.query.filter_by(email='admin@codesnap.com').first()
        if old_admin:
            db.session.delete(old_admin)
            db.session.commit()
        
        # Create or ensure admin user with correct credentials
        if not admin_user:
            admin = User(email='dusanikhil3@gmail.com')
            admin.set_password('123456')
            db.session.add(admin)
            db.session.commit()
            
            # Create sample books
            sample_books = [
                {
                    'title': 'VS Code Mastery for Beginners',
                    'description': 'Complete guide to VS Code: Installation, extensions, shortcuts, and productivity tips.',
                    'price': 15,
                    'category': 'development-tools',
                    'file': 'vscode_guide.pdf'
                },
                {
                    'title': 'Git & GitHub Basics',
                    'description': 'Master version control: Git commands, GitHub workflows, and collaboration basics.',
                    'price': 20,
                    'category': 'version-control',
                    'file': 'git_guide.pdf'
                },
                {
                    'title': 'Terminal & Command Line',
                    'description': 'Essential terminal commands for Linux, Mac, and Windows developers.',
                    'price': 10,
                    'category': 'development-tools',
                    'file': 'terminal_guide.pdf'
                }
            ]
            
            for book_data in sample_books:
                if not Book.query.filter_by(title=book_data['title']).first():
                    book = Book(**book_data)
                    db.session.add(book)
            
            db.session.commit()
            print("✅ Database initialized with sample data!")


# ==================== MAIN ====================

if __name__ == '__main__':
    init_db()
    
    # Development settings
    app.run(
        debug=True,
        host='127.0.0.1',
        port=5000
    )
