import email

from flask import Flask
from config import SECRET_KEY
from database import get_db_connection
from flask import render_template, request, redirect, url_for, flash, session
from werkzeug.security import generate_password_hash, check_password_hash

app = Flask(__name__)
app.secret_key = SECRET_KEY
app.config["SESSION_COOKIE_HTTPONLY"] = True
app.config["SESSION_COOKIE_SAMESITE"] = "Lax"


@app.route("/")
def home():
    return render_template("index.html")

@app.route("/test-db")
def test_database():
    connection = get_db_connection()

    if connection:
        connection.close()
        return "MySQL Database Connected Successfully!"

    return "Database Connection Failed!"
@app.route("/register", methods=["GET", "POST"])
def register():

    if request.method == "POST":

        full_name = request.form["full_name"]
        email = request.form["email"]
        password = request.form["password"]

        hashed_password = generate_password_hash(password)

        connection = get_db_connection()

        if connection:
            cursor = connection.cursor()

            try:
                query = """
                    INSERT INTO users (full_name, email, password)
                    VALUES (%s, %s, %s)
                """

                cursor.execute(
                    query,
                    (full_name, email, hashed_password)
                )

                connection.commit()

                flash("Registration Successful!", "success")
                return redirect(url_for("login"))

            except Exception as e:
                connection.rollback()
                flash("Email already exists!", "danger")

            finally:
                cursor.close()
                connection.close()

        else:
            flash("Database connection failed!", "danger")

    return render_template("register.html")

@app.route("/login", methods=["GET", "POST"])
def login():

    if request.method == "POST":

        email = request.form["email"]
        password = request.form["password"]

        connection = get_db_connection()

        if connection:
            cursor = connection.cursor(dictionary=True)

            try:
                cursor.execute(
                    "SELECT * FROM users WHERE email = %s",
                    (email,)
                )

                user = cursor.fetchone()

                if user and check_password_hash(user["password"], password):
                    session.clear()
                    session["user_id"] = user["user_id"]
                    session["full_name"] = user["full_name"]
                    session["role"] = user["role"]

                    return redirect(url_for("dashboard"))

                else:
                    flash("Invalid email or password!", "danger")

            finally:
                cursor.close()
                connection.close()

        else:
            flash("Database connection failed!", "danger")

    return render_template("login.html")

@app.route("/dashboard")
def dashboard():

    if "user_id" not in session:
        return redirect(url_for("login"))

    connection = get_db_connection()

    if connection:

        cursor = connection.cursor(dictionary=True)

        try:
            # Total Donors
            cursor.execute(
                "SELECT COUNT(*) AS total FROM donors"
            )
            total_donors = cursor.fetchone()["total"]

            # Blood Group Statistics
            cursor.execute("""
                SELECT blood_group, COUNT(*) AS total
                FROM donors
                GROUP BY blood_group
                ORDER BY blood_group
            """)
            blood_group_stats = cursor.fetchall()

            # Available Donors
            cursor.execute(
                "SELECT COUNT(*) AS total FROM donors WHERE availability = TRUE"
            )
            available_donors = cursor.fetchone()["total"]

            # Total Blood Requests
            cursor.execute(
                "SELECT COUNT(*) AS total FROM blood_requests"
            )
            total_requests = cursor.fetchone()["total"]

            # Pending Requests
            cursor.execute(
                "SELECT COUNT(*) AS total FROM blood_requests WHERE request_status = 'Pending'"
            )
            pending_requests = cursor.fetchone()["total"]

            # Total Donation Camps
            cursor.execute(
                "SELECT COUNT(*) AS total FROM donation_camps"
            )
            total_camps = cursor.fetchone()["total"]

            # Upcoming Camps
            cursor.execute(
                "SELECT COUNT(*) AS total FROM donation_camps WHERE camp_status = 'Upcoming'"
            )
            upcoming_camps = cursor.fetchone()["total"]

            return render_template(
                "dashboard.html",
                full_name=session["full_name"],
                role=session["role"],
                total_donors=total_donors,
                available_donors=available_donors,
                total_requests=total_requests,
                pending_requests=pending_requests,
                total_camps=total_camps,
                upcoming_camps=upcoming_camps,
                blood_group_stats=blood_group_stats
            )

        finally:
            cursor.close()
            connection.close()

    flash("Database connection failed!", "danger")
    return redirect(url_for("login"))

    
