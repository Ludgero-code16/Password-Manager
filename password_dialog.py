
# Import CustomTkinter for the dialog interface.
import customtkinter as ctk

# Import message boxes for validation errors.
from tkinter import messagebox


# Create a reusable dialog for adding and editing passwords.
class PasswordDialog(ctk.CTkToplevel):

    def __init__(self, parent, on_save, data=None):

        # Initialize the dialog window.
        super().__init__(parent)

        # Store the callback used to save credentials.
        self.on_save = on_save

        # Existing data is provided when editing a password.
        self.data = data

        # Hide passwords by default.
        self.password_visible = False

        # Set the title according to the selected operation.
        self.title(
            "Edit Password" if data else "Add Password"
        )

        # Configure the window size and appearance.
        self.geometry("460x560")
        self.resizable(False, False)
        self.configure(fg_color="#111827")

        # Associate the dialog with the main application.
        self.transient(parent.winfo_toplevel())

        # Create the main form container.
        container = ctk.CTkFrame(
            self,
            fg_color="transparent"
        )

        container.pack(
            fill="both",
            expand=True,
            padx=30,
            pady=25
        )

        # Display the appropriate form heading.
        ctk.CTkLabel(
            container,
            text="Edit Password" if data else "Add Password",
            font=("Arial", 25, "bold")
        ).pack(pady=(0, 20))

        # Create the website input field.
        self.website = self.create_field(
            container,
            "Website / Application"
        )

        # Create the username or email input field.
        self.username = self.create_field(
            container,
            "Username / Email"
        )

        # Create the password label.
        ctk.CTkLabel(
            container,
            text="Password",
            anchor="w"
        ).pack(fill="x")

        # Create a container for the password field.
        password_frame = ctk.CTkFrame(
            container,
            fg_color="transparent"
        )

        password_frame.pack(fill="x", pady=(5, 15))

        # Create a masked password input.
        self.password = ctk.CTkEntry(
            password_frame,
            show="*",
            height=40,
            fg_color="#1F2937",
            border_color="#334155"
        )

        self.password.pack(
            side="left",
            fill="x",
            expand=True
        )

        # Create the show and hide password button.
        self.show_button = ctk.CTkButton(
            password_frame,
            text="Show",
            width=60,
            height=40,
            fg_color="#334155",
            command=self.toggle_password
        )

        self.show_button.pack(
            side="right",
            padx=(5, 0)
        )

        # Create the optional notes label.
        ctk.CTkLabel(
            container,
            text="Notes (optional)",
            anchor="w"
        ).pack(fill="x")

        # Create a multiline notes input.
        self.notes = ctk.CTkTextbox(
            container,
            height=85,
            fg_color="#1F2937",
            border_width=1,
            border_color="#334155"
        )

        self.notes.pack(fill="x", pady=(5, 20))

        # Create a container for the form buttons.
        buttons = ctk.CTkFrame(
            container,
            fg_color="transparent"
        )

        buttons.pack(fill="x")

        # Close the dialog without saving.
        ctk.CTkButton(
            buttons,
            text="Cancel",
            fg_color="#334155",
            command=self.destroy
        ).pack(side="left", expand=True, padx=5)

        # Save the entered or updated credentials.
        ctk.CTkButton(
            buttons,
            text="Save Password",
            fg_color="#2563EB",
            command=self.save
        ).pack(side="right", expand=True, padx=5)

        # Populate the fields when editing an existing entry.
        if data:

            self.website.insert(0, data["website"])
            self.username.insert(0, data["username"])
            self.password.insert(0, data["password"])
            self.notes.insert("1.0", data["notes"])

        # Wait for the dialog to become visible.
        self.wait_visibility()

        # Make the dialog modal.
        self.grab_set()

        # Set the initial focus to the website field.
        self.website.focus_set()

    # Reusable function for creating input fields.
    def create_field(self, parent, label):

        ctk.CTkLabel(
            parent,
            text=label,
            anchor="w"
        ).pack(fill="x")

        entry = ctk.CTkEntry(
            parent,
            height=40,
            fg_color="#1F2937",
            border_color="#334155"
        )

        entry.pack(fill="x", pady=(5, 15))

        return entry

    # Toggle password visibility.
    def toggle_password(self):

        self.password_visible = not self.password_visible

        self.password.configure(
            show="" if self.password_visible else "*"
        )

        self.show_button.configure(
            text="Hide" if self.password_visible else "Show"
        )

    # Validate the form and submit the credentials.
    def save(self):

        # Retrieve the entered information.
        website = self.website.get().strip()
        username = self.username.get().strip()
        password = self.password.get()
        notes = self.notes.get("1.0", "end-1c").strip()

        # Check that all mandatory fields are completed.
        if not website or not username or not password:

            messagebox.showerror(
                "Validation error",
                "Please complete all required fields.",
                parent=self
            )

            return

        # Organize the information into a dictionary.
        data = {
            "website": website,
            "username": username,
            "password": password,
            "notes": notes
        }

        # Pass the data to the appropriate database operation.
        # Close the dialog only when saving is successful.
        if self.on_save(data):

            self.destroy()
