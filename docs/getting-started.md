## Getting Started

Follow these steps to set up your local development environment.

### 1. Clone the Repository
*Command Line*
```bash
git clone https://github.com/b-beran/CK_Real_Estate
cd CK_Real_Estate
```
*GitHub Desktop*

1. Open GitHub Desktop
2. Select `File -> Clone Repository`
3. Choose `GitHub.com` tab
4. Scroll to find and select `b-beran/CK_Real_Estate`
5. Enter an appropriate path to clone

Before continuing to step 2, open the clone folder in your preferred code editor (PyCharm, VSCode, etc.). Be sure to open a terminal window as the remaining steps will require the command line.

### 2. Set Up a Virtual Environment
Create and activate an isolated Python virtual environment to manage dependencies:

**On macOS/Linux:**
```bash
python3 -m venv .venv
source .venv/bin/activate
```

**On Windows (Command Prompt):**
```cmd
python -m venv .venv
.venv\Scripts\activate
```

### 3. Install Dependencies
Install the required packages listed in the `requirements.txt` file:
```bash
pip install --upgrade pip
pip install -r requirements.txt
```

### 4. Configure Environment Variables
Copy the sample environment file to create your active configuration:

**On macOS/Linux:**
```bash
cp .env.example .env
```

**On Windows (Command Prompt):**
```cmd
copy .env.example .env
```
#### Email Configuration (Story #18)

The realtor contact form uses Gmail SMTP to send emails. Email sending is not automatically available after cloning the repository because each developer needs to provide their own Gmail credentials.

To enable email sending, add these two entries to your local `.env` file:

```dotenv
EMAIL_HOST_USER=your_email@gmail.com
EMAIL_HOST_PASSWORD=your_google_app_password
```

- `EMAIL_HOST_USER`: The Gmail address used to send messages.
- `EMAIL_HOST_PASSWORD`: A 16-character Google App Password for that account, entered without spaces. Do not use your regular Gmail password. A Google App Password generally requires 2-Step Verification on an eligible Google account.

**Note:** Without valid credentials, the contact form cannot send real emails through Gmail SMTP. Do not commit your `.env` file or share your email credentials. Make sure `.env` is excluded by `.gitignore`.

### 5. Initialize the Database
Run the Django management commands to safely apply database migrations:
```bash
python manage.py migrate
```
### 6. Load Sample Data

Populate the CK Real Estate database with sample data:

```bash
python manage.py seed_data
```

This command runs the custom Django management command located at `listings/management/commands/seed_data.py`.

#### Reset Sample Data (Optional)

To delete existing application data and reload fresh sample data, run:

```bash
python manage.py seed_data --reset
```

**Warning:** If the reset option is configured to clear all CK Real Estate application tables, this command will delete all existing records in those tables, including records added or modified by users. Use this command only when you want to reset the application data.

**Note:** The `--reset` option must be supported by `seed_data.py`. Check the command implementation before running it.

### 7. Create an Administrative Superuser
Generate an admin account to access the built-in [Django Admin dashboard](http://127.0.0.1/admin):
```bash
python manage.py createsuperuser
```

---

## Running the Application

Start the local development web server:
```bash
python manage.py runserver
```
Once the server starts, navigate to **http://127.0.0.1/** in your web browser to view the application.

---

## Core Command Reference

| Action | Command | Description |
| :--- | :--- | :--- |
| **Start Server** | `python manage.py runserver` | Launches local development server |
| **Make Migrations** | `python manage.py makemigrations` | Generates new migration files based on model changes |
| **Migrate** | `python manage.py migrate` | Updates the database schema |
| **Load Sample Data** | `python manage.py seed_data` | Populates the database with sample application data |
| **Reset Sample Data** | `python manage.py seed_data --reset` | Resets and reloads application data, if supported |
| **Create Superuser** | `python manage.py createsuperuser` | Creates a Django administrator account |
| **Run Tests** | `python manage.py test` | Runs the internal test suite |
| **Shell Access** | `python manage.py shell` | Opens an interactive Python shell within your app context |