import math
from tkinter import Frame, Label, Button
import requests

from services import logged_in_user_info
from utils.contants import Constant

class LineSelectionPage(Frame):
    def __init__(self, root, navigate_to):
        super().__init__()
        self.root = root
        self.navigate_to = navigate_to

    def create_page(self, **kwargs):
        unit_id = str(logged_in_user_info.user_info["UnitId"])
        data = requests.get("https://api.hameemgroup.com:9015/api/Common/Unit/line?unitId="+unit_id+"&lineTypId=2")
        lines = data.json()
        line_selection_container = Frame(self.root, background=Constant.SECONDARY_COLOR, width=600, )
        title_label = Label(line_selection_container, text="Select Finishing Line", background=Constant.SECONDARY_COLOR, foreground="black", font=("Arial", 45),
                            padx=10)
        title_label.grid(row=0, column=0, padx=10)
        buttons_container = Frame(line_selection_container, background=Constant.SECONDARY_COLOR, width=600)

        for i in range(0, len(lines)):
            row = math.ceil((i+1)/3)-1
            col = i%3
            line_id = lines[i]["LineId"]
            line_name = lines[i]["LineName"]
            button = Button(
                buttons_container,
                text=line_name,
                background=Constant.PRIMARY_COLOR,
                foreground=Constant.white_color,
                font=("Arial", 25),
                width=15,
                height=1,
                command=lambda lid=line_id, lname=line_name: self.on_line_button_clicked(lid, lname)
            )

            # button = ttk.Button(buttons_container, text=lines[i]["LineName"],padx=5, pady=10)
            button.grid(row=row,column=col, padx=10, pady=10)

        buttons_container.grid(row=1, column=0, padx=10, pady=10)
        line_selection_container.place(relx=0.5, rely=0.5, anchor="center")

    def on_line_button_clicked(self, line_id, line_name):
        self.navigate_to(self.root, "enhanced_scanner", line_id=line_id, line_name=line_name)