
# Import CustomTkinter for the desktop application.
import customtkinter as ctk

# Import the database initialization function.
from database import initialize_database

# Import the different application screens.
from login import LoginScreen
from register import RegisterScreen
from dashboard import DashboardScreen


# Configure the application's dark appearance.
ctk.set_appearance_mode("dark")

# Configure the default blue colour theme.
ctk.set_default_color_theme("blue")


# Main Password Manager application class.
class PasswordManager(ctk.CTk):

    def __init__(self):

        # Initialize the main application window.
        super().__init__()

        # Set the application title.
        self.title("Password Manager")

        # Configure the default application window size.
        self.geometry("1100x750")
        # Set the minimum window size to prevent content clipping.
        self.minsize(900, 700)

        # Set the main background colour.
        self.configure(fg_color="#111827")

        # Initialize the session variables.
        # No user is authenticated when the application starts.
        self.current_user = None
        self.username = None
        self.encryption_key = None

        # Track the currently displayed application screen.
        self.current_screen = None

        # Initialize the SQLite database.
        initialize_database()

        # Display the login screen on startup.
        self.show_login()

    # Remove the currently displayed screen.
    def clear_screen(self):

        if self.current_screen is not None:

            self.current_screen.destroy()

            self.current_screen = None

    # Display the login screen.
    def show_login(self):

        # Remove the previous screen.
        self.clear_screen()

        # Create the login interface.
        self.current_screen = LoginScreen(self)

        # Expand the login screen to fill the window.
        self.current_screen.pack(
            fill="both",
            expand=True
        )

    # Display the registration screen.
    def show_register(self):

        # Remove the previous screen.
        self.clear_screen()

        # Create the registration interface.
        self.current_screen = RegisterScreen(self)

        self.current_screen.pack(
            fill="both",
            expand=True
        )

    # Display the password vault dashboard.
    def show_dashboard(self):

        # Prevent access without an authenticated session.
        if (
            self.current_user is None
            or self.encryption_key is None
        ):

            self.logout()

            return

        # Remove the previous screen.
        self.clear_screen()

        # Create the password vault interface.
        self.current_screen = DashboardScreen(self)

        self.current_screen.pack(
            fill="both",
            expand=True
        )

    # End the authenticated user's session.
    def logout(self):

        # Clear the authenticated user's ID.
        self.current_user = None

        # Clear the username.
        self.username = None

        # Remove the session's encryption key reference.
        self.encryption_key = None

        # Return the user to the login screen.
        self.show_login()


# Start the application when main.py is executed directly.
if __name__ == "__main__":

    # Create an instance of the Password Manager.
    app = PasswordManager()

    # Start the graphical application's event loop.
    app.mainloop()