@app.route("/logout")
def logout():

    session.clear()

    flash("You have been logged out successfully!", "success")

    return redirect(url_for("login"))

@app.route("/add-donor", methods=["GET", "POST"])
def add_donor():

    if "user_id" not in session:
        return redirect(url_for("login"))

    if request.method == "POST":

      
        full_name = request.form.get("full_name", "").strip()
        phone = request.form.get("phone", "").strip()
        email = request.form.get("email", "").strip()
        blood_group = request.form.get("blood_group", "").strip()
        date_of_birth = request.form.get("date_of_birth") or None
        last_donation_date = request.form.get("last_donation_date") or None
        city = request.form.get("city", "").strip()

        # Name Validation
        if not full_name:
            flash("Full name is required!", "danger")
            return render_template("add_donor.html")

        # Phone Validation
        if not phone.isdigit() or len(phone) != 10:
            flash("Enter a valid 10-digit phone number!", "danger")
            return render_template("add_donor.html")

        # Blood Group Validation
        valid_groups = ["A+", "A-", "B+", "B-", "AB+", "AB-", "O+", "O-"]

        if blood_group not in valid_groups:
            flash("Select a valid blood group!", "danger")
            return render_template("add_donor.html")
        if email:
            if "@" not in email or "." not in email.split("@")[-1]:
                flash("Enter a valid email address!", "danger")
                return render_template("add_donor.html")
                # Date Validation
        from datetime import date

        today = date.today()

        if date_of_birth and date.fromisoformat(date_of_birth) > today:
            flash("Date of birth cannot be in the future!", "danger")
            return render_template("add_donor.html")

        if last_donation_date and date.fromisoformat(last_donation_date) > today:
            flash("Last donation date cannot be in the future!", "danger")
            return render_template("add_donor.html")
        # City Validation
        if not city:
            flash("City is required!", "danger")
            return render_template("add_donor.html")

        connection = get_db_connection()

        if connection:
            cursor = connection.cursor()

            try:
                query = """
                    INSERT INTO donors (
                        full_name, phone, email, blood_group,
                        date_of_birth, last_donation_date, city
                    )
                    VALUES (%s, %s, %s, %s, %s, %s, %s)
                """

                values = (
                    full_name, phone, email, blood_group,
                    date_of_birth, last_donation_date, city
                )

                cursor.execute(query, values)
                connection.commit()

                flash("Donor registered successfully!", "success")
                return redirect(url_for("add_donor"))

            except Exception as e:
                connection.rollback()
                print("Donor Registration Error:", e)
                flash("Donor registration failed!", "danger")

            finally:
                cursor.close()
                connection.close()

        else:
            flash("Database connection failed!", "danger")

    return render_template("add_donor.html")
@app.route("/donors")
def donors():

    if "user_id" not in session:
        return redirect(url_for("login"))

    connection = get_db_connection()

    if connection:
        cursor = connection.cursor(dictionary=True)

        try:
            cursor.execute(
                "SELECT * FROM donors ORDER BY donor_id DESC"
            )

            donor_list = cursor.fetchall()

            return render_template(
                "donors.html",
                donors=donor_list
            )

        finally:
            cursor.close()
            connection.close()

    flash("Database connection failed!", "danger")
    return redirect(url_for("dashboard"))
@app.route("/donor-details/<int:donor_id>")
def donor_details(donor_id):

    if "user_id" not in session:
        return redirect(url_for("login"))

    connection = get_db_connection()

    if connection:
        cursor = connection.cursor(dictionary=True)

        try:
            cursor.execute(
                "SELECT * FROM donors WHERE donor_id = %s",
                (donor_id,)
            )

            donor = cursor.fetchone()

            if donor:
                return render_template(
                    "donor_details.html",
                    donor=donor
                )

            flash("Donor not found!", "danger")
            return redirect(url_for("donors"))

        finally:
            cursor.close()
            connection.close()

    flash("Database connection failed!", "danger")
    return redirect(url_for("donors"))

