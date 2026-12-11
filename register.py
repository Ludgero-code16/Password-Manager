# Import libraries for loading the custom logo.
from PIL import Image
from pathlib import Path

# Import CustomTkinter for the registration interface.
import customtkinter as ctk

# Import SQLite for database error handling.
import sqlite3

# Import message boxes.
from tkinter import messagebox

# Import database and security functions.
from database import get_connection
from security import generate_salt, hash_password


# Create the registration screen.
class RegisterScreen(ctk.CTkFrame):

    def __init__(self, app):

        # Initialize the registration frame.
        super().__init__(app, fg_color="#111827")

        self.app = app

        # Create a centered registration form.
        container = ctk.CTkFrame(
            self,
            fg_color="transparent"
        )

        container.place(
            relx=0.5,
            rely=0.5,
            anchor="center"
        )

               # Locate the custom vault logo.
        logo_path = Path(__file__).resolve().parent / "assets" / "vault_logo.png"

        # Load and resize the registration screen logo.
        self.logo = ctk.CTkImage(
            light_image=Image.open(logo_path),
            dark_image=Image.open(logo_path),
            size=(90, 90)
        )

        # Display the logo above the registration heading.
        ctk.CTkLabel(
            container,
            image=self.logo,
            text="",
            fg_color="transparent"
        ).pack(pady=(0, 15))
        
        # Display the registration heading.
        ctk.CTkLabel(
            container,
            text="Create an account",
            font=("Arial", 28, "bold"),
            text_color="#FFFFFF"
        ).pack()

        # Display the registration description.
        ctk.CTkLabel(
            container,
            text="Create your password vault",
            font=("Arial", 14),
            text_color="#94A3B8"
        ).pack(pady=(5, 25))

        # Create the username label.
        ctk.CTkLabel(
            container,
            text="Username",
            anchor="w",
            text_color="#CBD5E1"
        ).pack(fill="x")

        # Create the username input field.
        self.username = ctk.CTkEntry(
            container,
            placeholder_text="Enter your username",
            width=380,
            height=45,
            fg_color="#1F2937",
            border_color="#334155"
        )

        self.username.pack(pady=(5, 15))

        # Create the master password field.
        self.password = self.create_password_field(
            container,
            "Master password",
            "Enter your master password"
        )

        # Create the password confirmation field.
        self.confirm_password = self.create_password_field(
            container,
            "Confirm master password",
            "Confirm your master password"
        )

        # Create the registration button.
        ctk.CTkButton(
            container,
            text="Register",
            width=380,
            height=45,
            font=("Arial", 16, "bold"),
            fg_color="#2563EB",
            hover_color="#1D4ED8",
            command=self.register
        ).pack(pady=(5, 15))

        # Create navigation back to the login screen.
        bottom = ctk.CTkFrame(
            container,
            fg_color="transparent"
        )

        bottom.pack()

        ctk.CTkLabel(
            bottom,
            text="Already have an account?",
            text_color="#94A3B8"
        ).pack(side="left")

        ctk.CTkButton(
            bottom,
            text="Log in",
            width=65,
            fg_color="transparent",
            text_color="#60A5FA",
            hover_color="#1F2937",
            command=self.app.show_login
        ).pack(side="left")

        # Allow registration using the Enter key.
        self.confirm_password.bind(
            "<Return>",
            lambda event: self.register()
        )

    # Reusable function for creating password input fields.
    def create_password_field(
        self, parent, label, placeholder
    ):

        # Display the field label.
        ctk.CTkLabel(
            parent,
            text=label,
            anchor="w",
            text_color="#CBD5E1"
        ).pack(fill="x")

        # Create a container for the input and visibility button.
        frame = ctk.CTkFrame(
            parent,
            fg_color="transparent"
        )

        frame.pack(fill="x", pady=(5, 15))

        # Create a masked password input.
        entry = ctk.CTkEntry(
            frame,
            placeholder_text=placeholder,
            show="*",
            height=45,
            fg_color="#1F2937",
            border_color="#334155"
        )

        entry.pack(
            side="left",
            fill="x",
            expand=True
        )

        # Toggle between visible and hidden passwords.
        def toggle():

            if entry.cget("show") == "*":

                entry.configure(show="")
                button.configure(text="Hide")

            else:

                entry.configure(show="*")
                button.configure(text="Show")

        # Create the password visibility button.
        button = ctk.CTkButton(
            frame,
            text="Show",
            width=55,
            height=45,
            fg_color="#334155",
            command=toggle
        )

        button.pack(side="right", padx=(5, 0))

        return entry

    # Validate and register a new user.
    def register(self):

        # Retrieve the registration information.
        username = self.username.get().strip()
        password = self.password.get()
        confirm = self.confirm_password.get()

        # Ensure that all fields have been completed.
        if not username or not password or not confirm:

            messagebox.showerror(
                "Registration error",
                "Please complete all fields."
            )

            return

        # Validate the minimum username length.
        if len(username) < 3:

            messagebox.showerror(
                "Registration error",
                "Username must contain at least 3 characters."
            )

            return

        # Enforce a minimum master password length.
        if len(password) < 12:

            messagebox.showerror(
                "Registration error",
                "Master password must contain at least 12 characters."
            )

            return

        # Check that both passwords match.
        if password != confirm:

            messagebox.showerror(
                "Registration error",
                "Passwords do not match."
            )

            return

        # Generate separate authentication and encryption salts.
        auth_salt = generate_salt()
        encryption_salt = generate_salt()

        # Hash the master password before storing it.
        password_hash = hash_password(
            password,
            auth_salt
        )

        # Connect to the SQLite database.
        connection = get_connection()

        try:

            # Insert the new user into the users table.
            connection.execute("""
                INSERT INTO users (
                    username,
                    password_hash,
                    auth_salt,
                    encryption_salt
                )
                VALUES (?, ?, ?, ?)
            """, (
                username,
                password_hash,
                auth_salt,
                encryption_salt
            ))

            # Save the new account.
            connection.commit()

        # Prevent duplicate usernames.
        except sqlite3.IntegrityError:

            messagebox.showerror(
                "Registration error",
                "This username already exists."
            )

            return

        # Handle other database errors.
        except sqlite3.Error:

            messagebox.showerror(
                "Database error",
                "Unable to create account."
            )

            return

        finally:

            # Always close the database connection.
            connection.close()

        # Clear sensitive information from the input fields.
        self.password.delete(0, "end")
        self.confirm_password.delete(0, "end")

        # Inform the user that registration was successful.
        messagebox.showinfo(
            "Registration successful",
            "Your account has been created successfully."
        )

        # Return to the login screen.
        self.app.show_login()
