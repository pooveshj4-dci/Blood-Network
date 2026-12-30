# Blood Network

### Connecting Blood Donors with Those in Need

Smart Blood Network is a web-based blood donor and blood request management system developed using Python Flask and MySQL. It provides a centralized platform to manage donor details, search for blood donors, track blood requests, and organize blood donation camps.

## Project Overview

The application simplifies blood donor management and helps users access donor information and manage blood requests through a user-friendly web interface.

## Key Features

- **User Authentication** – User registration and login.
- **Dashboard** – View and access project modules.
- **Donor Management** – Add, view, edit, and delete donor details.
- **Donor Search** – Search donors based on blood group and location.
- **Donor Availability** – Update donor availability status.
- **Blood Request Management** – Create and manage blood requests.
- **Request Tracking** – Search requests and update their status.
- **Donation Camp Management** – Add and manage donation camps.
- **Form Validation** – Validate user inputs before submission.

## Technology Stack

| Category | Technologies |
|---|---|
| Frontend | HTML, CSS, JavaScript |
| Backend | Python, Flask |
| Database | MySQL |
| Development Tools | VS Code |
| Version Control | Git, GitHub |

## Project Structure

```text
Blood-Network/
│
├── app.py
├── config.py
├── database.py
├── requirements.txt
├── .gitignore
│
├── templates/
│   ├── login.html
│   ├── register.html
│   ├── dashboard.html
│   ├── donors.html
│   ├── add_donor.html
│   ├── blood_requests.html
│   └── donation_camps.html
│
├── static/
│   ├── css/
│   ├── js/
│   └── images/
│
└── README.md
```

*Note: The structure above is a representative layout. Keep only files and folders that exist in your project.*

## Installation and Setup

### 1. Clone the Repository

```bash
git clone https://github.com/pooveshj4-dci/Blood-Network.git
```

### 2. Navigate to the Project

```bash
cd Blood-Network
```

### 3. Create a Virtual Environment

```bash
python -m venv venv
```

### 4. Activate the Virtual Environment

```bash
venv\Scripts\activate
```

### 5. Install Dependencies

```bash
pip install -r requirements.txt
```

### 6. Configure the Database

- Install and start MySQL.
- Create the `blood_network` database.
- Configure database credentials using environment variables.
- Ensure the required database tables are created.

### 7. Run the Application

```bash
python app.py
```

### 8. Open in Browser

```text
http://127.0.0.1:5000
```

## Application Modules

| Module | Description |
|---|---|
| Authentication | Registration and login |
| Dashboard | Main application overview |
| Donors | Donor information management |
| Search Donors | Search available donors |
| Blood Requests | Manage blood requirements |
| Donation Camps | Manage donation camp details |

## Future Enhancements

- Email notifications for blood requests.
- Location-based donor search.
- Improved donor matching.
- Enhanced dashboard analytics.
- Responsive user interface.

## Project Goals

- Simplify blood donor management.
- Improve blood request tracking.
- Maintain organized donor information.
- Support blood donation camp management.

## Developer

**Poovesh J**

GitHub: [pooveshj4-dci](https://github.com/pooveshj4-dci)

Project Repository: [Smart Blood Network](https://github.com/pooveshj4-dci/Blood-Network)

---

**Smart Blood Network – Making Blood Donation Management Easier.**
