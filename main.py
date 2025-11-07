import os
import sys
import json
import time
from kivy.app import App
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.popup import Popup
from kivy.uix.label import Label
from kivy.clock import Clock
from kivy.properties import StringProperty
from kivy.metrics import dp
from kivy.lang import Builder
from kivy.graphics import Color, Rectangle
import subprocess
from functools import partial

# Import the number transformation function
try:
    from cak import transform_number
except ImportError:
    from .cak import transform_number

# Constants
OUTPUT_DIR = "output"
os.makedirs(OUTPUT_DIR, exist_ok=True)

kv = '''
<MessagePopup>:
    title: 'Pesan'
    size_hint: .9, .4
    auto_dismiss: True
    BoxLayout:
        orientation: 'vertical'
        padding: dp(20)
        spacing: dp(15)
        
        Label:
            id: msg_label
            text: root.message
            halign: 'center'
            valign: 'middle'
            size_hint_y: 0.7
            text_size: self.width, None
            font_size: dp(18)
            
        Button:
            text: 'Tutup'
            size_hint_y: 0.3
            size_hint_x: 0.7
            height: dp(50)
            pos_hint: {'center_x': 0.5}
            on_release: root.dismiss()
            background_color: 0.3, 0.5, 0.9, 1
            font_size: dp(18)

<NumberGeneratorScreen>:
    orientation: 'vertical'
    padding: [dp(16), dp(50), dp(16), dp(16)]  # [left, top, right, bottom]
    spacing: dp(20)  # Increased spacing between elements

    BoxLayout:
        size_hint_y: None
        height: dp(140)  # Increased to accommodate larger input
        spacing: dp(20)  # More spacing between elements
        orientation: 'vertical'

        TextInput:
            id: number_input
            multiline: False
            hint_text: 'Masukkan angka (min 3 digit)'
            size_hint_y: None
            height: dp(120)  # Much larger height
            font_size: dp(48)  # Significantly larger font
            padding: [dp(30), dp(20)]  # More padding
            halign: 'center'
            background_color: 1, 1, 1, 1  # White background
            foreground_color: 0, 0, 0, 1  # Black text
            cursor_color: 0, 0, 0, 1  # Black cursor
            selection_color: (0.1, 0.5, 1, 0.3)  # Blue selection

        BoxLayout:
            size_hint_y: None
            height: dp(50)
            spacing: dp(10)
            padding: [dp(20), 0]

            Button:
                text: 'Mulai'
                size_hint_x: 0.5
                height: dp(50)
                font_size: dp(18)
                on_press: root.generate_numbers()

            Button:
                text: 'Proses'
                size_hint_x: 0.5
                height: dp(50)
                font_size: dp(18)
                on_press: root.run_sipp_process()

    ScrollView:
        do_scroll_x: False
        size_hint_y: 0.8  # Take up most of the remaining space
        canvas.before:
            Color:
                rgba: 0.95, 0.95, 0.95, 1  # Light gray background
            Rectangle:
                pos: self.pos
                size: self.size
        GridLayout:
            id: results_container
            cols: 1
            size_hint_y: None
            row_default_height: dp(40)
            height: self.minimum_height
            spacing: dp(6)
            padding: dp(10)
'''

Builder.load_string(kv)

class MessagePopup(Popup):
    message = StringProperty('')
    def __init__(self, message, **kwargs):
        super().__init__(**kwargs)
        self.message = message

