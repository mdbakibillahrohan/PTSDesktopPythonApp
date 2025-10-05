import tkinter as tk
from pages.finishing_bulk_input.bulk_input_page import BulkInputPage
from pages.finishing_bulk_input.enhanced_scanner import EnhancedScannerApp
from pages.finishing_bulk_input.line_selection_page import LineSelectionPage
from pages.login_page import LoginPage
from utils.contants import Constant




def navigate_to(root_of, page_name, **kwargs):
    for widget in root_of.winfo_children():
        widget.destroy()
    routes = {
        "login": LoginPage(root=root_of, navigate_to=navigate_to),
        "line_selection":LineSelectionPage(root=root_of, navigate_to=navigate_to),
        "bulk_input":BulkInputPage(root=root_of, navigate_to=navigate_to),
        "enhanced_scanner":EnhancedScannerApp(root=root_of, navigate_to=navigate_to),
    }
    routes[page_name].create_page(kwargs=kwargs)



root = tk.Tk()
root.title("PTS")

root.geometry("1200x700")

root.configure(background=Constant.PRIMARY_COLOR)
root.update_idletasks()

# update_page(root, "enhanced_scanner")
navigate_to(root, "login")

root.mainloop()

