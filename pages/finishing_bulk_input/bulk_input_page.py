from tkinter import Frame, Label, Button
from tkinter.font import Font

from utils.contants import Constant

class BulkInputPage:
    def __init__(self, root, navigate_to):
        super().__init__()
        self.root = root
        self.navigate_to = navigate_to

    def create_page(self, **kwargs):
        bulk_input_page_container = Frame(self.root, background=Constant.SECONDARY_COLOR)

        header = self.create_header(bulk_input_page_container)
        header.pack(side="top", fill="x", expand=True, anchor="n")

        bulk_input_page_container.pack(side="top", fill="both", expand=True)

    def create_header(self, parent_container):
        # Header container
        header = Frame(parent_container, background=Constant.PRIMARY_COLOR, height=3)
        header.grid_columnconfigure(0, weight=1)  # left expands
        header.grid_columnconfigure(1, weight=0)  # right stays fixed

        # Left label
        left_panel = Label(
            header,
            text="😒 | Rohan",
            background=Constant.PRIMARY_COLOR,
            foreground=Constant.SECONDARY_COLOR,
            font=Font(size=18)
        )
        left_panel.grid(row=0, column=0, sticky="w", padx=10)

        # Right panel
        right_panel = Frame(header, background=Constant.PRIMARY_COLOR)
        back_button = Button(
            right_panel,
            text="Back",
            font=Font(size=18),
            background=Constant.SECONDARY_COLOR,
            foreground=Constant.PRIMARY_COLOR
        )
        back_button.pack()

        # Align right_panel to right side of the header
        right_panel.grid(row=0, column=1, sticky="e", padx=10)

        return header