class NumberGeneratorScreen(BoxLayout):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.current_process = None
        self.results = []
        self.last_file_path = None

    def clear_input(self):
        """Clear the input field."""
        self.ids.number_input.text = ''

    def add_result(self, text, error=False):
        """Add a result line to the scrollable container."""
        print(f"Adding result: {text}")  # Debug print
        label = Label(
            text=text,
            size_hint_y=None,
            height=dp(50),
            size_hint_x=1,
            text_size=(self.width - dp(32), dp(50)),
            halign='center',
            valign='middle',
            padding=(dp(10), dp(5)),
            color=(0, 0, 0, 1),  # Black text
            font_size=dp(16)
        )
        # color property on Label isn't directly supported for text color in all cases;
        # we keep default style but change background color using canvas
        with label.canvas.before:
            if error:
                Color(1, 0.9, 0.9, 1)
            else:
                Color(0.95, 0.95, 0.95, 1)
            rect = Rectangle(pos=label.pos, size=label.size)

            # Keep rectangle in sync with label layout
            def _update_rect(instance, value):
                rect.pos = instance.pos
                rect.size = instance.size

            label.bind(pos=_update_rect, size=_update_rect)

        self.ids.results_container.add_widget(label)

    def show_message(self, message):
        """Show a popup message."""
        popup = MessagePopup(message)
        popup.open()

    def validate_input(self):
        """Validate the input number."""
        number = self.ids.number_input.text.strip()
        
        if not number:
            self.show_message("Mohon masukkan angka!")
            return None
            
        if not number.isdigit():
            self.show_message("Input harus berupa angka!")
            return None
            
        if len(number) < 3:
            self.show_message("Angka harus minimal 3 digit!")
            return None
            
        return number

    def generate_numbers(self):
        """Generate number sequence and display results."""
        number = self.validate_input()
        if not number:
            return

        print("Starting number generation...")  # Debug print
        # Clear previous results
        self.ids.results_container.clear_widgets()
        self.results = []
        current = number
        latest_results = []  # Keep track of last 10 results
        
        try:
            self.add_result("═" * 40)  # Separator line
            self.add_result(f"🚀 Memulai generate dari: {number}")
            self.add_result("═" * 40)  # Separator line
            start_time = time.time()

            # Generate 100 numbers
            for i in range(1, 101):  # Changed to 101 to include the 100th iteration
                current = transform_number(current)
                result = {
                    "Loop": i,
                    "Angka": current
                }
                self.results.append(result)
                # Add special marker for 100th iteration
                if i == 100:
                    self.add_result(f"Iterasi final (ke-100): {current}")
                
                # Keep only last 10 results for display
                latest_results.append((i, current))
                if len(latest_results) > 10:
                    latest_results.pop(0)

            print(f"Generation complete. Last 10 results: {latest_results}")  # Debug print
            
            # Show final 10 results with better formatting
            self.ids.results_container.clear_widgets()
            self.add_result("═" * 40)  # Separator line
            self.add_result("📊 10 Angka Terakhir yang Dihasilkan:")
            self.add_result("═" * 40)  # Separator line
            
            for i, num in latest_results:
                self.add_result(f"#{i:04d} ➜ {num}")

            elapsed = time.time() - start_time
            self.save_results()

            summary = (
                f"✅ Generate selesai!\n"
                f"Total: {len(self.results)} angka\n"
                f"Waktu: {elapsed:.2f} detik"
            )
            self.show_message(summary)
            self.add_result(f"💾 File JSON dan Excel tersimpan di folder output/")

        except Exception as e:
            self.add_result(f"⚠️ Error: {str(e)}", error=True)

    def save_results(self):
        """Save results to JSON file."""
        if not self.results:
            return
            
        timestamp = time.strftime("%Y%m%d_%H%M%S")
        json_path = os.path.join(OUTPUT_DIR, f"hasil_generate_{timestamp}.json")
        
        try:
            # Save JSON
            with open(json_path, "w", encoding="utf-8") as f:
                json.dump(self.results, f, indent=2, ensure_ascii=False)
            self.last_file_path = json_path
            self.add_result(f"💾 Hasil disimpan: {json_path}")

            # Try to save Excel (.xlsx) using openpyxl
            try:
                from openpyxl import Workbook

                wb = Workbook()
                ws = wb.active
                ws.title = "Hasil Generate"
                # Header
                ws.append(["Loop", "Angka"])

                for r in self.results:
                    ws.append([r.get("Loop"), r.get("Angka")])

                xlsx_path = os.path.splitext(json_path)[0] + ".xlsx"
                wb.save(xlsx_path)
                self.add_result(f"💾 Hasil Excel disimpan: {xlsx_path}")
            except Exception as e2:
                # If openpyxl isn't available or error occurs, notify but keep JSON saved
                self.add_result(f"⚠️ Tidak dapat menyimpan Excel: {str(e2)}", error=True)

        except Exception as e:
            self.add_result(f"⚠️ Error menyimpan file: {str(e)}", error=True)

    def run_sipp_process(self):
        """Execute sipp.py and display output."""
        if not self.results:
            self.show_message("Harap generate angka terlebih dahulu!")
            return
            
        try:
            # Get the current Python interpreter path
            python_exe = sys.executable
            script_dir = os.path.dirname(os.path.abspath(__file__))
            sipp_path = os.path.join(script_dir, "sipp.py")
            
            if not os.path.exists(sipp_path):
                self.show_message(f"❌ File sipp.py tidak ditemukan di:\n{sipp_path}")
                return
                
            # Clear previous process output
            self.ids.results_container.clear_widgets()
            self.add_result("🚀 Memulai proses SIPP...")
            
            # Start the process
            self.current_process = subprocess.Popen(
                [python_exe, sipp_path],
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                text=True,
                bufsize=1
            )
            
            # Schedule output reading
            Clock.schedule_interval(self.read_process_output, 0.1)
            
        except Exception as e:
            self.show_message(f"❌ Error menjalankan sipp.py:\n{str(e)}")

    def read_process_output(self, dt):
        """Read and display process output (called by Clock)."""
        if not self.current_process:
            return False
            
        # Read all available output
        while True:
            line = self.current_process.stdout.readline()
            if not line:
                break
                
            self.add_result(line.strip())
            
        # Check if process has finished
        if self.current_process.poll() is not None:
            if self.current_process.returncode == 0:
                self.add_result("✅ Proses sipp.py selesai!")
            else:
                self.add_result(
                    f"⚠️ Proses selesai dengan error code: {self.current_process.returncode}",
                    error=True
                )
            self.current_process = None
            return False  # Stop the Clock schedule
            
        return True  # Continue checking

class GeneratorApp(App):
    def build(self):
        return NumberGeneratorScreen()

if __name__ == '__main__':
    GeneratorApp().run()