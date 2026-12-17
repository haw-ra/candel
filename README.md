# It.Candle

## Project Overview

It.Candle is an Arabic, right-to-left online storefront for browsing candle collections and products, placing cash-on-delivery orders, and checking order status. It is built with Django and uses SQLite for local development.

## Screenshots

**الصفحة الرئيسية**

![الصفحة الرئيسية](screenshots/Screenshot%202026-12-17%20164231.png)

**استكشاف مجموعات الشموع**

![استكشاف مجموعات الشموع](screenshots/Screenshot%202026-12-17%20164245.png)

**مجموعات الشموع — الجزء السفلي**

![مجموعات الشموع — الجزء السفلي](screenshots/Screenshot%202026-12-17%20164252.png)

**صفحة مجموعة الشموع الفنية**

![صفحة مجموعة الشموع الفنية](screenshots/Screenshot%202026-12-17%20164305.png)

**منتج ضمن مجموعة الشموع الفنية**

![منتج ضمن مجموعة الشموع الفنية](screenshots/Screenshot%202026-12-17%20164311.png)

**البحث عن طلب لتتبّعه**

![البحث عن طلب لتتبّعه](screenshots/Screenshot%202026-12-17%20164324.png)

**البحث باستخدام رقم الطلب ورقم الهاتف**

![البحث باستخدام رقم الطلب ورقم الهاتف](screenshots/Screenshot%202026-12-17%20164335.png)

**تفاصيل الطلب وحالته**

![تفاصيل الطلب وحالته](screenshots/Screenshot%202026-12-17%20164353.png)

**المنتجات وإجمالي الطلب**

![المنتجات وإجمالي الطلب](screenshots/Screenshot%202026-12-17%20164402.png)

**سلة التسوق**

![سلة التسوق](screenshots/Screenshot%202026-12-17%20164413.png)

**إتمام الطلب ومعلومات التوصيل**

![إتمام الطلب ومعلومات التوصيل](screenshots/Screenshot%202026-12-17%20164440.png)

## Key Features

- Browse active collections and their active products.
- Add products to a session-based shopping cart, update quantities, and view totals.
- Enforce per-product order quantity limits configured in the store admin.
- Place orders with delivery details and Iraqi mobile-number validation. Checkout currently supports cash on delivery only.
- View an order confirmation and track an order using its tracking code, or search using the order number and phone number.
- Manage collections, products, orders, and blocked IP addresses through Django's admin site.
- Apply basic IP-based attempt limits to order searches and admin login.
- Copy or print order details from the confirmation page.

## Technologies Used

- Python
- Django 5.2.5
- SQLite
- Pillow 11.3.0 for image fields
- Django templates, HTML, CSS, and a small amount of JavaScript

## Project Structure

```text
.
├── config/
│   ├── settings.py
│   ├── settings_production.py
│   ├── urls.py
│   ├── asgi.py
│   └── wsgi.py
├── store/
│   ├── migrations/
│   ├── Templates/
│   │   ├── home.html
│   │   └── store/
│   ├── static/store/
│   │   ├── css/
│   │   └── images/
│   ├── admin.py
│   ├── middleware.py
│   ├── models.py
│   ├── urls.py
│   ├── views.py
│   └── tests.py
├── manage.py
├── requirements.txt
└── .gitignore
```

## Installation and Setup (Windows)

The following commands use PowerShell. Clone the repository first, then run the remaining commands from its directory.

1. Clone the repository:

   ```powershell
   git clone https://github.com/haw-ra/candel.git
   cd candel
   ```

2. Create and activate a virtual environment:

   ```powershell
   py -m venv .venv
   .\.venv\Scripts\Activate.ps1
   ```

3. Install the project dependencies:

   ```powershell
   python -m pip install --upgrade pip
   python -m pip install -r requirements.txt
   ```

4. Generate a development secret key:

   ```powershell
   python -c "from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())"
   ```

   Set the generated value in the current PowerShell session. Keep the value private and do not put it in source control:

   ```powershell
   $env:DJANGO_SECRET_KEY = "<paste-the-generated-value>"
   ```

   This variable applies only to the current PowerShell session. Set it again in every new PowerShell session before running Django management commands.

## How to Run the Project

1. Apply database migrations:

   ```powershell
   python manage.py migrate
   ```

2. Create an administrator account:

   ```powershell
   python manage.py createsuperuser
   ```

3. Start the development server:

   ```powershell
   python manage.py runserver
   ```

   Open `http://127.0.0.1:8000/` in your browser. The development admin site is available at `/itcandle-control-7x9/`. Add collections and products in the admin site to populate the storefront.

## Security Notes

- Do not commit the SQLite database (`db.sqlite3`), customer/order data, uploaded media, environment files, or secret keys. The repository's `.gitignore` excludes the local database, `media/`, and `.env` files.
- `DJANGO_SECRET_KEY` is required through an environment variable. Never hard-code it or include its value in a commit.
- The default development settings enable `DEBUG`; do not use them to serve a public production site.
- Production settings require `DJANGO_SECRET_KEY` and `DJANGO_ALLOWED_HOSTS`. Review HTTPS redirection and HSTS configuration and configure them appropriately for the deployment before going live.
- Before publishing changes, check `git status` and `git ls-files` to ensure no database, uploaded customer files, or secrets are tracked.

## Future Improvements

These are ideas for future work and are not currently implemented:

- Add automated tests for cart, checkout, order tracking, and rate-limiting behavior.
- Integrate an online payment provider while retaining cash on delivery if desired.
- Add inventory tracking and stock-aware product availability.
- Configure a production-grade cache and document a complete deployment workflow.
- Improve operational logging, monitoring, and backup procedures for production.
