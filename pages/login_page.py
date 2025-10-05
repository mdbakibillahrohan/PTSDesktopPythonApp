import traceback
from tkinter import Frame, Label, Entry, Button, StringVar, Message, messagebox
from services import logged_in_user_info
from services.auth_service import login_service, save_login_token, get_user_info, is_logged_in
from utils.contants import Constant


class LoginPage(Frame):
    def __init__(self, root, navigate_to):
        super().__init__()
        self.login_button = None
        self.root = root
        self.navigate_to = navigate_to
        self.username = StringVar(value="")
        self.password = StringVar(value="")

    def create_page(self, **kwargs):

        #check is logged in or not
        if is_logged_in():
            self.navigate_to(self.root, "line_selection")
            return

        login_container = Frame(self.root, background=Constant.SECONDARY_COLOR, width=300, height=200)

        title_label = Label(login_container, text="PTS", background=Constant.SECONDARY_COLOR,
                            foreground="black", font=("Arial", 45), padx=10, pady=10)
        title_label.grid(row=0, column=0, padx=10, pady=10)

        title_description = Label(login_container, text="Production Tracking System",
                                  background=Constant.SECONDARY_COLOR, font=("Arial", 30))
        title_description.grid(row=1, column=0, padx=10, pady=10)

        username_entry = Entry(login_container, background=Constant.white_color, width=25,
                               font=("Arial", 30), justify="center", textvariable=self.username)
        username_entry.grid(row=2, column=0, padx=10, pady=10)

        password_entry = Entry(login_container, background=Constant.white_color, width=25,
                               font=("Arial", 30), justify="center", show="*", textvariable=self.password)
        password_entry.grid(row=3, column=0, padx=10, pady=10)

        self.login_button = Button(login_container, text="Login", background=Constant.SECONDARY_COLOR,
                                   foreground=Constant.white_color, font=("Arial", 25),
                                   padx=10, pady=10, command=self.login)
        self.login_button.grid(row=4, column=0, padx=10, pady=10)

        login_container.place(relx=0.5, rely=0.5, anchor="center")

    # def login(self):
    #     # self.login_button.config(text="Logging...")
    #
    #     data = login_service(self.username.get(), self.password.get())
    #
    #     if data is None:
    #         # Message.s("Could not connect to server.", "Login Error")
    #         print("Login failed")
    #     elif data.status_code == 200:
    #         # print()
    #         save_login_token(data.json()["Data"]["Token"])
    #         user_info = get_user_info()
    #         print("User info:", user_info)
    #         if user_info is None:
    #             # Messagebox.show_error("Could not connect to server.", "Login Error")
    #             print("User info not found")
    #         elif user_info.status_code == 200:
    #             logged_in_user_info.user_info = user_info.json()["Data"]
    #             self.navigate_to(self.root, "line_selection")
    #         else:
    #             # Messagebox.show_error("Could not connect to server.", "Login Error")
    #             print("User info not found")
    #     elif data.status_code == 400:
    #         try:
    #             response_json = data.json()
    #             message = response_json.get("Message", "Login failed")
    #             # Messagebox.show_error(message, "Login Failed")
    #             print("Login failed:", message)
    #             messagebox.showerror("Login Failed", message)
    #         except Exception:
    #             # Messagebox.show_error("Invalid response format.", "Login Failed")
    #             print("Login failed")
    #     else:
    #         # Messagebox.show_error("Login failed. Please try again.", "Login Failed")
    #         self.login_button.config(text="Login")

    def login(self):
        if not self.username.get().strip() or not self.password.get().strip():
            messagebox.showerror("Login Failed", "Username and password cannot be empty.")
            return

        self.login_button.config(text="Logging in...", state="disabled")
        try:
            data = login_service(self.username.get(), self.password.get())

            if data is None:
                messagebox.showerror("Login Failed", "Could not connect to the server.")
            elif data.status_code == 200:
                save_login_token(data.json()["Data"]["Token"])
                user_info = get_user_info()

                if user_info and user_info.status_code == 200:
                    logged_in_user_info.user_info = user_info.json()["Data"]
                    self.navigate_to(self.root, "line_selection")
                    return
                else:
                    messagebox.showerror("Login Failed", "Could not fetch user info.")
            elif data.status_code == 400:
                try:
                    response_json = data.json()
                    message = response_json.get("Message", "Login failed")
                    messagebox.showerror("Login Failed", message)
                except Exception:
                    messagebox.showerror("Login Failed", "Invalid response format.")
            else:
                messagebox.showerror("Login Failed", "Login failed. Please try again.")
        except Exception as e:
            traceback.print_exc()
            messagebox.showerror("Login Failed", "An unexpected error occurred.")
        finally:
            self.login_button.config(text="Login", state="normal")