@app.route("/edit-donor/<int:donor_id>", methods=["GET", "POST"])
def edit_donor(donor_id):

    if "user_id" not in session:
        return redirect(url_for("login"))

    connection = get_db_connection()

    if connection:
        cursor = connection.cursor(dictionary=True)

        try:
            if request.method == "POST":

                full_name = request.form["full_name"].strip()
                phone = request.form["phone"].strip()
                email = request.form.get("email", "").strip()
                blood_group = request.form["blood_group"]
                date_of_birth = request.form.get("date_of_birth") or None
                last_donation_date = request.form.get("last_donation_date") or None
                city = request.form.get("city", "").strip()

                cursor.execute("""
                    UPDATE donors
                    SET full_name = %s,
                        phone = %s,
                        email = %s,
                        blood_group = %s,
                        date_of_birth = %s,
                        last_donation_date = %s,
                        city = %s
                    WHERE donor_id = %s
                """, (
                    full_name, phone, email or None,
                    blood_group, date_of_birth,
                    last_donation_date, city, donor_id
                ))

                connection.commit()

                flash("Donor details updated successfully!", "success")
                return redirect(url_for("donor_details", donor_id=donor_id))

            cursor.execute(
                "SELECT * FROM donors WHERE donor_id = %s",
                (donor_id,)
            )

            donor = cursor.fetchone()

            if donor:
                return render_template(
                    "edit_donor.html",
                    donor=donor
                )

            flash("Donor not found!", "danger")
            return redirect(url_for("donors"))

        finally:
            cursor.close()
            connection.close()

    flash("Database connection failed!", "danger")
    return redirect(url_for("donors"))

@app.route("/delete-donor/<int:donor_id>", methods=["POST"])
def delete_donor(donor_id):

    if "user_id" not in session:
        return redirect(url_for("login"))

    connection = get_db_connection()

    if connection:
        cursor = connection.cursor()

        try:
            cursor.execute(
                "DELETE FROM donors WHERE donor_id = %s",
                (donor_id,)
            )

            connection.commit()

            if cursor.rowcount > 0:
                flash("Donor deleted successfully!", "success")
            else:
                flash("Donor not found!", "danger")

        except Exception as e:
            connection.rollback()
            print("Delete Donor Error:", e)
            flash("Unable to delete donor!", "danger")

        finally:
            cursor.close()
            connection.close()

        return redirect(url_for("donors"))

    flash("Database connection failed!", "danger")
    return redirect(url_for("donors"))

@app.route("/search-donors", methods=["GET", "POST"])
def search_donors():

    if "user_id" not in session:
        return redirect(url_for("login"))

    donor_list = []

    if request.method == "POST":

        blood_group = request.form["blood_group"]
        city = request.form.get("city", "").strip()

        connection = get_db_connection()

        if connection:
            cursor = connection.cursor(dictionary=True)

            try:
                query = """
                    SELECT * FROM donors
                    WHERE blood_group = %s
                    AND availability = TRUE
                """

                values = [blood_group]

                if city:
                    query += " AND city LIKE %s"
                    values.append("%" + city + "%")

                query += " ORDER BY donor_id DESC"

                cursor.execute(query, tuple(values))
                donor_list = cursor.fetchall()

            finally:
                cursor.close()
                connection.close()

    return render_template(
        "search_donors.html",
        donors=donor_list
    )
@app.route("/update-availability/<int:donor_id>", methods=["POST"])
def update_availability(donor_id):

    if "user_id" not in session:
        return redirect(url_for("login"))

    availability = request.form.get("availability")

    if availability not in ["0", "1"]:
        flash("Invalid availability status!", "danger")
        return redirect(url_for("donors"))

    connection = get_db_connection()

    if connection:
        cursor = connection.cursor()

        try:
            cursor.execute(
                """
                UPDATE donors
                SET availability = %s
                WHERE donor_id = %s
                """,
                (int(availability), donor_id)
            )

            connection.commit()
            flash("Donor availability updated successfully!", "success")

        except Exception as e:
            connection.rollback()
            print("Availability Update Error:", e)
            flash("Unable to update availability!", "danger")

        finally:
            cursor.close()
            connection.close()

    return redirect(url_for("donors"))
