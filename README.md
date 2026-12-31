# Yazman — Clothing & Tailoring Platform

Yazman is a web-based clothing and tailoring management platform designed to simplify how customers browse clothing products, place orders and manage their tailoring requests.

Built with Flask and MySQL, the platform provides customers with an organised shopping experience while giving administrators tools to manage products, customers and orders.


## Screenshots

### Homepage
![Yazman Homepage](screenshots/homepage.jpeg)

### Customer Account
![Yazman Account](screenshots/account.jpeg)

### About Yazman
![About Yazman](screenshots/about.jpeg)

### Order Management
![Yazman Orders](screenshots/order.jpeg)


## Features

### Customer Features
- User registration and authentication.
- Browse available clothing products.
- View product details and categories.
- Shopping cart functionality.
- Place clothing and tailoring orders.
- Submit personal measurement details.
- Track order progress.
- View previous orders.

### Admin Features
- Secure admin login.
- Add, edit and manage products.
- Manage product availability and featured products.
- View customer orders.
- Review and approve tailoring requests.
- Set deposit amounts.
- Update order statuses.
- Add administrative notes.

### Order Management

Yazman uses a structured order workflow to help administrators manage tailoring requests from submission through delivery.

Order statuses include:
- Pending Request
- Reviewed
- Approved
- Deposit Paid
- In Production
- Ready
- Delivered
- Cancelled

## Technologies Used

- **Backend:** Python, Flask
- **Database:** MySQL
- **Frontend:** HTML, CSS, JavaScript
- **Database Connector:** MySQL Connector/Python
- **Version Control:** Git and GitHub

## Project Structure

```text
Yazman/
│
├── app/
│   ├── blueprints/
│   │   ├── admin/
│   │   ├── auth/
│   │   ├── cart/
│   │   ├── main/
│   │   └── orders/
│   │
│   ├── models/
│   ├── static/
│   │   ├── css/
│   │   ├── images/
│   │   └── js/
│   │
│   ├── templates/
│   ├── config.py
│   └── __init__.py
│
├── requirements.txt
├── run.py
└── README.md
```

## Installation and Setup

### 1. Clone the repository

```bash
git clone https://github.com/Ahmadgandi/Yazman.git
cd Yazman
```

### 2. Create a virtual environment

```bash
python -m venv venv
```

Activate it on Windows:

```bash
venv\Scripts\activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure MySQL

Install and start MySQL.

Create a database named:

```sql
CREATE DATABASE yazman_db;
```

Configure the database connection using the following environment variables:

- `DB_HOST`
- `DB_USER`
- `DB_PASSWORD`
- `DB_NAME`
- `DB_PORT`

Also configure a secure `SECRET_KEY`.

The application requires its database tables to be created before running.

### 5. Run the application

```bash
python run.py
```

Open your browser and visit:

```text
http://127.0.0.1:5000
```

## Project Purpose

Yazman was developed to explore the practical application of full-stack web development, database integration, user authentication, application architecture and workflow management.

The project demonstrates how a web application can support both customer-facing operations and administrative processes within a clothing and tailoring business.

## Author

**Ahmad Gandi**

GitHub: [Ahmadgandi](https://github.com/Ahmadgandi)

---

*Yazman — Bringing clothing and tailoring services into a more organised digital experience.*