from flask import Flask
from config import SECRET_KEY
from database import get_db_connection

app = Flask(__name__)
app.secret_key = SECRET_KEY


@app.route("/")
def home():
    return """
    <h1>Smart Blood Network</h1>
    <p>Welcome to Blood Donation Management System</p>
    """


@app.route("/test-db")
def test_database():
    connection = get_db_connection()

    if connection:
        connection.close()
        return "MySQL Database Connected Successfully!"

    return "Database Connection Failed!"


if __name__ == "__main__":
    app.run(debug=True)