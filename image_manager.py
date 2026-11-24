import os
import sys
import customtkinter as ctk
from tkinter import filedialog, messagebox, colorchooser
from PIL import Image, ImageDraw, ImageFont, features
import arabic_reshaper
from bidi.algorithm import get_display


def resource_path(relative):
    """مسیر فایل‌ها هم در حالت اسکریپت و هم بعد از تبدیل به exe درست کار می‌کند."""
    base = getattr(sys, "_MEIPASS", os.path.dirname(os.path.abspath(__file__)))
    return os.path.join(base, relative)


def uses_raqm(font):
    """آیا این فونت با موتور Raqm (پشتیبان راست‌به‌چپ) رسم می‌شود؟"""
    return getattr(font, "layout_engine", None) == ImageFont.Layout.RAQM


def fa(text, font):
    """آماده‌سازی متن فارسی برای رسم روی تصویر.

    - همیشه حروف به هم وصل می‌شوند (reshape)
    - اگر فونت با Raqm بارگذاری شده باشد، Raqm خودش راست‌به‌چپ می‌کند
    - در غیر این صورت ترتیب راست‌به‌چپ را با python-bidi اعمال می‌کنیم
    """
    if not text:
        return text
    shaped = arabic_reshaper.reshape(text)
    return shaped if uses_raqm(font) else get_display(shaped)


def text_kwargs(font):
    return {"direction": "rtl", "language": "fa"} if uses_raqm(font) else {}


VALID_EXT = (".jpg", ".jpeg", ".png", ".gif", ".bmp")

HELP_TEXT = """\
راهنمای استفاده از برنامه
━━━━━━━━━━━━━━━━━━━━━━━━

۱) تب «مدیریت فایل» (تغییر نام گروهی)
   • روی «انتخاب پوشه تصاویر» کلیک کنید و پوشه‌ی عکس‌ها را انتخاب کنید.
   • از هر عکس یک پیش‌نمایش کوچک و زیر آن نام فعلی فایل نمایش داده می‌شود.
   • نام‌ها را مستقیماً داخل کادر زیر هر عکس ویرایش کنید.
   • با «اعمال تغییر نام» همه‌ی تغییرات یکجا انجام می‌شود.
   • اگر نام جدید تکراری باشد یا قبلاً در پوشه وجود داشته باشد، آن فایل تغییر نام نمی‌کند.
   • فرمت‌های پشتیبانی‌شده: JPG، JPEG، PNG، GIF، BMP

۲) تب «افزودن نام فایل به تصویر» (واترمارک متنی)
   • ابتدا در تب اول پوشه‌ی تصاویر را انتخاب کنید.
   • «باز کردن تصویر نمونه» را بزنید تا پیش‌نمایش زنده ببینید.
   • در «متن پیش‌نمایش» می‌توانید متن دلخواه را برای تست تایپ کنید (فارسی هم پشتیبانی می‌شود).
   • فونت، اندازه، رنگ متن و محل قرارگیری (چهار گوشه) را تنظیم کنید.
   • «شفافیت پس‌زمینه» را تنظیم کنید: صفر یعنی بدون پس‌زمینه، ۱۰۰ یعنی کاملاً مشکی.
   • با «اعمال نام فایل بر روی همه تصاویر» نام هر فایل (بدون پسوند) روی خود همان عکس نوشته می‌شود.
   • خروجی‌ها با پسوند «_watermarked» ذخیره می‌شوند و عکس‌های اصلی دست‌نخورده می‌مانند.

نکات مهم
━━━━━━━━
   • برای نمایش درست فارسی، فایل فونت BNazanin.ttf باید کنار برنامه باشد
     (یا یکی از فونت‌های Tahoma.ttf / Arial.ttf).
   • فایل‌هایی که قبلاً «_watermarked» دارند دوباره پردازش نمی‌شوند.
   • فایل‌های GIF انیمیشنی فقط به‌صورت یک فریم ذخیره می‌شوند.
   • اگر پیش از واترمارک نام فایل‌ها را تغییر می‌دهید، اول تغییر نام را اعمال کنید.
"""


