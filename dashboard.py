# Import libraries for displaying the custom vault logo.
from PIL import Image
from pathlib import Path

# Import CustomTkinter for the dashboard interface.
import customtkinter as ctk

# Import SQLite for database error handling.
import sqlite3

# Import message boxes for errors and confirmations.
from tkinter import messagebox

# Import InvalidToken to handle decryption failures.
from cryptography.fernet import InvalidToken

# Import the database connection function.
from database import get_connection

# Import encryption and decryption functions.
from security import encrypt_data, decrypt_data

# Import the reusable add and edit password dialog.
from password_dialog import PasswordDialog


# Create the main password vault dashboard.
class DashboardScreen(ctk.CTkFrame):

    def __init__(self, app):

        # Initialize the dashboard with a dark background.
        super().__init__(app, fg_color="#111827")

        # Store a reference to the main application.
        self.app = app

        # ==========================================
        # SIDEBAR
        # ==========================================

        # Create the navigation sidebar.
        sidebar = ctk.CTkFrame(
            self,
            width=190,
            corner_radius=0,
            fg_color="#172033"
        )

        sidebar.pack(side="left", fill="y")

        # Maintain the fixed sidebar width.
        sidebar.pack_propagate(False)

               # Locate the custom vault logo.
        logo_path = Path(__file__).resolve().parent / "assets" / "vault_logo.png"

        # Load and resize the logo to fit the dashboard sidebar.
        self.logo = ctk.CTkImage(
            light_image=Image.open(logo_path),
            dark_image=Image.open(logo_path),
            size=(140, 140)
        )

        # Display the custom logo inside the sidebar.
        ctk.CTkLabel(
            sidebar,
            image=self.logo,
            text="",
            fg_color="transparent"
        ).pack(pady=(25, 10))

        # Display the application name.
        ctk.CTkLabel(
            sidebar,
            text="Password\nManager",
            font=("Arial", 20, "bold")
        ).pack(pady=(0, 30))

        # Create the My Vault navigation button.
        ctk.CTkButton(
            sidebar,
            text="My Vault",
            height=42,
            fg_color="#2563EB",
            command=self.load_passwords
        ).pack(fill="x", padx=15)

        # Create the logout button.
        ctk.CTkButton(
            sidebar,
            text="Logout",
            height=40,
            fg_color="#B91C1C",
            hover_color="#991B1B",
            command=self.logout
        ).pack(
            side="bottom",
            fill="x",
            padx=15,
            pady=20
        )

        # Display the currently authenticated username.
        ctk.CTkLabel(
            sidebar,
            text=self.app.username,
            text_color="#94A3B8"
        ).pack(side="bottom", pady=10)

        # ==========================================
        # MAIN DASHBOARD CONTENT
        # ==========================================

        # Create the main content area.
        content = ctk.CTkFrame(
            self,
            fg_color="transparent"
        )

        content.pack(
            side="right",
            fill="both",
            expand=True,
            padx=25,
            pady=25
        )

        # Display the password vault heading.
        ctk.CTkLabel(
            content,
            text="Password Vault",
            font=("Arial", 30, "bold"),
            anchor="w"
        ).pack(fill="x")

        # Display the dashboard description.
        ctk.CTkLabel(
            content,
            text="Manage your saved passwords",
            text_color="#94A3B8",
            anchor="w"
        ).pack(fill="x", pady=(0, 25))

        # ==========================================
        # SEARCH BAR AND ADD PASSWORD BUTTON
        # ==========================================

        # Create a toolbar for search and password creation.
        toolbar = ctk.CTkFrame(
            content,
            fg_color="transparent"
        )

        toolbar.pack(fill="x", pady=(0, 20))

        # Create the search input field.
        self.search = ctk.CTkEntry(
            toolbar,
            placeholder_text="Search passwords...",
            height=42,
            fg_color="#1F2937",
            border_color="#334155"
        )

        self.search.pack(
            side="left",
            fill="x",
            expand=True,
            padx=(0, 10)
        )

        # Refresh search results whenever a key is released.
        self.search.bind(
            "<KeyRelease>",
            lambda event: self.load_passwords()
        )

        # Create the Add Password button.
        ctk.CTkButton(
            toolbar,
            text="+ Add Password",
            height=42,
            fg_color="#2563EB",
            command=self.add_password
        ).pack(side="right")

        # ==========================================
        # SAVED PASSWORD LIST
        # ==========================================

        # Create a scrollable area for saved credentials.
        self.password_list = ctk.CTkScrollableFrame(
            content,
            fg_color="#1F2937",
            corner_radius=10
        )

        self.password_list.pack(
            fill="both",
            expand=True
        )

        # Display the number of matching password entries.
        self.counter = ctk.CTkLabel(
            content,
            text="0 saved passwords",
            text_color="#94A3B8"
        )

        self.counter.pack(anchor="w", pady=10)

        # Load saved passwords when the dashboard opens.
        self.load_passwords()

    # ==========================================
    # LOAD AND SEARCH PASSWORDS
    # ==========================================

    def load_passwords(self):

        # Remove previously displayed password rows.
        for widget in self.password_list.winfo_children():

            widget.destroy()

        # Establish a database connection.
        connection = get_connection()

        try:

            # Retrieve only the authenticated user's credentials.
            # This prevents displaying other users' records.
            records = connection.execute("""
                SELECT * FROM passwords
                WHERE user_id = ?
                ORDER BY id DESC
            """, (
                self.app.current_user,
            )).fetchall()

        # Display an error if the database query fails.
        except sqlite3.Error:

            messagebox.showerror(
                "Database error",
                "Unable to load passwords."
            )

            return

        finally:

            # Close the database connection.
            connection.close()

        # Retrieve the search keyword.
        # Convert it to lowercase for case-insensitive searching.
        search_text = self.search.get().lower()

        # Initialize the matching password counter.
        count = 0

        # Process each saved password record.
        for record in records:

            try:

                # Decrypt credential information using the
                # authenticated user's encryption key.
                data = {
                    "id": record["id"],

                    "website": decrypt_data(
                        record["website"],
                        self.app.encryption_key
                    ),

                    "username": decrypt_data(
                        record["username"],
                        self.app.encryption_key
                    ),

                    "password": decrypt_data(
                        record["password"],
                        self.app.encryption_key
                    ),

                    "notes": decrypt_data(
                        record["notes"],
                        self.app.encryption_key
                    ) if record["notes"] else ""
                }

            # Handle records that cannot be decrypted.
            except InvalidToken:

                ctk.CTkLabel(
                    self.password_list,
                    text="An entry could not be decrypted.",
                    text_color="#F87171"
                ).pack(pady=10)

                # Continue processing the remaining records.
                continue

            # Filter entries by website or username.
            if (
                search_text not in data["website"].lower()
                and search_text not in data["username"].lower()
            ):

                continue

            # Display the matching password entry.
            self.create_password_row(data)

            # Increase the matching password counter.
            count += 1

        # Display a message when no matching records exist.
        if count == 0:

            ctk.CTkLabel(
                self.password_list,
                text="No matching passwords found.",
                font=("Arial", 16),
                text_color="#94A3B8"
            ).pack(pady=60)

        # Update the displayed number of matching passwords.
        self.counter.configure(
            text=f"{count} matching passwords"
        )

    # ==========================================
    # CREATE PASSWORD ROW
    # ==========================================

    def create_password_row(self, data):

        # Create a separate card for each saved credential.
        row = ctk.CTkFrame(
            self.password_list,
            fg_color="#111827",
            corner_radius=8
        )

        row.pack(fill="x", padx=8, pady=6)

        # Create the credential details section.
        details = ctk.CTkFrame(
            row,
            fg_color="transparent"
        )

        details.pack(
            side="left",
            fill="both",
            expand=True,
            padx=12,
            pady=12
        )

        # Display the website or application name.
        ctk.CTkLabel(
            details,
            text=data["website"],
            font=("Arial", 16, "bold"),
            anchor="w",
            wraplength=220
        ).pack(fill="x")

        # Display the saved username or email address.
        ctk.CTkLabel(
            details,
            text=data["username"],
            text_color="#94A3B8",
            anchor="w",
            wraplength=220
        ).pack(fill="x")

        # Display a masked password by default.
        password_label = ctk.CTkLabel(
            details,
            text="••••••••",
            text_color="#CBD5E1",
            anchor="w",
            wraplength=220
        )

        password_label.pack(fill="x")

        # Track the visibility of this password.
        visible = False

        # Toggle between visible and hidden passwords.
        def toggle():

            nonlocal visible

            visible = not visible

            # Update the displayed password.
            password_label.configure(
                text=data["password"]
                if visible else "••••••••"
            )

            # Update the button text.
            show_button.configure(
                text="Hide" if visible else "Show"
            )

        # Create a container for the action buttons.
        actions = ctk.CTkFrame(
            row,
            fg_color="transparent"
        )

        actions.pack(side="right", padx=10)

        # Create the password visibility button.
        show_button = ctk.CTkButton(
            actions,
            text="Show",
            width=55,
            fg_color="#334155",
            command=toggle
        )

        show_button.pack(side="left", padx=3)

        # Create the Edit button for this credential.
        ctk.CTkButton(
            actions,
            text="Edit",
            width=50,
            fg_color="#2563EB",
            command=lambda: self.edit_password(data)
        ).pack(side="left", padx=3)

        # Create the Delete button for this credential.
        ctk.CTkButton(
            actions,
            text="Delete",
            width=55,
            fg_color="#B91C1C",
            command=lambda: self.delete_password(data)
        ).pack(side="left", padx=3)

    # ==========================================
    # ADD PASSWORD FUNCTIONALITY
    # ==========================================

    def add_password(self):

        # Open an empty password dialog.
        PasswordDialog(
            self,
            self.save_new_password
        )

    # Encrypt and save a new password entry.
    def save_new_password(self, data):

        # Retrieve the authenticated user's encryption key.
        key = self.app.encryption_key

        # Connect to the SQLite database.
        connection = get_connection()

        try:

            # Encrypt all credential fields before storage.
            # Associate the entry with the authenticated user.
            connection.execute("""
                INSERT INTO passwords (
                    user_id,
                    website,
                    username,
                    password,
                    notes
                )
                VALUES (?, ?, ?, ?, ?)
            """, (
                self.app.current_user,
                encrypt_data(data["website"], key),
                encrypt_data(data["username"], key),
                encrypt_data(data["password"], key),
                encrypt_data(data["notes"], key)
            ))

            # Save the new record permanently.
            connection.commit()

        # Handle database insertion errors.
        except sqlite3.Error:

            messagebox.showerror(
                "Database error",
                "Unable to save password."
            )

            return False

        finally:

            # Always close the database connection.
            connection.close()

        # Refresh the dashboard to display the new entry.
        self.load_passwords()

        # Indicate that saving was successful.
        return True

    # ==========================================
    # EDIT PASSWORD FUNCTIONALITY
    # ==========================================

    def edit_password(self, data):

        # Open the password dialog with existing information.
        # Pass the selected record ID to the update function.
        PasswordDialog(
            self,
            lambda updated: self.update_password(
                data["id"], updated
            ),
            data
        )

    # Update an existing password record.
    def update_password(self, password_id, data):

        # Retrieve the current encryption key.
        key = self.app.encryption_key

        # Connect to the database.
        connection = get_connection()

        try:

            # Encrypt the updated credential information.
            # Restrict the update to the current user's record.
            connection.execute("""
                UPDATE passwords
                SET website = ?,
                    username = ?,
                    password = ?,
                    notes = ?
                WHERE id = ? AND user_id = ?
            """, (
                encrypt_data(data["website"], key),
                encrypt_data(data["username"], key),
                encrypt_data(data["password"], key),
                encrypt_data(data["notes"], key),
                password_id,
                self.app.current_user
            ))

            # Save the updated record.
            connection.commit()

        # Handle database update errors.
        except sqlite3.Error:

            messagebox.showerror(
                "Database error",
                "Unable to update password."
            )

            return False

        finally:

            # Close the database connection.
            connection.close()

        # Refresh the dashboard with the updated information.
        self.load_passwords()

        # Indicate that the update was successful.
        return True

    # ==========================================
    # DELETE PASSWORD FUNCTIONALITY
    # ==========================================

    def delete_password(self, data):

        # Request confirmation before deleting a credential.
        confirmed = messagebox.askyesno(
            "Delete Password",
            f"Delete the saved password for "
            f"{data['website']}?"
        )

        # Cancel the operation if the user selects No.
        if not confirmed:

            return

        # Establish a database connection.
        connection = get_connection()

        try:

            # Delete only the selected record belonging
            # to the authenticated user.
            connection.execute("""
                DELETE FROM passwords
                WHERE id = ? AND user_id = ?
            """, (
                data["id"],
                self.app.current_user
            ))

            # Commit the deletion to the database.
            connection.commit()

        # Handle database deletion errors.
        except sqlite3.Error:

            messagebox.showerror(
                "Database error",
                "Unable to delete password."
            )

            return

        finally:

            # Close the database connection.
            connection.close()

        # Refresh the password list after deletion.
        self.load_passwords()

    # ==========================================
    # LOGOUT FUNCTIONALITY
    # ==========================================

    def logout(self):

        # Request confirmation before ending the session.
        confirmed = messagebox.askyesno(
            "Logout",
            "Are you sure you want to log out?"
        )

        # End the session if the user confirms.
        # The main application clears the session information.
        if confirmed:

            self.app.logout()
