import tkinter as tk
from tkinter import ttk, Frame, Label, Button
from tkinter.font import Font
import time
import threading
import logging
import requests
from uhf.reader import GClient, MsgBaseInventoryEpc, EnumG, LogBaseEpcInfo, MsgBaseStop, LogBaseEpcOver
from services import logged_in_user_info
from services.auth_service import remove_login_token
from services.finishing.finishing_bulk_input import finishing_input_with_rfid, get_finishing_bulk_hourly_input_summary, get_finishing_bulk_style_wise_input_summary
from utils.contants import Constant

# Configure logging
logging.basicConfig(filename="scanner.log", level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s")

class MetricCard:
    def __init__(self, parent, title, value, color, icon="📊"):
        self.frame = Frame(parent, bg=Constant.CARD_COLOR, relief="raised", bd=2)
        self.value_var = value
        header_frame = Frame(self.frame, bg=Constant.CARD_COLOR)
        header_frame.pack(fill="x", padx=15, pady=(15, 5))
        icon_label = Label(header_frame, text=icon, bg=Constant.CARD_COLOR, fg=color, font=Font(size=16))
        icon_label.pack(side="left")
        title_label = Label(header_frame, text=title, bg=Constant.CARD_COLOR, fg=Constant.TEXT_COLOR, font=Font(size=12, weight="bold"))
        title_label.pack(side="left", padx=(10, 0))
        self.value_label = Label(self.frame, textvariable=self.value_var, bg=Constant.CARD_COLOR, fg=color, font=Font(size=32, weight="bold"))
        self.value_label.pack(pady=(0, 15))

    def update_value(self, new_value):
        self.value_var.set(str(new_value))

class DataTable:
    def __init__(self, parent):
        self.parent = parent
        self.current_tab = "Summary"
        self.notebook = ttk.Notebook(parent)
        style = ttk.Style()
        style.theme_use('default')
        style.configure('TNotebook', background=Constant.PRIMARY_COLOR, borderwidth=0)
        style.configure('TNotebook.Tab', background=Constant.CARD_COLOR, foreground=Constant.TEXT_COLOR, padding=[12, 8], borderwidth=1, relief='raised')
        style.map('TNotebook.Tab', background=[('selected', Constant.ACCENT_COLOR), ('active', Constant.SECONDARY_COLOR)])
        self.summary_frame = Frame(self.notebook, bg=Constant.PRIMARY_COLOR)
        self.hourly_frame = Frame(self.notebook, bg=Constant.PRIMARY_COLOR)
        self.style_frame = Frame(self.notebook, bg=Constant.PRIMARY_COLOR)
        self.notebook.add(self.summary_frame, text="Summary")
        self.notebook.add(self.hourly_frame, text="Hourly")
        self.notebook.add(self.style_frame, text="Style Wise")
        self.create_summary_table()
        self.create_hourly_table()
        self.create_style_table()
        self.notebook.pack(fill="both", expand=True, padx=10, pady=10)

    def create_summary_table(self):
        style = ttk.Style()
        style.configure("Treeview", background=Constant.CARD_COLOR, foreground=Constant.TEXT_COLOR, fieldbackground=Constant.CARD_COLOR, borderwidth=0)
        style.configure("Treeview.Heading", background=Constant.SECONDARY_COLOR, foreground=Constant.TEXT_COLOR, font=Font(weight="bold"), relief='flat')
        columns = ("GmtBarcode1", "StyleId", "Color", "Size", "CreatedAt")
        self.tree = ttk.Treeview(self.summary_frame, columns=columns, show="headings", height=15)
        self.tree.heading("GmtBarcode1", text="Barcode")
        self.tree.heading("StyleId", text="Style ID")
        self.tree.heading("Color", text="Color")
        self.tree.heading("Size", text="Size")
        self.tree.heading("CreatedAt", text="Created At")
        self.tree.column("GmtBarcode1", width=150, anchor="center")
        self.tree.column("StyleId", width=100, anchor="center")
        self.tree.column("Color", width=150, anchor="center")
        self.tree.column("Size", width=100, anchor="center")
        self.tree.column("CreatedAt", width=200, anchor="center")
        scrollbar = ttk.Scrollbar(self.summary_frame, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)
        self.tree.pack(side="left", fill="both", expand=True, padx=(10, 0), pady=10)
        scrollbar.pack(side="right", fill="y", pady=10)

    def create_hourly_table(self):
        style = ttk.Style()
        style.configure("Treeview", background=Constant.CARD_COLOR, foreground=Constant.TEXT_COLOR, fieldbackground=Constant.CARD_COLOR, borderwidth=0)
        style.configure("Treeview.Heading", background=Constant.SECONDARY_COLOR, foreground=Constant.TEXT_COLOR, font=Font(weight="bold"), relief='flat')
        columns = ("Hour", "Count")
        self.tree_hourly = ttk.Treeview(self.hourly_frame, columns=columns, show="headings", height=15)
        self.tree_hourly.heading("Hour", text="Hour")
        self.tree_hourly.heading("Count", text="Count")
        self.tree_hourly.column("Hour", width=200, anchor="center")
        self.tree_hourly.column("Count", width=200, anchor="center")
        scrollbar = ttk.Scrollbar(self.hourly_frame, orient="vertical", command=self.tree_hourly.yview)
        self.tree_hourly.configure(yscrollcommand=scrollbar.set)
        self.tree_hourly.pack(side="left", fill="both", expand=True, padx=(10, 0), pady=10)
        scrollbar.pack(side="right", fill="y", pady=10)

    def create_style_table(self):
        style = ttk.Style()
        style.configure("Treeview", background=Constant.CARD_COLOR, foreground=Constant.TEXT_COLOR, fieldbackground=Constant.CARD_COLOR, borderwidth=0)
        style.configure("Treeview.Heading", background=Constant.SECONDARY_COLOR, foreground=Constant.TEXT_COLOR, font=Font(weight="bold"), relief='flat')
        columns = ("PoCode", "Dcd", "BuyerName", "StyleNo", "Color", "Size", "Quantity")
        self.tree_style = ttk.Treeview(self.style_frame, columns=columns, show="headings", height=15)
        self.tree_style.heading("PoCode", text="PO Code")
        self.tree_style.heading("Dcd", text="DCD")
        self.tree_style.heading("BuyerName", text="Buyer")
        self.tree_style.heading("StyleNo", text="Style No")
        self.tree_style.heading("Color", text="Color")
        self.tree_style.heading("Size", text="Size")
        self.tree_style.heading("Quantity", text="Quantity")
        for col in columns:
            self.tree_style.column(col, width=150, anchor="center")
        scrollbar = ttk.Scrollbar(self.style_frame, orient="vertical", command=self.tree_style.yview)
        self.tree_style.configure(yscrollcommand=scrollbar.set)
        self.tree_style.pack(side="left", fill="both", expand=True, padx=(10, 0), pady=10)
        scrollbar.pack(side="right", fill="y", pady=10)

    def update_summary_table(self, garments):
        self.tree.delete(*self.tree.get_children())
        for item in garments:
            values = (
                item.get('GmtBarcode1', ''),
                item.get('StyleId', ''),
                item.get('Color', ''),
                item.get('Size', ''),
                item.get('CreatedAt', '')
            )
            self.tree.insert("", "end", values=values)

    def update_hourly_table(self, hourly_data):
        self.tree_hourly.delete(*self.tree_hourly.get_children())
        for item in hourly_data:
            self.tree_hourly.insert("", "end", values=(item.get('HourNo', ''), item.get('InputQty', 0)))

    def update_style_table(self, style_data):
        self.tree_style.delete(*self.tree_style.get_children())
        for item in style_data:
            values = (
                item.get('PoCode', ''),
                item.get('Dcd', ''),
                item.get('BuyerName', ''),
                item.get('StyleNo', ''),
                item.get('Color', ''),
                item.get('Size', ''),
                item.get('Quantity', 0)
            )
            self.tree_style.insert("", "end", values=values)

class EnhancedScannerApp:
    def __init__(self, root, navigate_to=None):
        self.gclient = GClient()
        self.status_text = tk.StringVar(value="")
        self.root = root
        self.navigate_to = navigate_to
        self.root.title("Enhanced PTS Input System")
        self.root.geometry("1400x900")
        self.root.configure(bg=Constant.PRIMARY_COLOR)
        self.total_scanned = tk.StringVar(value="0")
        self.hourly_scanned = tk.StringVar(value="0")
        self.current_batch = tk.StringVar(value="0")
        self.is_scanning = True
        self.line_id = 0
        self.line_name = ""
        self.unique_epcs = set()
        self.garments = []  # Store garment details from server
        self.batch_interval = 10000  # 10 seconds for pushing data
        self.summary_interval = 60000  # 1 minute for fetching summaries
        self.last_hour_reset = time.time()

    def create_page(self, **kwargs):
        self.line_id = int(kwargs["kwargs"]["line_id"]) if "kwargs" in kwargs else 0
        self.line_name = str(kwargs["kwargs"]["line_name"]) if "kwargs" in kwargs else ""
        self.create_header()
        self.create_status_bar()
        self.create_metrics_dashboard()
        self.create_main_content()
        self.start_scanning()
        self.schedule_server_push()
        self.schedule_summary_fetch()
        # self.schedule_hourly_reset()

    def schedule_server_push(self):
        if self.is_scanning:
            self.push_data_to_server()
            self.root.after(self.batch_interval, self.schedule_server_push)

    def schedule_summary_fetch(self):
        self.fetch_summaries()
        self.root.after(self.summary_interval, self.schedule_summary_fetch)

    # def schedule_hourly_reset(self):
    #     if time.time() - self.last_hour_reset >= 3600:
    #         self.hourly_scanned.set("0")
    #         self.last_hour_reset = time.time()
    #     self.root.after(60000, self.schedule_hourly_reset)

    def fetch_summaries(self):
        def fetch():
            try:
                date = time.strftime("%Y-%m-%d")
                # Fetch hourly summary
                res_hourly = get_finishing_bulk_hourly_input_summary(date, self.line_id)
                if res_hourly.status_code == 200:
                    data = res_hourly.json()
                    if data.get('Success', False):
                        hourly_data = data.get('HourlyData', [])
                        total_qty = data.get('TotalQty', 0)
                        logging.info(f"Fetched hourly summary: {len(hourly_data)} hours, total {total_qty}")
                        self.root.after(0, self.update_hourly_metrics, hourly_data, total_qty)
                    else:
                        logging.error(f"Hourly summary failed: {data.get('Message', 'Unknown error')}")
                        self.root.after(0, lambda: self.status_text.set(f"⚠️ Hourly summary error: {data.get('Message', 'Unknown error')}"))
                else:
                    logging.error(f"Hourly summary HTTP error: {res_hourly.status_code}")
                    self.root.after(0, lambda: self.status_text.set(f"⚠️ Hourly summary HTTP error: {res_hourly.status_code}"))

                # Fetch style-wise summary
                res_style = get_finishing_bulk_style_wise_input_summary(date, self.line_id)
                if res_style.status_code == 200:
                    data = res_style.json()
                    if data.get('Success', False):
                        style_data = data.get('Data', [])
                        logging.info(f"Fetched style-wise summary: {len(style_data)} items")
                        self.root.after(0, self.data_table.update_style_table, style_data)
                    else:
                        logging.error(f"Style-wise summary failed: {data.get('Message', 'Unknown error')}")
                        self.root.after(0, lambda: self.status_text.set(f"⚠️ Style-wise summary error: {data.get('Message', 'Unknown error')}"))
                else:
                    logging.error(f"Style-wise summary HTTP error: {res_style.status_code}")
                    self.root.after(0, lambda: self.status_text.set(f"⚠️ Style-wise summary HTTP error: {res_style.status_code}"))
            except requests.exceptions.RequestException as e:
                logging.error(f"Network error fetching summaries: {e}")
                self.root.after(0, lambda: self.status_text.set(f"⚠️ Network error: {str(e)}"))

        threading.Thread(target=fetch, daemon=True).start()

    def update_hourly_metrics(self, hourly_data, total_qty):
        self.data_table.update_hourly_table(hourly_data)
        self.total_scanned.set(str(total_qty))
        # current_hour = datetime.datetime.now().hour
        # this_hour_qty = 0
        # for item in hourly_data:
        #     if int(item.get('HourNo', -1)) == current_hour:
        #         this_hour_qty = item.get('InputQty', 0)
        #         break
        if len(hourly_data) > 0:
            self.hourly_scanned.set(str(hourly_data[0].get('InputQty', 0)))

    def push_data_to_server(self):
        if not self.unique_epcs:
            return

        def send_data():
            try:
                copy_of_unique_epcs = list(self.unique_epcs)
                response = finishing_input_with_rfid(
                    line_id=self.line_id,
                    is_forced=False,
                    rf_ids=copy_of_unique_epcs,
                    gmt_ids=None
                )
                if response.status_code == 200:
                    data = response.json()
                    # Assuming Success field exists; adjust if necessary
                    if data.get('Success', True):  # Fallback to True if Success not present
                        garments = data.get('garments', [])
                        existing_inputs = data.get('existingInputs', [])
                        logging.info(f"Sent {len(copy_of_unique_epcs)} EPCs, received {len(garments)} garments, {len(existing_inputs)} existing inputs")
                        self.root.after(0, self.clear_batch_after_success, copy_of_unique_epcs, garments, existing_inputs)
                    else:
                        logging.error(f"Server error: {data.get('Message', 'Unknown error')}")
                        self.root.after(0, lambda: self.status_text.set(f"⚠️ Server error: {data.get('Message', 'Unknown error')}"))
                else:
                    logging.error(f"Server HTTP error: {response.status_code}")
                    self.root.after(0, lambda: self.status_text.set(f"⚠️ Server HTTP error: {response.status_code}"))
            except requests.exceptions.RequestException as e:
                logging.error(f"Network error sending EPCs: {e}")
                self.root.after(0, lambda: self.status_text.set(f"⚠️ Network error: {str(e)}"))

        threading.Thread(target=send_data, daemon=True).start()

    def clear_batch_after_success(self, sent_epcs, garments, existing_inputs):
        self.unique_epcs.difference_update(sent_epcs)
        self.garments.extend(garments)  # Store garment details
        self.current_batch.set("0")
        self.batch_card.update_value(0)
        for item in self.data_table.tree.get_children():
            self.data_table.tree.delete(item)
        self.data_table.update_summary_table(self.garments)
        if existing_inputs:
            logging.warning(f"Existing inputs detected: {existing_inputs}")
            self.root.after(0, lambda: self.status_text.set(f"⚠️ {len(existing_inputs)} EPCs already processed by server"))
        else:
            self.root.after(0, lambda: self.status_text.set("✅ Data sent to server successfully"))
        self.fetch_summaries()

    def create_header(self):
        header = Frame(self.root, bg=Constant.PRIMARY_COLOR, height=60)
        header.pack(fill="x", padx=20, pady=(20, 0))
        header.pack_propagate(False)
        left_frame = Frame(header, bg=Constant.PRIMARY_COLOR)
        left_frame.pack(side="left", fill="y")
        user_label = Label(left_frame, text="👤 "+logged_in_user_info.user_info["FullName"]+" | 📍 "+self.line_name, bg=Constant.PRIMARY_COLOR, fg=Constant.TEXT_COLOR, font=Font(size=16, weight="bold"))
        user_label.pack(side="left", pady=15)
        right_frame = Frame(header, bg=Constant.PRIMARY_COLOR)
        right_frame.pack(side="right", fill="y")
        sign_out_btn = Button(right_frame, text="SIGN OUT", bg=Constant.DANGER_COLOR, fg="white", font=Font(size=12, weight="bold"), relief="flat", padx=20, pady=8, command=self.sign_out)
        sign_out_btn.pack(side="right", padx=(10, 0), pady=10)
        back_btn = Button(right_frame, text="← BACK", bg=Constant.WARNING_COLOR, fg="white", font=Font(size=12, weight="bold"), relief="flat", padx=20, pady=8, command=self.go_back)
        back_btn.pack(side="right", pady=10)

    def create_status_bar(self):
        status_frame = Frame(self.root, bg=Constant.ACCENT_COLOR, height=80)
        status_frame.pack(fill="x", padx=20, pady=20)
        status_frame.pack_propagate(False)
        content_frame = Frame(status_frame, bg=Constant.ACCENT_COLOR)
        content_frame.pack(expand=True, fill="both")
        self.status_text.set("🔍 Scanning Active - Place garments on scanner")
        status_label = Label(content_frame, textvariable=self.status_text, bg=Constant.ACCENT_COLOR, fg="white", font=Font(size=18, weight="bold"))
        status_label.pack(expand=True)
        self.indicator = Label(content_frame, text="●", bg=Constant.ACCENT_COLOR, fg=Constant.SUCCESS_COLOR, font=Font(size=20))
        self.indicator.pack()
        self.animate_indicator()

    def create_metrics_dashboard(self):
        metrics_frame = Frame(self.root, bg=Constant.PRIMARY_COLOR)
        metrics_frame.pack(fill="x", padx=20, pady=(0, 20))
        self.total_card = MetricCard(metrics_frame, "Total Scanned", self.total_scanned, Constant.ACCENT_COLOR, "📊")
        self.total_card.frame.pack(side="left", fill="both", expand=True, padx=(0, 10))
        self.hourly_card = MetricCard(metrics_frame, "This Hour", self.hourly_scanned, Constant.WARNING_COLOR, "⏰")
        self.hourly_card.frame.pack(side="left", fill="both", expand=True, padx=10)
        self.batch_card = MetricCard(metrics_frame, "Current Batch", self.current_batch, Constant.SUCCESS_COLOR, "📦")
        self.batch_card.frame.pack(side="left", fill="both", expand=True, padx=(10, 0))

    def create_main_content(self):
        main_frame = Frame(self.root, bg=Constant.PRIMARY_COLOR)
        main_frame.pack(fill="both", expand=True, padx=20, pady=(0, 20))
        table_frame = Frame(main_frame, bg=Constant.SECONDARY_COLOR, relief="raised", bd=2)
        table_frame.pack(side="left", fill="both", expand=True, padx=(0, 20))
        self.data_table = DataTable(table_frame)
        control_frame = Frame(main_frame, bg=Constant.SECONDARY_COLOR, relief="raised", bd=2)
        control_frame.pack(side="right", fill="y", padx=0)
        self.create_control_buttons(control_frame)

    def create_control_buttons(self, parent):
        button_frame = Frame(parent, bg=Constant.SECONDARY_COLOR)
        button_frame.pack(fill="both", expand=True, padx=20, pady=20)
        self.stop_btn = Button(button_frame, text="⏹ STOP", bg=Constant.DANGER_COLOR, fg="white", font=Font(size=14, weight="bold"), relief="flat", padx=30, pady=15, command=self.toggle_scanning)
        self.stop_btn.pack(fill="x", pady=(0, 15))
        clear_btn = Button(button_frame, text="🗑 CLEAR", bg=Constant.WARNING_COLOR, fg="white", font=Font(size=14, weight="bold"), relief="flat", padx=30, pady=15, command=self.clear_batch)
        clear_btn.pack(fill="x", pady=(0, 15))

    def animate_indicator(self):
        current_color = self.indicator.cget("fg")
        new_color = Constant.WARNING_COLOR if current_color == Constant.SUCCESS_COLOR else Constant.SUCCESS_COLOR
        self.indicator.config(fg=new_color)
        if self.is_scanning:
            self.root.after(1000, self.animate_indicator)

    def received_epc_from_reader(self, epcInfo: LogBaseEpcInfo):
        if epcInfo.result == 0:
            epc = epcInfo.epc
            if epc not in self.unique_epcs:
                self.unique_epcs.add(epc)
                self.root.after(0, self.update_ui, epc)

    def received_epc_from_reader_over(self, epcOver: LogBaseEpcOver):
        logging.info(f"Received EPC over: {epcOver}")

    def update_ui(self, epc):
        self.current_batch.set(str(int(self.current_batch.get()) + 1))

    def stop_scanning(self):
        stop = MsgBaseStop()
        if self.gclient.sendSynMsg(stop) == 0:
            self.is_scanning = False
            logging.info("Scanning stopped")
        self.gclient.close()

    def start_scanning(self):
        if self.gclient.openSerial(("COM1", 115200)):
            self.gclient.callEpcInfo = self.received_epc_from_reader
            self.gclient.callEpcOver = self.received_epc_from_reader_over
            msg = MsgBaseInventoryEpc(antennaEnable=EnumG.AntennaNo_1.value | EnumG.AntennaNo_2.value | EnumG.AntennaNo_3.value, inventoryMode=EnumG.InventoryMode_Inventory.value)
            if self.gclient.sendSynMsg(msg) == 0:
                logging.info("Scanning started")

    def toggle_scanning(self):
        self.is_scanning = not self.is_scanning
        if self.is_scanning:
            self.stop_btn.config(text="⏹ STOP", bg=Constant.DANGER_COLOR)
            self.status_text.set("🔍 Scanning Active - Place garments on scanner")
            self.start_scanning()
            self.animate_indicator()
        else:
            self.stop_btn.config(text="▶ START", bg=Constant.SUCCESS_COLOR)
            self.status_text.set("⏸ Scanning Paused - Click START to resume")
            self.stop_scanning()

    def clear_batch(self):
        self.current_batch.set("0")
        self.batch_card.update_value(0)
        self.unique_epcs.clear()
        self.garments.clear()
        for item in self.data_table.tree.get_children():
            self.data_table.tree.delete(item)
        logging.info("Batch cleared")
        self.status_text.set("🗑 Batch cleared")

    def sign_out(self):
        logging.info("User signed out")
        if self.navigate_to:
            remove_login_token()
            self.stop_scanning()
            self.navigate_to(self.root, "login")

    def go_back(self):
        if self.navigate_to:
            self.stop_scanning()
            self.navigate_to(self.root, "line_selection")

