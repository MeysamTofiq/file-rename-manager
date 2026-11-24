import customtkinter as ctk
from tkinter import filedialog, messagebox
import pandas as pd
import os

class FileRenamerApp(ctk.CTk):
    def __init__(self):
        super().__init__()

        self.title("مدیریت و تغییر نام فایل‌ها")
        self.geometry("600x400")
        self.resizable(False, False)
        
        # Set default theme and color
        ctk.set_appearance_mode("Dark")
        ctk.set_default_color_theme("blue")

        self.folder_path = None
        self.excel_file_path = None

        # Configure grid for centered content
        self.grid_rowconfigure(0, weight=1)
        self.grid_rowconfigure(1, weight=0)  # Status bar row
        self.grid_rowconfigure(2, weight=0)  # Theme toggle button row
        self.grid_columnconfigure(0, weight=1)

        # Main frame for all content
        self.main_frame = ctk.CTkFrame(self, corner_radius=10)
        self.main_frame.grid(row=0, column=0, padx=20, pady=20, sticky="nsew")

        # Title Label
        self.title_label = ctk.CTkLabel(self.main_frame, text="مدیریت و تغییر نام فایل‌ها", font=ctk.CTkFont(family="B Nazanin", size=20, weight="bold"))
        self.title_label.pack(pady=(20, 10))

        # Folder selection frame
        self.folder_frame = ctk.CTkFrame(self.main_frame, corner_radius=10)
        self.folder_frame.pack(pady=10, padx=20, fill="x")

        self.select_folder_btn = ctk.CTkButton(self.folder_frame, text="انتخاب پوشه", command=self.select_folder, font=ctk.CTkFont(family="B Nazanin", size=14, weight="bold"))
        self.select_folder_btn.pack(side="right", padx=10, pady=10)
        
        self.folder_label = ctk.CTkLabel(self.folder_frame, text="پوشه‌ای انتخاب نشده است.", font=ctk.CTkFont(family="B Nazanin", size=14))
        self.folder_label.pack(side="right", padx=10)

        # Action buttons frame
        self.action_frame = ctk.CTkFrame(self.main_frame, corner_radius=10)
        self.action_frame.pack(pady=10, padx=20, fill="x")

        self.create_excel_btn = ctk.CTkButton(self.action_frame, text="۱. ایجاد فایل اکسل", command=self.create_excel, font=ctk.CTkFont(family="B Nazanin", size=14, weight="bold"))
        self.create_excel_btn.pack(pady=5, padx=10, fill="x")

        self.rename_files_btn = ctk.CTkButton(self.action_frame, text="۲. تغییر نام فایل‌ها", command=self.rename_files, font=ctk.CTkFont(family="B Nazanin", size=14, weight="bold"))
        self.rename_files_btn.pack(pady=5, padx=10, fill="x")

        # Status Bar
        self.status_bar = ctk.CTkLabel(self, text="آماده به کار", font=ctk.CTkFont(family="B Nazanin", size=14))
        self.status_bar.grid(row=1, column=0, pady=(0,10))

        # Theme toggle button
        self.theme_btn = ctk.CTkButton(self, text="تغییر تم", command=self.toggle_theme, font=ctk.CTkFont(family="B Nazanin", size=14, weight="bold"))
        self.theme_btn.grid(row=2, column=0, pady=10)
        self.current_theme = "Dark"

    def toggle_theme(self):
        if self.current_theme == "Dark":
            ctk.set_appearance_mode("Light")
            self.current_theme = "Light"
        else:
            ctk.set_appearance_mode("Dark")
            self.current_theme = "Dark"

    def select_folder(self):
        self.folder_path = filedialog.askdirectory()
        if self.folder_path:
            self.folder_label.configure(text=self.folder_path)
            self.status_bar.configure(text=f"پوشه انتخاب شد: {self.folder_path}")
        else:
            self.status_bar.configure(text="انتخاب پوشه لغو شد.")

    def create_excel(self):
        if not self.folder_path:
            self.status_bar.configure(text="خطا: ابتدا یک پوشه انتخاب کنید.")
            return

        files = [f for f in os.listdir(self.folder_path) if os.path.isfile(os.path.join(self.folder_path, f))]
        
        df = pd.DataFrame({
            "نام فعلی فایل": files,
            "نام جدید فایل": files
        })
        
        self.excel_file_path = os.path.join(self.folder_path, "لیست_فایل‌ها.xlsx")
        try:
            df.to_excel(self.excel_file_path, index=False)
            self.status_bar.configure(text=f"فایل اکسل با موفقیت ایجاد شد: 'لیست_فایل‌ها.xlsx'")
        except Exception as e:
            self.status_bar.configure(text=f"خطا در ایجاد فایل اکسل: {e}")

    def rename_files(self):
        if not self.excel_file_path or not os.path.exists(self.excel_file_path):
            self.status_bar.configure(text="خطا: ابتدا فایل اکسل را ایجاد و ویرایش کنید.")
            return

        try:
            df = pd.read_excel(self.excel_file_path)
            
            if "نام فعلی فایل" not in df.columns or "نام جدید فایل" not in df.columns:
                self.status_bar.configure(text="خطای فرمت: فایل اکسل باید شامل دو ستون 'نام فعلی فایل' و 'نام جدید فایل' باشد.")
                return

            changes_count = 0
            failed_count = 0
            
            # Use a set to track new names to avoid duplicates
            new_names_in_this_run = set()

            for index, row in df.iterrows():
                old_name = str(row["نام فعلی فایل"])
                new_name = str(row["نام جدید فایل"])

                if old_name != new_name:
                    old_path = os.path.join(self.folder_path, old_name)
                    new_path = os.path.join(self.folder_path, new_name)

                    if new_name in new_names_in_this_run:
                        self.status_bar.configure(text=f"خطا: نام {new_name} تکراری است. تغییر نام انجام نشد.")
                        failed_count += 1
                        continue

                    if not os.path.exists(old_path):
                        self.status_bar.configure(text=f"خطا: فایل {old_name} یافت نشد.")
                        failed_count += 1
                        continue
                    
                    try:
                        os.rename(old_path, new_path)
                        new_names_in_this_run.add(new_name)
                        changes_count += 1
                    except Exception as e:
                        self.status_bar.configure(text=f"خطا در تغییر نام {old_name}: {e}")
                        failed_count += 1
            
            self.status_bar.configure(text=f"تغییر نام {changes_count} فایل با موفقیت انجام شد. {failed_count} فایل تغییر نام ندادند.")

        except Exception as e:
            self.status_bar.configure(text=f"خطا در خواندن یا پردازش فایل اکسل: {e}")

if __name__ == "__main__":
    app = FileRenamerApp()
    app.mainloop()
