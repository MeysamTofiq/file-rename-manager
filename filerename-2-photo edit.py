import customtkinter as ctk
from tkinter import filedialog, messagebox, colorchooser
from PIL import Image, ImageDraw, ImageFont
import os

class AdvancedVisualFileRenamerApp(ctk.CTk):
    def __init__(self):
        super().__init__()

        self.title("مدیریت و ویرایش تصاویر")
        self.geometry("1000x700")
        self.resizable(True, True)

        ctk.set_appearance_mode("Dark")
        ctk.set_default_color_theme("blue")

        self.folder_path = None
        self.image_files = []
        self.entry_widgets = []
        self.sample_image_path = None
        self.selected_color = (255, 255, 255) # Default white color
        self.font_path = "BNazanin.ttf" # Path to the font file

        # Create TabView
        self.tabview = ctk.CTkTabview(self, width=980)
        self.tabview.pack(padx=20, pady=20, fill="both", expand=True)

        self.tabview.add("مدیریت فایل")
        self.tabview.add("افزودن نام فایل به تصویر")

        # Configure Tab 1 (File Management)
        self.create_file_management_tab()

        # Configure Tab 2 (Add File Name to Image)
        self.create_add_filename_tab()

    def create_file_management_tab(self):
        tab_frame = self.tabview.tab("مدیریت فایل")
        tab_frame.columnconfigure(0, weight=1)
        tab_frame.rowconfigure(1, weight=1)

        top_frame = ctk.CTkFrame(tab_frame, height=50)
        top_frame.pack(side="top", fill="x", padx=10, pady=5)
        
        self.select_folder_btn = ctk.CTkButton(top_frame, text="انتخاب پوشه تصاویر", command=self.select_folder)
        self.select_folder_btn.pack(side="right", padx=10)

        self.apply_rename_btn = ctk.CTkButton(top_frame, text="اعمال تغییر نام", command=self.rename_files)
        self.apply_rename_btn.pack(side="right", padx=10)

        self.folder_label = ctk.CTkLabel(top_frame, text="پوشه‌ای انتخاب نشده است.", font=ctk.CTkFont(family="BNazanin", size=14))
        self.folder_label.pack(side="right", padx=10)

        self.image_scrollable_frame = ctk.CTkScrollableFrame(tab_frame)
        self.image_scrollable_frame.pack(fill="both", expand=True, padx=10, pady=10)

    def create_add_filename_tab(self):
        tab_frame = self.tabview.tab("افزودن نام فایل به تصویر")
        tab_frame.columnconfigure(0, weight=1)

        # Main frame for controls and preview
        main_frame = ctk.CTkFrame(tab_frame)
        main_frame.pack(fill="both", expand=True, padx=10, pady=10)

        # Control frame on the right side
        control_frame = ctk.CTkFrame(main_frame, width=300)
        control_frame.pack(side="left", fill="y", padx=(0, 10))

        # Preview frame on the left side
        preview_frame = ctk.CTkFrame(main_frame)
        preview_frame.pack(side="right", fill="both", expand=True)
        
        self.preview_label = ctk.CTkLabel(preview_frame, text="پیش‌نمایش در این قسمت نمایش داده می‌شود.")
        self.preview_label.pack(fill="both", expand=True, padx=10, pady=10)
        
        # --- Controls ---
        
        # Open sample image button
        ctk.CTkButton(control_frame, text="باز کردن تصویر نمونه", command=self.load_sample_image).pack(pady=10)

        # Text input for preview
        preview_text_label = ctk.CTkLabel(control_frame, text="متن پیش‌نمایش:")
        preview_text_label.pack(pady=(10, 0))
        self.preview_text_entry = ctk.CTkEntry(control_frame)
        self.preview_text_entry.insert(0, "نام فایل")
        self.preview_text_entry.bind("<KeyRelease>", self.update_preview)
        self.preview_text_entry.pack(pady=(0, 10))
        
        # Font Selection
        font_label = ctk.CTkLabel(control_frame, text="فونت:")
        font_label.pack(pady=(10, 0))
        # Get a list of common fonts
        self.available_fonts = ["BNazanin.ttf"]
        if os.path.exists("Tahoma.ttf"): self.available_fonts.append("Tahoma.ttf")
        if os.path.exists("Arial.ttf"): self.available_fonts.append("Arial.ttf")
        
        self.font_option_menu = ctk.CTkOptionMenu(control_frame, values=self.available_fonts, command=self.update_preview)
        self.font_option_menu.set("BNazanin.ttf")
        self.font_option_menu.pack(pady=(0, 10))

        # Font Size Slider
        size_label = ctk.CTkLabel(control_frame, text="اندازه فونت:")
        size_label.pack(pady=(10, 0))
        self.font_size_slider = ctk.CTkSlider(control_frame, from_=10, to=100, number_of_steps=90, command=self.update_preview)
        self.font_size_slider.set(40)
        self.font_size_slider.pack(pady=(0, 10))

        # Color Picker
        ctk.CTkButton(control_frame, text="انتخاب رنگ", command=self.choose_color).pack(pady=10)
        
        # Position Selection
        position_label = ctk.CTkLabel(control_frame, text="محل قرارگیری:")
        position_label.pack(pady=(10, 0))
        self.position_var = ctk.StringVar(value="bottom_right")
        
        ctk.CTkRadioButton(control_frame, text="بالا سمت راست", variable=self.position_var, value="top_right", command=self.update_preview).pack(pady=5)
        ctk.CTkRadioButton(control_frame, text="بالا سمت چپ", variable=self.position_var, value="top_left", command=self.update_preview).pack(pady=5)
        ctk.CTkRadioButton(control_frame, text="پایین سمت راست", variable=self.position_var, value="bottom_right", command=self.update_preview).pack(pady=5)
        ctk.CTkRadioButton(control_frame, text="پایین سمت چپ", variable=self.position_var, value="bottom_left", command=self.update_preview).pack(pady=5)
        
        # Final button to apply to all images
        ctk.CTkButton(control_frame, text="اعمال نام فایل بر روی همه تصاویر", command=self.apply_filename_to_images).pack(pady=20, side="bottom")

    def select_folder(self):
        self.folder_path = filedialog.askdirectory()
        if self.folder_path:
            self.folder_label.configure(text=self.folder_path)
            self.load_images()
        else:
            self.folder_label.configure(text="پوشه‌ای انتخاب نشده است.")

    def load_images(self):
        # Clear previous images and widgets
        for widget in self.image_scrollable_frame.winfo_children():
            widget.destroy()
        self.image_files.clear()
        self.entry_widgets.clear()

        valid_extensions = ('.jpg', '.jpeg', '.png', '.gif', '.bmp')
        all_files = os.listdir(self.folder_path)

        for filename in all_files:
            if filename.lower().endswith(valid_extensions):
                self.image_files.append(filename)

        if not self.image_files:
            messagebox.showinfo("اطلاع", "هیچ فایل تصویری در این پوشه یافت نشد.")
            return

        for i, filename in enumerate(self.image_files):
            try:
                filepath = os.path.join(self.folder_path, filename)
                img = Image.open(filepath)
                img.thumbnail((200, 200)) 
                ctk_image = ctk.CTkImage(light_image=img, dark_image=img, size=(200, 200))
                
                img_frame = ctk.CTkFrame(self.image_scrollable_frame)
                img_frame.pack(side="left", padx=10, pady=10)

                img_label = ctk.CTkLabel(img_frame, image=ctk_image, text=None)
                img_label.pack()

                file_entry = ctk.CTkEntry(img_frame, width=200)
                file_entry.insert(0, filename)
                file_entry.pack(pady=5)
                
                self.entry_widgets.append(file_entry)

            except Exception as e:
                messagebox.showerror("خطا", f"خطا در بارگذاری تصویر {filename}: {e}")

    def rename_files(self):
        if not self.folder_path or not self.image_files:
            messagebox.showwarning("خطا", "ابتدا پوشه تصاویر را انتخاب و بارگذاری کنید.")
            return

        renamed_count = 0
        failed_count = 0
        new_names_in_this_run = set()

        for i, entry_widget in enumerate(self.entry_widgets):
            old_name = self.image_files[i]
            new_name = entry_widget.get()

            if old_name != new_name:
                old_path = os.path.join(self.folder_path, old_name)
                new_path = os.path.join(self.folder_path, new_name)

                if new_name in new_names_in_this_run or os.path.exists(new_path):
                    messagebox.showwarning("خطای نام تکراری", f"نام جدید {new_name} تکراری است. تغییر نام انجام نشد.")
                    failed_count += 1
                    continue
                
                try:
                    os.rename(old_path, new_path)
                    new_names_in_this_run.add(new_name)
                    renamed_count += 1
                except Exception as e:
                    messagebox.showerror("خطا", f"فایل {old_name} تغییر نام نیافت: {e}")
                    failed_count += 1
        
        messagebox.showinfo("نتیجه", f"تغییر نام {renamed_count} فایل با موفقیت انجام شد. {failed_count} فایل تغییر نام نیافتند.")
        self.load_images()

    def load_sample_image(self):
        self.sample_image_path = filedialog.askopenfilename(
            filetypes=[("Image Files", "*.jpg *.jpeg *.png *.gif *.bmp")]
        )
        if self.sample_image_path:
            self.preview_text_entry.delete(0, ctk.END)
            self.preview_text_entry.insert(0, os.path.splitext(os.path.basename(self.sample_image_path))[0])
            self.update_preview(None)
        
    def update_preview(self, event=None):
        if not self.sample_image_path:
            return

        try:
            # Load the original image
            img = Image.open(self.sample_image_path).convert("RGB")
            draw = ImageDraw.Draw(img)

            # Get user-selected settings
            font_path = self.font_option_menu.get()
            font_size = int(self.font_size_slider.get())
            
            try:
                font = ImageFont.truetype(font_path, font_size)
            except IOError:
                font = ImageFont.load_default()
            
            # Get text from entry
            text_to_add = self.preview_text_entry.get()
            
            # Get text dimensions
            bbox = draw.textbbox((0, 0), text_to_add, font=font)
            text_width = bbox[2] - bbox[0]
            text_height = bbox[3] - bbox[1]

            # Calculate text position
            position = self.position_var.get()
            x = 0
            y = 0
            if position == "bottom_right":
                x = img.width - text_width - 10
                y = img.height - text_height - 10
            elif position == "bottom_left":
                x = 10
                y = img.height - text_height - 10
            elif position == "top_right":
                x = img.width - text_width - 10
                y = 10
            elif position == "top_left":
                x = 10
                y = 10

            # Add a semi-transparent background for better readability
            background_color = (0, 0, 0, 128) # Black with 50% transparency
            draw.rectangle([(x, y), (x + text_width, y + text_height)], fill=background_color)
            
            # Add text
            draw.text((x, y), text_to_add, font=font, fill=self.selected_color)

            # Display preview
            img.thumbnail((400, 400)) # Resize for preview
            ctk_image = ctk.CTkImage(light_image=img, dark_image=img, size=img.size)
            self.preview_label.configure(image=ctk_image, text="")
            self.preview_label.image = ctk_image

        except Exception as e:
            messagebox.showerror("خطا در پیش‌نمایش", f"خطا در پردازش تصویر: {e}")

    def choose_color(self):
        color_code = colorchooser.askcolor(title="انتخاب رنگ متن")
        if color_code:
            self.selected_color = color_code[0]
            self.update_preview(None)

    def apply_filename_to_images(self):
        if not self.folder_path or not self.image_files:
            messagebox.showwarning("خطا", "ابتدا پوشه تصاویر را در تب 'مدیریت فایل' انتخاب و بارگذاری کنید.")
            return

        processed_count = 0
        for filename in self.image_files:
            try:
                filepath = os.path.join(self.folder_path, filename)
                img = Image.open(filepath).convert("RGB")
                draw = ImageDraw.Draw(img)

                # Get user-selected settings
                font_path = self.font_option_menu.get()
                font_size = int(self.font_size_slider.get())
                
                try:
                    font = ImageFont.truetype(font_path, font_size)
                except IOError:
                    font = ImageFont.load_default()
                
                # Get text
                text_to_add = os.path.splitext(filename)[0]
                
                # Get text dimensions
                bbox = draw.textbbox((0, 0), text_to_add, font=font)
                text_width = bbox[2] - bbox[0]
                text_height = bbox[3] - bbox[1]

                # Calculate text position
                position = self.position_var.get()
                x = 0
                y = 0
                if position == "bottom_right":
                    x = img.width - text_width - 10
                    y = img.height - text_height - 10
                elif position == "bottom_left":
                    x = 10
                    y = img.height - text_height - 10
                elif position == "top_right":
                    x = img.width - text_width - 10
                    y = 10
                elif position == "top_left":
                    x = 10
                    y = 10
                
                # Add a semi-transparent background
                background_color = (0, 0, 0, 128)
                draw.rectangle([(x, y), (x + text_width, y + text_height)], fill=background_color)

                # Add the text
                draw.text((x, y), text_to_add, font=font, fill=self.selected_color)
                
                # Save the new image with a new name
                new_filename = os.path.splitext(filename)[0] + "_watermarked" + os.path.splitext(filename)[1]
                new_filepath = os.path.join(self.folder_path, new_filename)
                
                img.save(new_filepath)
                processed_count += 1

            except Exception as e:
                messagebox.showerror("خطا", f"خطا در پردازش تصویر {filename}: {e}")

        messagebox.showinfo("موفقیت", f"نام فایل به {processed_count} تصویر با موفقیت اضافه شد.")

if __name__ == "__main__":
    app = AdvancedVisualFileRenamerApp()
    app.mainloop()
