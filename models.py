"""
CodeSnap Models
Database models for User, Book, and Purchase
"""

from flask_sqlalchemy import SQLAlchemy
from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime

db = SQLAlchemy()


class User(UserMixin, db.Model):
    """
    User model for authentication and user management
    
    Attributes:
        id (int): Primary key
        email (str): User email (unique)
        password (str): Hashed password
        created_at (datetime): Account creation timestamp
        purchases (relationship): User's book purchases
    """
    __tablename__ = 'user'
    
    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(150), unique=True, nullable=False, index=True)
    password = db.Column(db.String(200), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow, index=True)
    
    # Relationships
    purchases = db.relationship(
        'Purchase',
        backref='user',
        lazy=True,
        cascade='all, delete-orphan'
    )
    
    def set_password(self, password):
        """
        Hash and set user password
        
        Args:
            password (str): Plain text password
        """
        self.password = generate_password_hash(password, method='pbkdf2:sha256')
    
    def check_password(self, password):
        """
        Verify if provided password matches stored hash
        
        Args:
            password (str): Plain text password to verify
            
        Returns:
            bool: True if password matches, False otherwise
        """
        return check_password_hash(self.password, password)
    
    def is_admin(self):
        """
        Check if user is admin (ID = 1)
        
        Returns:
            bool: True if user is admin, False otherwise
        """
        return self.id == 1
    
    def __repr__(self):
        return f'<User {self.email}>'
    
    def __str__(self):
        return self.email


class Book(db.Model):
    """
    Book model for e-book management
    
    Attributes:
        id (int): Primary key
        title (str): Book title (unique)
        description (str): Book description
        price (int): Price in rupees
        category (str): Book category
        file (str): Stored PDF filename
        created_at (datetime): Book creation timestamp
        updated_at (datetime): Last update timestamp
        purchases (relationship): User purchases of this book
    """
    __tablename__ = 'book'
    
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False, unique=True, index=True)
    description = db.Column(db.Text, nullable=True)
    price = db.Column(db.Integer, nullable=False)  # Price in rupees (₹)
    category = db.Column(db.String(100), default='other', index=True)
    file = db.Column(db.String(500), nullable=False)  # Stored filename
    created_at = db.Column(db.DateTime, default=datetime.utcnow, index=True)
    updated_at = db.Column(
        db.DateTime,
        default=datetime.utcnow,
        onupdate=datetime.utcnow
    )
    
    # Relationships
    purchases = db.relationship(
        'Purchase',
        backref='book',
        lazy=True,
        cascade='all, delete-orphan'
    )
    
    def get_purchase_count(self):
        """
        Get total number of purchases for this book
        
        Returns:
            int: Number of purchases
        """
        return len(self.purchases)
    
    def get_total_revenue(self):
        """
        Get total revenue generated from this book
        
        Returns:
            int: Total amount in rupees
        """
        return sum(purchase.amount for purchase in self.purchases)
    
    def __repr__(self):
        return f'<Book {self.title}>'
    
    def __str__(self):
        return self.title


class Purchase(db.Model):
    """
    Purchase model to track user book purchases
    
    Attributes:
        id (int): Primary key
        user_id (int): Foreign key to User
        book_id (int): Foreign key to Book
        purchased_at (datetime): Purchase timestamp
        amount (int): Amount paid in rupees
    """
    __tablename__ = 'purchase'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(
        db.Integer,
        db.ForeignKey('user.id', ondelete='CASCADE'),
        nullable=False,
        index=True
    )
    book_id = db.Column(
        db.Integer,
        db.ForeignKey('book.id', ondelete='CASCADE'),
        nullable=False,
        index=True
    )
    purchased_at = db.Column(db.DateTime, default=datetime.utcnow, index=True)
    amount = db.Column(db.Integer, nullable=False)  # Amount paid in rupees
    
    def __repr__(self):
        return f'<Purchase User:{self.user_id} Book:{self.book_id} ₹{self.amount}>'
    
    def __str__(self):
        return f'{self.user.email} bought {self.book.title}'


# Query helper methods
def get_user_purchases(user_id):
    """Get all purchases by a user"""
    return Purchase.query.filter_by(user_id=user_id).all()


def get_book_purchases(book_id):
    """Get all purchases for a specific book"""
    return Purchase.query.filter_by(book_id=book_id).all()


def has_user_purchased_book(user_id, book_id):
    """Check if user has purchased a book"""
    return Purchase.query.filter_by(
        user_id=user_id,
        book_id=book_id
    ).first() is not None


def get_total_revenue():
    """Get total revenue from all purchases"""
    total = db.session.query(db.func.sum(Purchase.amount)).scalar()
    return total or 0


def get_total_purchases():
    """Get total number of purchases"""
    return Purchase.query.count()


def get_user_count():
    """Get total number of registered users"""
    return User.query.count()