class AdvancedVisualFileRenamerApp(ctk.CTk):
    def __init__(self):
        super().__init__()

        self.title("مدیریت و ویرایش تصاویر")
        self.geometry("1050x720")
        self.minsize(900, 600)
        self.resizable(True, True)

        ctk.set_appearance_mode("Dark")
        ctk.set_default_color_theme("blue")

        self.folder_path = None
        self.image_files = []
        self.entry_widgets = []
        self.sample_image_path = None
        self.selected_color = (255, 255, 255)

        self.tabview = ctk.CTkTabview(self, width=1000)
        self.tabview.pack(padx=20, pady=20, fill="both", expand=True)

        self.tabview.add("مدیریت فایل")
        self.tabview.add("افزودن نام فایل به تصویر")
        self.tabview.add("راهنما")

        self.create_file_management_tab()
        self.create_add_filename_tab()
        self.create_help_tab()

    # ------------------------------------------------------------------ UI
    def create_file_management_tab(self):
        tab = self.tabview.tab("مدیریت فایل")

        top_frame = ctk.CTkFrame(tab, height=50)
        top_frame.pack(side="top", fill="x", padx=10, pady=5)

        self.select_folder_btn = ctk.CTkButton(
            top_frame, text="انتخاب پوشه تصاویر", command=self.select_folder)
        self.select_folder_btn.pack(side="right", padx=10, pady=8)

        self.apply_rename_btn = ctk.CTkButton(
            top_frame, text="اعمال تغییر نام", command=self.rename_files)
        self.apply_rename_btn.pack(side="right", padx=10, pady=8)

        self.folder_label = ctk.CTkLabel(
            top_frame, text="پوشه‌ای انتخاب نشده است.",
            font=ctk.CTkFont(family="B Nazanin", size=14))
        self.folder_label.pack(side="right", padx=10)

        self.image_scrollable_frame = ctk.CTkScrollableFrame(
            tab, orientation="horizontal")
        self.image_scrollable_frame.pack(fill="both", expand=True, padx=10, pady=10)

    def create_add_filename_tab(self):
        tab = self.tabview.tab("افزودن نام فایل به تصویر")

        main_frame = ctk.CTkFrame(tab)
        main_frame.pack(fill="both", expand=True, padx=10, pady=10)

        control_frame = ctk.CTkScrollableFrame(main_frame, width=300)
        control_frame.pack(side="left", fill="y", padx=(0, 10))

        preview_frame = ctk.CTkFrame(main_frame)
        preview_frame.pack(side="right", fill="both", expand=True)

        self.preview_label = ctk.CTkLabel(
            preview_frame, text="پیش‌نمایش در این قسمت نمایش داده می‌شود.")
        self.preview_label.pack(fill="both", expand=True, padx=10, pady=10)

        ctk.CTkButton(control_frame, text="باز کردن تصویر نمونه",
                      command=self.load_sample_image).pack(pady=10)

        ctk.CTkLabel(control_frame, text="متن پیش‌نمایش:").pack(pady=(10, 0))
        self.preview_text_entry = ctk.CTkEntry(control_frame, justify="right")
        self.preview_text_entry.insert(0, "نام فایل")
        self.preview_text_entry.bind("<KeyRelease>", self.update_preview)
        self.preview_text_entry.pack(pady=(0, 10))

        ctk.CTkLabel(control_frame, text="فونت:").pack(pady=(10, 0))
        self.available_fonts = ["BNazanin.ttf"]
        for f in ("Tahoma.ttf", "Arial.ttf"):
            if os.path.exists(resource_path(f)) or os.path.exists(f):
                self.available_fonts.append(f)
        self.font_option_menu = ctk.CTkOptionMenu(
            control_frame, values=self.available_fonts, command=self.update_preview)
        self.font_option_menu.set("BNazanin.ttf")
        self.font_option_menu.pack(pady=(0, 10))

        ctk.CTkLabel(control_frame, text="اندازه فونت:").pack(pady=(10, 0))
        self.font_size_slider = ctk.CTkSlider(
            control_frame, from_=10, to=100, number_of_steps=90,
            command=self.update_preview)
        self.font_size_slider.set(40)
        self.font_size_slider.pack(pady=(0, 10))

        ctk.CTkLabel(control_frame, text="شفافیت پس‌زمینه (٪):").pack(pady=(10, 0))
        self.bg_alpha_slider = ctk.CTkSlider(
            control_frame, from_=0, to=100, number_of_steps=20,
            command=self.update_preview)
        self.bg_alpha_slider.set(50)
        self.bg_alpha_slider.pack(pady=(0, 10))

        ctk.CTkButton(control_frame, text="انتخاب رنگ",
                      command=self.choose_color).pack(pady=10)

        ctk.CTkLabel(control_frame, text="محل قرارگیری:").pack(pady=(10, 0))
        self.position_var = ctk.StringVar(value="bottom_right")
        for text, val in (("بالا سمت راست", "top_right"),
                          ("بالا سمت چپ", "top_left"),
                          ("پایین سمت راست", "bottom_right"),
                          ("پایین سمت چپ", "bottom_left")):
            ctk.CTkRadioButton(control_frame, text=text, variable=self.position_var,
                               value=val, command=self.update_preview).pack(pady=5)

        ctk.CTkButton(control_frame, text="اعمال نام فایل بر روی همه تصاویر",
                      command=self.apply_filename_to_images).pack(pady=20)

    def create_help_tab(self):
        tab = self.tabview.tab("راهنما")
        box = ctk.CTkTextbox(tab, wrap="word",
                             font=ctk.CTkFont(family="B Nazanin", size=16))
        box.pack(fill="both", expand=True, padx=10, pady=10)
        box.insert("1.0", HELP_TEXT)
        # راست‌چین کردن متن فارسی
        box.tag_config("rtl", justify="right")
        box.tag_add("rtl", "1.0", "end")
        box.configure(state="disabled")

    # ------------------------------------------------------------ Helpers
    def load_font(self, font_name, size):
        for candidate in (resource_path(font_name), font_name):
            try:
                return ImageFont.truetype(candidate, size)
            except (IOError, OSError):
                continue
        messagebox.showwarning(
            "فونت پیدا نشد",
            f"فایل فونت «{font_name}» پیدا نشد؛ فونت پیش‌فرض استفاده می‌شود "
            "و ممکن است فارسی درست نمایش داده نشود.")
        return ImageFont.load_default()

    def draw_label(self, img, text, font, position, color, bg_alpha):
        """متن را با پس‌زمینه‌ی نیمه‌شفاف روی تصویر رسم و تصویر جدید را برمی‌گرداند."""
        base = img.convert("RGBA")
        overlay = Image.new("RGBA", base.size, (0, 0, 0, 0))
        draw = ImageDraw.Draw(overlay)

        shaped = fa(text, font)
        bbox = draw.textbbox((0, 0), shaped, font=font, **text_kwargs(font))
        tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
        pad = 6
        margin = 10

        if position == "bottom_right":
            x, y = base.width - tw - margin - pad, base.height - th - margin - pad
        elif position == "bottom_left":
            x, y = margin + pad, base.height - th - margin - pad
        elif position == "top_right":
            x, y = base.width - tw - margin - pad, margin + pad
        else:
            x, y = margin + pad, margin + pad

        if bg_alpha > 0:
            draw.rectangle(
                [(x - pad, y - pad + bbox[1]),
                 (x + tw + pad, y + th + pad + bbox[1])],
                fill=(0, 0, 0, int(255 * bg_alpha / 100)))
        # bbox[0] و bbox[1] آفست واقعی حروف هستند
        draw.text((x - bbox[0], y - bbox[1] + bbox[1]), shaped, font=font,
                  fill=tuple(int(c) for c in color) + (255,), **text_kwargs(font))
        return Image.alpha_composite(base, overlay).convert("RGB")

    # ------------------------------------------------------------- Tab 1
    def select_folder(self):
        path = filedialog.askdirectory()
        if path:
            self.folder_path = path
            self.folder_label.configure(text=path)
            self.load_images()
        else:
            self.folder_label.configure(text="پوشه‌ای انتخاب نشده است.")

    def load_images(self):
        for w in self.image_scrollable_frame.winfo_children():
            w.destroy()
        self.image_files.clear()
        self.entry_widgets.clear()

        self.image_files = sorted(
            f for f in os.listdir(self.folder_path)
            if f.lower().endswith(VALID_EXT))

        if not self.image_files:
            messagebox.showinfo("اطلاع", "هیچ فایل تصویری در این پوشه یافت نشد.")
            return

        loaded = []
        for filename in self.image_files:
            try:
                with Image.open(os.path.join(self.folder_path, filename)) as im:
                    thumb = im.convert("RGB")
                    thumb.thumbnail((200, 200))
                ctk_img = ctk.CTkImage(light_image=thumb, dark_image=thumb,
                                       size=thumb.size)
                frame = ctk.CTkFrame(self.image_scrollable_frame)
                frame.pack(side="left", padx=10, pady=10)
                ctk.CTkLabel(frame, image=ctk_img, text="").pack()
                entry = ctk.CTkEntry(frame, width=200, justify="right")
                entry.insert(0, filename)
                entry.pack(pady=5)
                self.entry_widgets.append(entry)
                loaded.append(filename)
            except Exception as e:
                messagebox.showerror("خطا", f"خطا در بارگذاری تصویر {filename}: {e}")
        self.image_files = loaded

    def rename_files(self):
        if not self.folder_path or not self.image_files:
            messagebox.showwarning("خطا", "ابتدا پوشه تصاویر را انتخاب و بارگذاری کنید.")
            return

        renamed = failed = 0
        used = set()
        for old_name, entry in zip(self.image_files, self.entry_widgets):
            new_name = entry.get().strip()
            if not new_name or new_name == old_name:
                continue
            # اگر پسوند را پاک کرده باشند، پسوند قبلی را برمی‌گردانیم
            if not new_name.lower().endswith(VALID_EXT):
                new_name += os.path.splitext(old_name)[1]

            old_path = os.path.join(self.folder_path, old_name)
            new_path = os.path.join(self.folder_path, new_name)

            if new_name.lower() in used or os.path.exists(new_path):
                messagebox.showwarning(
                    "خطای نام تکراری",
                    f"نام جدید «{new_name}» تکراری است. تغییر نام انجام نشد.")
                failed += 1
                continue
            try:
                os.rename(old_path, new_path)
                used.add(new_name.lower())
                renamed += 1
            except Exception as e:
                messagebox.showerror("خطا", f"فایل {old_name} تغییر نام نیافت: {e}")
                failed += 1

        messagebox.showinfo(
            "نتیجه",
            f"تغییر نام {renamed} فایل با موفقیت انجام شد. "
            f"{failed} فایل تغییر نام نیافتند.")
        self.load_images()

    # ------------------------------------------------------------- Tab 2
    def load_sample_image(self):
        path = filedialog.askopenfilename(
            filetypes=[("Image Files", "*.jpg *.jpeg *.png *.gif *.bmp")])
        if path:
            self.sample_image_path = path
            self.preview_text_entry.delete(0, ctk.END)
            self.preview_text_entry.insert(
                0, os.path.splitext(os.path.basename(path))[0])
            self.update_preview()

    def update_preview(self, event=None):
        if not self.sample_image_path:
            return
        try:
            img = Image.open(self.sample_image_path).convert("RGB")
            font = self.load_font(self.font_option_menu.get(),
                                  int(self.font_size_slider.get()))
            img = self.draw_label(
                img, self.preview_text_entry.get(), font,
                self.position_var.get(), self.selected_color,
                self.bg_alpha_slider.get())
            img.thumbnail((450, 450))
            ctk_img = ctk.CTkImage(light_image=img, dark_image=img, size=img.size)
            self.preview_label.configure(image=ctk_img, text="")
            self.preview_label.image = ctk_img
        except Exception as e:
            messagebox.showerror("خطا در پیش‌نمایش", f"خطا در پردازش تصویر: {e}")

    def choose_color(self):
        result = colorchooser.askcolor(title="انتخاب رنگ متن")
        if result and result[0]:
            self.selected_color = result[0]
            self.update_preview()

    def apply_filename_to_images(self):
        if not self.folder_path or not self.image_files:
            messagebox.showwarning(
                "خطا", "ابتدا پوشه تصاویر را در تب 'مدیریت فایل' انتخاب و بارگذاری کنید.")
            return

        font = self.load_font(self.font_option_menu.get(),
                              int(self.font_size_slider.get()))
        position = self.position_var.get()
        alpha = self.bg_alpha_slider.get()

        processed = 0
        for filename in self.image_files:
            stem, ext = os.path.splitext(filename)
            if stem.endswith("_watermarked"):
                continue
            try:
                img = Image.open(os.path.join(self.folder_path, filename)).convert("RGB")
                img = self.draw_label(img, stem, font, position,
                                      self.selected_color, alpha)
                out = os.path.join(self.folder_path, f"{stem}_watermarked{ext}")
                img.save(out)
                processed += 1
            except Exception as e:
                messagebox.showerror("خطا", f"خطا در پردازش تصویر {filename}: {e}")

        messagebox.showinfo(
            "موفقیت", f"نام فایل به {processed} تصویر با موفقیت اضافه شد.")


if __name__ == "__main__":
    app = AdvancedVisualFileRenamerApp()
    app.mainloop()
