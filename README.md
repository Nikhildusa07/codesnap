# CodeSnap 📚 - E-Book Store Platform

A modern, fast, and user-friendly e-book marketplace built with Flask. Publish, sell, and distribute affordable micro e-books with UPI payment integration.

## Features ✨

- **User Authentication**: Secure registration and login system
- **Book Management**: Admin panel to publish and manage books
- **UPI Payment Integration**: Direct UPI payment with QR code and deeplink
- **User Library**: Personalized library for purchased books
- **PDF Download**: Download purchased books anytime
- **Book Preview**: Quick preview of book content
- **Dark Mode**: Toggle between light and dark themes
- **Responsive Design**: Works perfectly on desktop and mobile
- **Admin Dashboard**: Track sales, revenue, and user analytics

## Tech Stack 🛠️

- **Backend**: Flask, SQLAlchemy, Flask-Login
- **Frontend**: HTML5, CSS3, JavaScript (Vanilla)
- **Database**: SQLite
- **Authentication**: werkzeug security (password hashing)
- **Payments**: UPI (India)

## Project Structure

```
codesnap/
├── app.py                 # Main Flask application
├── models.py              # Database models (User, Book, Purchase)
├── requirements.txt       # Python dependencies
├── instance/
│   └── settings.json      # Seller UPI configuration
├── static/
│   ├── css/
│   │   └── style.css      # Main stylesheet
│   ├── favicon.svg        # Brand icon
│   └── logo.svg           # Brand logo
├── templates/
│   ├── base.html          # Base template
│   ├── index.html         # Homepage
│   ├── login.html         # Login page
│   ├── register.html      # Registration page
│   ├── admin.html         # Admin dashboard
│   ├── purchase.html      # Payment page
│   ├── library.html       # User library
│   └── books.html         # Books listing
├── uploads/
│   └── books/             # Uploaded PDF files
└── database.db            # SQLite database
```

## Installation 🚀

### Prerequisites
- Python 3.8+
- pip (Python package manager)

### Setup

1. **Clone the repository**
   ```bash
   git clone https://github.com/yourusername/codesnap.git
   cd codesnap
   ```

2. **Create virtual environment**
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Configure seller UPI** (Edit `instance/settings.json`)
   ```json
   {
     "seller_upi": "your_upi_id@bank"
   }
   ```

5. **Run the application**
   ```bash
   python app.py
   ```

   The app will be available at: `http://127.0.0.1:5000`

## Default Admin Credentials 👤

- **Email**: `dusanikhil3@gmail.com`
- **Password**: `123456`

⚠️ **IMPORTANT**: Change these credentials in production!

## Usage 📖

### For Users

1. **Register** an account or **Login**
2. **Browse** available e-books on the homepage
3. **Purchase** books using UPI payment
4. **Download** or **Preview** your purchased books
5. **Manage** your library

### For Admin

1. **Login** with admin credentials
2. Go to **Admin Panel** (`/admin`)
3. **Publish books**: Upload PDF files with title, description, price, and category
4. **View analytics**: Track total sales, revenue, and active users
5. **Configure UPI**: Set your receiving UPI ID in the Seller UPI field
6. **Manage books**: Delete books if needed

## Payment Flow 💳

### UPI Payment
1. User clicks "Proceed to Payment"
2. QR code is displayed (can be scanned with any UPI app)
3. "Open UPI App" button opens the UPI deeplink
4. User completes payment in their UPI app
5. User clicks "I have paid (Confirm)" to mark purchase

### Demo Payment (Testing)
1. Select "Direct Payment (Demo)" option
2. Click button to complete purchase instantly
3. Useful for testing without real payments

## Database Models 🗄️

### User
- id, email, password, created_at
- Relationships: purchases (one-to-many)

### Book
- id, title, description, price, category, file, created_at, updated_at
- Relationships: purchases (one-to-many)

### Purchase
- id, user_id, book_id, purchased_at, amount
- Links users to their purchased books

## Configuration 🔧

### Settings File (`instance/settings.json`)
```json
{
  "seller_upi": "dusanikhil31@ibl"
}
```

### Environment Variables (Recommended for production)
Create a `.env` file:
```
FLASK_SECRET_KEY=your_secret_key_here
DATABASE_URL=sqlite:///database.db
```

## Features in Detail

### Dark Mode
- Click the moon icon (bottom-right) to toggle dark mode
- Preference is saved in browser localStorage

### Admin Dashboard
- **Stats Section**: Books, purchases, revenue, users
- **Publish Section**: Upload new books with metadata
- **Books Table**: View, manage, and delete published books
- **UPI Settings**: Configure receiving UPI ID

### Library
- View all purchased books
- Download PDFs with one click
- Preview book content
- Track learning progress stats

## Contributing 🤝

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## Security Notes ⚠️

- Always use strong passwords
- Never commit `instance/settings.json` with real UPI IDs to public repos
- Use environment variables in production
- Enable HTTPS in production
- Validate all user inputs
- Update dependencies regularly

## Troubleshooting 🔧

### Database Issues
```bash
# Reset database
rm database.db
python app.py  # Will recreate on startup
```

### Port Already in Use
```bash
# Run on different port
python -c "from app import app; app.run(port=5001)"
```

### Virtual Environment Issues
```bash
# Deactivate and reactivate
deactivate
source venv/bin/activate  # or venv\Scripts\activate on Windows
```

## Production Deployment 🚀

For production, use a production WSGI server:

```bash
pip install gunicorn
gunicorn -w 4 -b 0.0.0.0:5000 app:app
```

## License 📜

This project is licensed under the MIT License - see the LICENSE file for details.

## Support 💬

For issues, feature requests, or questions:
1. Open an issue on GitHub
2. Email: dusanikhil3@gmail.com
3. Check existing documentation

## Roadmap 🗺️

- [ ] Email notifications for purchases
- [ ] Multiple payment gateway support
- [ ] User review system
- [ ] Book recommendations
- [ ] Subscription model
- [ ] Mobile app
- [ ] Multi-language support
- [ ] Advanced analytics

## Credits 👏

Built with ❤️ using Flask and modern web technologies.

---

**CodeSnap** - Affordable E-Books, Easy Publishing, Instant Distribution 📚
