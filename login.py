# Import Pillow to load the custom vault logo.
from PIL import Image

# Import Path to locate the assets folder.
from pathlib import Path

# Import CustomTkinter for the graphical user interface.
import customtkinter as ctk

# Import message boxes for displaying errors.
from tkinter import messagebox

# Import the database connection function.
from database import get_connection

# Import authentication and encryption functions.
from security import verify_password, generate_encryption_key


# Create the login screen.
class LoginScreen(ctk.CTkFrame):

    def __init__(self, app):

        # Initialize the frame with a dark background.
        super().__init__(app, fg_color="#111827")

        # Store a reference to the main application.
        self.app = app

        # Hide the admin password by default.
        self.password_visible = False

        # Create a centered container for the login form.
        container = ctk.CTkFrame(
            self,
            fg_color="transparent",
            width=380
        )

        container.place(
            relx=0.5,
            rely=0.5,
            anchor="center"
        )

               # Locate the custom vault logo in the assets folder.
        logo_path = Path(__file__).resolve().parent / "assets" / "vault_logo.png"

        # Load the logo and configure its display size.
        self.logo = ctk.CTkImage(
            light_image=Image.open(logo_path),
            dark_image=Image.open(logo_path),
            size=(130, 130)
        )

        # Display the custom logo above the login heading.
        ctk.CTkLabel(
            container,
            image=self.logo,
            text="",
            fg_color="transparent"
        ).pack(pady=(0, 15))

        # Display the login heading.
        ctk.CTkLabel(
            container,
            text="Welcome back",
            font=("Arial", 28, "bold"),
            text_color="#FFFFFF"
        ).pack()

        # Display a short description.
        ctk.CTkLabel(
            container,
            text="Log in to access your password vault",
            font=("Arial", 14),
            text_color="#94A3B8"
        ).pack(pady=(5, 30))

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

        # Create the admin password label.
        ctk.CTkLabel(
            container,
            text="Admin password",
            anchor="w",
            text_color="#CBD5E1"
        ).pack(fill="x")

        # Create a container for the password and visibility button.
        password_frame = ctk.CTkFrame(
            container,
            fg_color="transparent"
        )

        password_frame.pack(fill="x", pady=(5, 20))

        # Create the password input with hidden characters.
        self.password = ctk.CTkEntry(
            password_frame,
            placeholder_text="Enter your admin password",
            show="*",
            height=45,
            fg_color="#1F2937",
            border_color="#334155"
        )

        self.password.pack(
            side="left",
            fill="x",
            expand=True
        )

        # Allow users to show or hide their password.
        self.visibility_button = ctk.CTkButton(
            password_frame,
            text="Show",
            width=55,
            height=45,
            fg_color="#334155",
            command=self.toggle_password
        )

        self.visibility_button.pack(
            side="right",
            padx=(5, 0)
        )

        # Create the login button.
        ctk.CTkButton(
            container,
            text="Log in",
            width=380,
            height=45,
            font=("Arial", 16, "bold"),
            fg_color="#2563EB",
            hover_color="#1D4ED8",
            command=self.login
        ).pack(pady=(0, 20))

        # Create the registration navigation section.
        bottom = ctk.CTkFrame(
            container,
            fg_color="transparent"
        )

        bottom.pack()

        ctk.CTkLabel(
            bottom,
            text="Don't have an account?",
            text_color="#94A3B8"
        ).pack(side="left")

        # Navigate to the registration screen.
        ctk.CTkButton(
            bottom,
            text="Register",
            width=75,
            fg_color="transparent",
            text_color="#60A5FA",
            hover_color="#1F2937",
            command=self.app.show_register
        ).pack(side="left")

        # Allow users to log in by pressing Enter.
        self.password.bind(
            "<Return>",
            lambda event: self.login()
        )

    # Change the visibility of the admin password.
    def toggle_password(self):

        self.password_visible = not self.password_visible

        self.password.configure(
            show="" if self.password_visible else "*"
        )

        self.visibility_button.configure(
            text="Hide" if self.password_visible else "Show"
        )

    # Authenticate the user.
    def login(self):

        # Retrieve the entered credentials.
        username = self.username.get().strip()
        password = self.password.get()

        # Check that both fields have been completed.
        if not username or not password:

            messagebox.showerror(
                "Login error",
                "Please enter your username and admin password."
            )

            return

        # Connect to the database.
        connection = get_connection()

        try:

            # Retrieve the user using a parameterized SQL query.
            user = connection.execute(
                "SELECT * FROM users WHERE username = ?",
                (username,)
            ).fetchone()

        finally:

            # Close the database connection.
            connection.close()

        # Reject unknown usernames or incorrect passwords.
        if user is None or not verify_password(
            password,
            user["auth_salt"],
            user["password_hash"]
        ):

            messagebox.showerror(
                "Login failed",
                "Invalid username or admin password."
            )

            return

        # Derive the user's encryption key.
        key = generate_encryption_key(
            password,
            user["encryption_salt"]
        )

        # Clear the admin password input field.
        self.password.delete(0, "end")

        # Store the authenticated session information.
        self.app.current_user = user["id"]
        self.app.username = user["username"]
        self.app.encryption_key = key

        # Navigate to the password vault dashboard.
        self.app.show_dashboard()
