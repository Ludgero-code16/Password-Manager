
# Password Manager

## Project Overview

The Password Manager is a desktop-based application developed
as part of a university Software Engineering group assignment.

The application allows registered users to store, retrieve,
edit, search and delete their saved credentials through a
graphical desktop interface.

## Application Features

- User registration
- Secure login authentication
- Logout functionality
- Add new passwords
- Edit existing passwords
- Delete saved passwords
- Search saved credentials
- Show and hide passwords
- Individual user password vaults
- Password hashing
- Credential encryption and decryption
- SQLite database integration
- Dark-themed desktop interface

## Technologies Used

- Python 3.13
- CustomTkinter
- SQLite
- Cryptography
- Visual Studio Code
- Git
- GitHub

## Project Structure

- main.py: Application startup and screen navigation.
- database.py: Database creation and connections.
- security.py: Password hashing and encryption.
- login.py: Login interface and authentication.
- register.py: User registration.
- dashboard.py: Password management functionality.
- password_dialog.py: Add and edit password windows.
- requirements.txt: Required Python libraries.
- .gitignore: Excludes private and unnecessary files.

## Installation

Create a Python virtual environment:

    python -m venv .venv

Install the required libraries:

    .\.venv\Scripts\python.exe -m pip install -r requirements.txt

## Running the Application

Run the following command:

    .\.venv\Scripts\python.exe main.py

The SQLite database is automatically created when the
application starts.

## Security Implementation

The application uses PBKDF2-HMAC-SHA256 with random salts
and 600,000 iterations to hash master passwords.

Fernet encryption is used to protect saved websites,
usernames, passwords and notes before database storage.

Database queries restrict credential access and modification
to the authenticated user's records.

The local database is excluded from the GitHub repository
to prevent accidental disclosure of stored information.

## Software Developer

Ludgero De Gouveia

## Developer Responsibilities

- Building the desktop application
- Application development
- Login and logout functionality
- Add, edit and delete password functionality
- Database integration
- Implementation of approved interface designs
- GitHub repository management

## Academic Purpose

This application was developed as an educational prototype
for a Software Engineering group assignment.

It has not undergone a professional security audit and
should only be used with dummy credentials.