@app.route("/add-request", methods=["GET", "POST"])
def add_request():

    if "user_id" not in session:
        return redirect(url_for("login"))

    if request.method == "POST":

        
        patient_name = request.form.get("patient_name", "").strip()
        blood_group = request.form.get("blood_group", "").strip()
        units_required = request.form.get("units_required", "").strip()
        hospital_name = request.form.get("hospital_name", "").strip()
        city = request.form.get("city", "").strip()
        contact_number = request.form.get("contact_number", "").strip()

        # Patient Name Validation
        if not patient_name:
            flash("Patient name is required!", "danger")
            return render_template("add_request.html")

        # Blood Group Validation
        valid_groups = ["A+", "A-", "B+", "B-", "AB+", "AB-", "O+", "O-"]

        if blood_group not in valid_groups:
            flash("Select a valid blood group!", "danger")
            return render_template("add_request.html")

        # Units Required Validation
        if not units_required.isdigit() or int(units_required) <= 0:
            flash("Enter a valid number of blood units!", "danger")
            return render_template("add_request.html")

        units_required = int(units_required)

        # Hospital Name Validation
        if not hospital_name:
            flash("Hospital name is required!", "danger")
            return render_template("add_request.html")

        # City Validation
        if not city:
            flash("City is required!", "danger")
            return render_template("add_request.html")

        # Contact Number Validation
        if not contact_number.isdigit() or len(contact_number) != 10:
            flash("Enter a valid 10-digit contact number!", "danger")
            return render_template("add_request.html")

        connection = get_db_connection()

        if connection:
            cursor = connection.cursor()

            try:
                query = """
                    INSERT INTO blood_requests (
                        patient_name, blood_group, units_required,
                        hospital_name, city, contact_number
                    )
                    VALUES (%s, %s, %s, %s, %s, %s)
                """

                values = (
                    patient_name, blood_group, units_required,
                    hospital_name, city, contact_number
                )

                cursor.execute(query, values)
                connection.commit()

                flash("Blood request submitted successfully!", "success")
                return redirect(url_for("add_request"))

            except Exception as e:
                connection.rollback()
                print("Blood Request Error:", e)
                flash("Unable to submit blood request!", "danger")

            finally:
                cursor.close()
                connection.close()

        else:
            flash("Database connection failed!", "danger")

    return render_template("add_request.html")

@app.route("/blood-requests")
def blood_requests():

    if "user_id" not in session:
        return redirect(url_for("login"))

    connection = get_db_connection()

    if connection:
        cursor = connection.cursor(dictionary=True)

        try:
            cursor.execute(
                """
                SELECT * FROM blood_requests
                ORDER BY request_id DESC
                """
            )

            request_list = cursor.fetchall()

            return render_template(
                "blood_requests.html",
                requests=request_list
            )

        finally:
            cursor.close()
            connection.close()

    flash("Database connection failed!", "danger")
    return redirect(url_for("dashboard"))

@app.route("/search-requests", methods=["GET", "POST"])
def search_requests():

    if "user_id" not in session:
        return redirect(url_for("login"))

    request_list = []

    if request.method == "POST":

        blood_group = request.form.get("blood_group", "").strip()
        city = request.form.get("city", "").strip()

        connection = get_db_connection()

        if connection:
            cursor = connection.cursor(dictionary=True)

            try:
                query = """
                    SELECT * FROM blood_requests
                    WHERE blood_group = %s
                """

                values = [blood_group]

                if city:
                    query += " AND city LIKE %s"
                    values.append("%" + city + "%")

                query += " ORDER BY request_id DESC"

                cursor.execute(query, tuple(values))
                request_list = cursor.fetchall()

            finally:
                cursor.close()
                connection.close()

    return render_template(
        "search_requests.html",
        requests=request_list
    )

