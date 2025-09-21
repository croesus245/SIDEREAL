# Sidereal

Sidereal is a web application built using Flask and SQLAlchemy, designed to provide personalized recommendations based on user preferences and feedback. This project utilizes a relational database (MySQL or PostgreSQL) to manage user data and item recommendations.

## Project Structure

```
sidereal/
├── app.py                # Main Flask application entry point
├── config.py             # Database configuration settings
├── models.py             # Database models using SQLAlchemy
├── routes/
│   ├── auth.py           # User authentication routes
│   └── recommender.py    # Recommendation logic and routes
├── templates/            # HTML templates for the application
│   ├── base.html         # Base template for other pages
│   ├── home.html         # Homepage template
│   ├── login.html        # Login page template
│   ├── register.html     # Registration page template
│   └── recommendations.html # Recommendations display template
├── static/               # Static files (CSS, JS, images)
│   └── style.css         # CSS styles for the application
├── requirements.txt      # Project dependencies
└── README.md             # Project documentation
```

## Setup Instructions

1. **Clone the repository:**
   ```
   git clone <repository-url>
   cd sidereal
   ```

2. **Create a virtual environment:**
   ```
   python -m venv venv
   source venv/bin/activate  # On Windows use `venv\Scripts\activate`
   ```

3. **Install dependencies:**
   ```
   pip install -r requirements.txt
   ```

4. **Configure the database:**
   - Update `config.py` with your database connection details.

5. **Run the application:**
   ```
   python app.py
   ```

6. **Access the application:**
   Open your web browser and go to `http://127.0.0.1:5000`.

## Usage

- Users can register for an account, log in, and provide feedback on recommended items.
- The application generates personalized recommendations based on user preferences and feedback.

## Contributing

Contributions are welcome! Please submit a pull request or open an issue for any suggestions or improvements.

## License

This project is licensed under the MIT License. See the LICENSE file for details.