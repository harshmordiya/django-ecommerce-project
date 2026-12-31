
# CORRECT – Smart Assignment & Support Platform

## Project Overview

CORRECT is a web-based Smart Assignment & Support Platform designed to help students manage academic assignment requests and related services.

The platform allows customers to register, log in, explore available services, place orders, and track their order status. Administrators can manage customers, services, orders, payments, and contact enquiries.

## Technologies Used

- Python
- Django
- HTML5
- CSS3
- JavaScript
- SQLite Database

## Main Features

### Customer Panel
- Customer registration and login
- Customer profile management
- Browse available services
- Place assignment orders
- View and track orders

### Admin Panel
- Admin dashboard
- Manage customers
- Manage services
- Manage customer orders
- Manage payments
- Manage contact enquiries

### Public Website
- Home page
- About Us page
- Contact Us page

## Project Structure

correct/
│
├── admin_app/
├── contact/
├── content/
├── correct/
├── customer/
├── media/
├── orders/
├── payment/
├── static/
├── templates/
│
├── .gitignore
├── manage.py
├── requirements.txt
└── README.md

## Installation and Setup

### 1. Clone the Repository

git clone https://github.com/harshmordiya/django-ecommerce-project.git

### 2. Navigate to Project Directory

cd correct

### 3. Create Virtual Environment

python -m venv venv

### 4. Activate Virtual Environment

For Windows PowerShell: .\venv\Scripts\Activate

### 5. Install Dependencies

pip install -r requirements.txt

### 6. Configure Environment Variables

Create a `.env` file in the project root directory.
Add the following variables:

```env
SECRET_KEY=your_secret_key
DEBUG=True
```
Do not share or commit your actual secret key.

### 7. Apply Database Migrations

python manage.py migrate

### 8. Run Development Server

python manage.py runserver
Open the following URL in your browser:
http://127.0.0.1:8000/

## Security

- Secret key is stored in environment variables.
- Environment files are excluded from Git.
- Login redirect URLs are validated.

## Development Status

The project is under development. New features and improvements will be added as development progresses.
