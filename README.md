# E-Commerce Website

A full-featured e-commerce website built with Django and Bootstrap 5.

## Features

- User authentication (register, login, logout, profile)
- Product catalog with categories
- Shopping cart functionality
- Order processing
- Responsive design
- Admin interface for managing products and orders

## Prerequisites

- Python 3.8+
- pip (Python package manager)
- Virtual environment (recommended)

## Installation

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd e-commere
   ```

2. **Create and activate a virtual environment**
   ```bash
   # On Windows
   python -m venv venv
   .\venv\Scripts\activate
   
   # On macOS/Linux
   python3 -m venv venv
   source venv/bin/activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Set up the database**
   ```bash
   python manage.py makemigrations
   python manage.py migrate
   ```

5. **Create a superuser (admin account)**
   ```bash
   python manage.py createsuperuser
   ```
   Follow the prompts to create an admin account.

6. **Populate the database with sample products**
   ```bash
   python manage.py populate_products
   ```

7. **Run the development server**
   ```bash
   python manage.py runserver
   ```

8. **Access the website**
   - Main site: http://127.0.0.1:8000/
   - Admin interface: http://127.0.0.1:8000/admin/

## Project Structure

```
e-commere/
├── ecommerce/               # Project configuration
├── shop/                    # Main app (products, cart, orders)
│   ├── management/
│   │   └── commands/       # Custom management commands
│   ├── migrations/          # Database migrations
│   ├── static/              # Static files (CSS, JS, images)
│   ├── templates/shop/      # HTML templates
│   ├── admin.py             # Admin interface configuration
│   ├── apps.py              # App configuration
│   ├── models.py            # Database models
│   ├── urls.py              # URL routing
│   └── views.py             # View functions
├── users/                   # User authentication app
│   ├── migrations/
│   ├── templates/users/     # Authentication templates
│   ├── admin.py
│   ├── apps.py
│   ├── forms.py             # User forms
│   ├── models.py
│   ├── urls.py
│   └── views.py
├── static/                  # Global static files
├── templates/               # Base templates
├── .env.example            # Example environment variables
├── manage.py               # Django management script
└── requirements.txt        # Python dependencies
```

## Environment Variables

Create a `.env` file in the project root with the following variables:

```
# Django settings
DEBUG=True
SECRET_KEY=your-secret-key-here
```

## Custom Management Commands

- `populate_products`: Add sample products to the database
  ```bash
  python manage.py populate_products
  ```

## Contributing

1. Fork the repository
2. Create a new branch for your feature
3. Commit your changes
4. Push to the branch
5. Create a pull request

## License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.
