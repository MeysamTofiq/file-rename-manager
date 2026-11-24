import tkinter as tk
from tkinter import filedialog, messagebox
import pandas as pd
import os

class FileRenamerApp:
    def __init__(self, root):
        self.root = root
        self.root.title("مدیریت و تغییر نام فایل‌ها")
        self.root.geometry("450x250")
        self.root.resizable(False, False)

        self.folder_path = None
        self.excel_file_path = None

        # Style and fonts
        font_large = ("B Nazanin", 12)

        # Folder selection section
        self.folder_frame = tk.LabelFrame(root, text="انتخاب پوشه", padx=10, pady=10, font=font_large)
        self.folder_frame.pack(pady=10, padx=10, fill="x")

        self.select_folder_btn = tk.Button(self.folder_frame, text="انتخاب پوشه", command=self.select_folder, font=font_large)
        self.select_folder_btn.pack(side="left", padx=5)

        self.folder_label = tk.Label(self.folder_frame, text="پوشه‌ای انتخاب نشده است.", font=font_large)
        self.folder_label.pack(side="left", padx=5)

        # Actions section
        self.actions_frame = tk.LabelFrame(root, text="عملیات", padx=10, pady=10, font=font_large)
        self.actions_frame.pack(pady=10, padx=15, fill="x")

        self.create_excel_btn = tk.Button(self.actions_frame, text="۱. ایجاد فایل اکسل", command=self.create_excel, font=font_large)
        self.create_excel_btn.pack(pady=5)

        self.rename_files_btn = tk.Button(self.actions_frame, text="۲. تغییر نام فایل‌ها", command=self.rename_files, font=font_large)
        self.rename_files_btn.pack(pady=5, padx=18)

    def select_folder(self):
        self.folder_path = filedialog.askdirectory()
        if self.folder_path:
            self.folder_label.config(text=self.folder_path)
            messagebox.showinfo("پوشه انتخاب شد", f"پوشه مورد نظر شما: {self.folder_path}")
        else:
            messagebox.showwarning("خطا", "لطفاً یک پوشه انتخاب کنید.")

    def create_excel(self):
        if not self.folder_path:
            messagebox.showwarning("خطا", "لطفاً ابتدا یک پوشه انتخاب کنید.")
            return

        files = [f for f in os.listdir(self.folder_path) if os.path.isfile(os.path.join(self.folder_path, f))]
        
        # Create a DataFrame with two columns
        df = pd.DataFrame({
            "نام فعلی فایل": files,
            "نام جدید فایل": files
        })
        
        self.excel_file_path = os.path.join(self.folder_path, "لیست_فایل‌ها.xlsx")
        df.to_excel(self.excel_file_path, index=False)
        messagebox.showinfo("موفقیت", f"فایل اکسل با نام 'لیست_فایل‌ها.xlsx' در پوشه شما ایجاد شد.\nلطفاً آن را ویرایش کنید و سپس روی 'تغییر نام فایل‌ها' کلیک کنید.")

    def rename_files(self):
        if not self.excel_file_path or not os.path.exists(self.excel_file_path):
            messagebox.showwarning("خطا", "لطفاً ابتدا فایل اکسل را ایجاد و ویرایش کنید.")
            return

        try:
            df = pd.read_excel(self.excel_file_path)
            
            # Check if required columns exist
            if "نام فعلی فایل" not in df.columns or "نام جدید فایل" not in df.columns:
                messagebox.showerror("خطای فرمت", "فایل اکسل باید شامل دو ستون 'نام فعلی فایل' و 'نام جدید فایل' باشد.")
                return

            changes_count = 0
            for index, row in df.iterrows():
                old_name = str(row["نام فعلی فایل"])
                new_name = str(row["نام جدید فایل"])

                if old_name != new_name:
                    old_path = os.path.join(self.folder_path, old_name)
                    new_path = os.path.join(self.folder_path, new_name)

                    try:
                        os.rename(old_path, new_path)
                        changes_count += 1
                    except FileNotFoundError:
                        print(f"فایل {old_name} یافت نشد. به تغییر نام بعدی می‌رویم.")
                    except Exception as e:
                        print(f"خطا در تغییر نام {old_name}: {e}")
            
            messagebox.showinfo("تغییر نام با موفقیت انجام شد", f"{changes_count} فایل با موفقیت تغییر نام پیدا کردند.")

        except Exception as e:
            messagebox.showerror("خطا", f"در خواندن یا پردازش فایل اکسل خطایی رخ داد: {e}")

if __name__ == "__main__":
    root = tk.Tk()
    app = FileRenamerApp(root)
    root.mainloop()