@app.route("/add-camp", methods=["GET", "POST"])
def add_camp():

    if "user_id" not in session:
        return redirect(url_for("login"))

    if request.method == "POST":

      
        camp_name = request.form.get("camp_name", "").strip()
        location = request.form.get("location", "").strip()
        camp_date = request.form.get("camp_date", "").strip()
        organizer = request.form.get("organizer", "").strip()
        contact_number = request.form.get("contact_number", "").strip()

        # Camp Name Validation
        if not camp_name:
            flash("Camp name is required!", "danger")
            return render_template("add_camp.html")

        # Location Validation
        if not location:
            flash("Camp location is required!", "danger")
            return render_template("add_camp.html")

        # Camp Date Validation
        from datetime import date

        if not camp_date:
            flash("Camp date is required!", "danger")
            return render_template("add_camp.html")

        if date.fromisoformat(camp_date) < date.today():
            flash("Camp date cannot be in the past!", "danger")
            return render_template("add_camp.html")

        # Organizer Validation
        if not organizer:
            flash("Organizer name is required!", "danger")
            return render_template("add_camp.html")

        # Contact Number Validation
        if not contact_number.isdigit() or len(contact_number) != 10:
            flash("Enter a valid 10-digit contact number!", "danger")
            return render_template("add_camp.html")

        connection = get_db_connection()


        if connection:
            cursor = connection.cursor()

            try:
                cursor.execute(
                    """
                    INSERT INTO donation_camps
                    (camp_name, location, camp_date, organizer, contact_number)
                    VALUES (%s, %s, %s, %s, %s)
                    """,
                    (camp_name, location, camp_date, organizer, contact_number)
                )

                connection.commit()

                flash("Donation Camp Added Successfully!", "success")

                return redirect(url_for("dashboard"))

            finally:
                cursor.close()
                connection.close()

        flash("Database connection failed!", "danger")

    return render_template("add_camp.html")
@app.route("/donation-camps")
def donation_camps():

    if "user_id" not in session:
        return redirect(url_for("login"))

    connection = get_db_connection()

    if connection:
        cursor = connection.cursor(dictionary=True)

        try:
            cursor.execute(
                """
                SELECT * FROM donation_camps
                ORDER BY camp_id DESC
                """
            )

            camps = cursor.fetchall()

            return render_template(
                "donation_camps.html",
                camps=camps
            )

        finally:
            cursor.close()
            connection.close()

    flash("Database connection failed!", "danger")
    return redirect(url_for("dashboard"))
@app.route("/update-camp-status/<int:camp_id>", methods=["POST"])
def update_camp_status(camp_id):

    if "user_id" not in session:
        return redirect(url_for("login"))

    camp_status = request.form["camp_status"]

    allowed_status = ["Upcoming", "Completed", "Cancelled"]

    if camp_status not in allowed_status:
        flash("Invalid camp status!", "danger")
        return redirect(url_for("donation_camps"))

    connection = get_db_connection()

    if connection:
        cursor = connection.cursor()

        try:
            cursor.execute(
                """
                UPDATE donation_camps
                SET camp_status = %s
                WHERE camp_id = %s
                """,
                (camp_status, camp_id)
            )

            connection.commit()

            flash("Donation Camp Status Updated Successfully!", "success")

        finally:
            cursor.close()
            connection.close()

    else:
        flash("Database connection failed!", "danger")

    return redirect(url_for("donation_camps"))
@app.route("/update-request-status/<int:request_id>", methods=["POST"])
def update_request_status(request_id):

    if "user_id" not in session:
        return redirect(url_for("login"))

    request_status = request.form["request_status"]

    allowed_status = ["Pending", "Completed", "Cancelled"]

    if request_status not in allowed_status:
        flash("Invalid request status!", "danger")
        return redirect(url_for("blood_requests"))

    connection = get_db_connection()

    if connection:
        cursor = connection.cursor()

        try:
            cursor.execute(
                """
                UPDATE blood_requests
                SET request_status = %s
                WHERE request_id = %s
                """,
                (request_status, request_id)
            )

            connection.commit()

            flash("Blood Request Status Updated Successfully!", "success")

        finally:
            cursor.close()
            connection.close()

    else:
        flash("Database connection failed!", "danger")

    return redirect(url_for("blood_requests"))

if __name__ == "__main__":
    app.run(debug=True)