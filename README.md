# Online Complaint Management System (ResolveHub)

A full-stack web application built with **Django 6.1**, **Bootstrap 5**, and **Django REST Framework** that streamlines complaint registration, real-time tracking, and staff resolution.

---

## Features

- **User Authentication & Recovery:** Secure registration, login, logout, and real-time **Forgot Password** via Gmail SMTP.
- **Complaint Registration:** Users can submit complaints with categories and upload supporting evidence/attachments.
- **Unique Tracking ID:** Automatically generates a unique tracking ID (e.g., `CMP-XXXXXX`) for every complaint.
- **CRUD Operations:** Users can view their dashboard and edit or delete complaints while they are in `Pending` status.
- **Staff Resolution Panel:** Role-based access (`is_staff`) for officers to review evidence, update statuses (`Pending`, `In Progress`, `Resolved`, `Rejected`), and post resolution remarks.
- **REST API:** Public JSON API endpoint (`/api/track/<tracking_id>/`) built with Django REST Framework to fetch complaint status and update history.
- **Admin Dashboard:** Built-in Django Admin panel for managing categories, users, staff roles, and complaints.

---

## Tech Stack

- **Backend:** Python, Django 6.1, Django REST Framework (DRF)
- **Frontend:** HTML5, CSS3, Bootstrap 5, JavaScript
- **Database:** SQLite (default)
- **Email Service:** Gmail SMTP (for password reset)

---

## Local Setup & Installation

1. **Clone the repository:**
   ```bash
   git clone [https://github.com/Divyanshtank/online-complaint-management-system.git](https://github.com/Divyanshtank/online-complaint-management-system.git)
   cd online-complaint-management-system
