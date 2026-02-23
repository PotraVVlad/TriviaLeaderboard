import customtkinter as ctk
from tkinter import filedialog
import pandas as pd
import os
import sys
from PIL import Image, ImageDraw, ImageChops

def resource_path(relative_path):
    try:
        base_path = sys._MEIPASS
    except Exception:
        base_path = os.path.abspath(".")
    return os.path.join(base_path, relative_path)

ctk.set_appearance_mode("Dark")

class LeaderboardApp(ctk.CTk):
    def __init__(self):
        super().__init__()

        self.title("Transylvania Trivia - Live Leaderboard")
        self.geometry("1400x950")
        self.configure(fg_color="#0A0A12")

        try:
            self.iconbitmap(default=resource_path("logo.ico"))
        except:
            pass

        self.leaderboard_data = None
        self.presentation_index = -1

        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(1, weight=1)

        self.header_frame = ctk.CTkFrame(self, corner_radius=0, fg_color="#12121F", height=240)
        self.header_frame.grid(row=0, column=0, sticky="ew", pady=0)  # Zero external padding
        self.header_frame.grid_propagate(False)

        self.header_frame.grid_columnconfigure(0, weight=1)
        self.header_frame.grid_columnconfigure(1, weight=0)
        self.header_frame.grid_columnconfigure(2, weight=1)

        self.header_frame.grid_rowconfigure(0, weight=1)

        self.frame_left = ctk.CTkFrame(self.header_frame, fg_color="transparent")
        self.frame_left.grid(row=0, column=0, sticky="e", padx=20)

        self.create_social_widget(self.frame_left, "logos/instagram.png", "@transylvaniatrivia")
        ctk.CTkLabel(self.frame_left, text="      ").pack(side="left")
        self.create_social_widget(self.frame_left, "logos/tiktok.png", "@transylvaniatrivia")

        self.frame_center = ctk.CTkFrame(self.header_frame, fg_color="transparent")
        self.frame_center.grid(row=0, column=1)

        try:
            logo_img = Image.open(resource_path("logos/LogoNoBackground.png")).convert("RGBA")
            self.logo_image = ctk.CTkImage(light_image=logo_img, dark_image=logo_img, size=(220, 220))
            self.logo_label = ctk.CTkLabel(self.frame_center, image=self.logo_image, text="")
            self.logo_label.pack()
        except:
            self.logo_label = ctk.CTkLabel(self.frame_center, text="TRANSYLVANIA\nTRIVIA", font=("Impact", 40))
            self.logo_label.pack()

        self.frame_right = ctk.CTkFrame(self.header_frame, fg_color="transparent")
        self.frame_right.grid(row=0, column=2, sticky="w", padx=20)

        self.create_social_widget(self.frame_right, "logos/facebook.png", "Transylvania Trivia")
        ctk.CTkLabel(self.frame_right, text="      ").pack(side="left")
        self.create_social_widget(self.frame_right, "logos/web.png", "transylvaniatrivia.com")


        self.btn_load = ctk.CTkButton(self.header_frame, text="", width=80, height=80,
                                      fg_color="transparent", hover_color="#1F1F2E",
                                      command=self.load_data)
        self.btn_load.place(x=0, y=0)

        self.btn_present = ctk.CTkButton(self.header_frame, text="", width=80, height=80,
                                         fg_color="transparent", hover_color="#1F1F2E",
                                         command=self.start_presentation_mode)
        self.btn_present.place(relx=1.0, y=0, anchor="ne")


        self.scroll_frame = ctk.CTkScrollableFrame(self, fg_color="transparent", label_text="")
        self.scroll_frame.grid(row=1, column=0, sticky="nsew", padx=40, pady=(5, 20))
        self.scroll_frame.grid_columnconfigure(0, weight=1)

        self.pres_frame = ctk.CTkFrame(self, fg_color="#050505")

        self.pres_rank_label = ctk.CTkLabel(self.pres_frame, text="", font=("Impact", 90))
        self.pres_rank_label.pack(pady=(100, 10))

        self.pres_team_label = ctk.CTkLabel(self.pres_frame, text="", font=("Verdana", 80, "bold"),
                                            wraplength=1000, justify="center")
        self.pres_team_label.pack(pady=20, padx=50)

        self.pres_score_label = ctk.CTkLabel(self.pres_frame, text="", font=("Courier New", 70, "bold"))
        self.pres_score_label.pack(pady=20)

        for widget in [self.pres_frame, self.pres_rank_label, self.pres_team_label, self.pres_score_label]:
            widget.bind("<Button-1>", self.show_next_team)

    def round_pil_image(self, pil_image, radius):
        """ Mathematically rounds the corners of a PIL image """
        pil_image = pil_image.convert("RGBA")
        mask = Image.new('L', pil_image.size, 0)
        draw = ImageDraw.Draw(mask)
        draw.rounded_rectangle([(0, 0), (pil_image.size[0] - 1, pil_image.size[1] - 1)], radius=radius, fill=255)

        existing_alpha = pil_image.split()[-1]
        final_alpha = ImageChops.multiply(existing_alpha, mask)
        pil_image.putalpha(final_alpha)
        return pil_image

    def create_social_widget(self, parent, icon_name, handle_text):
        container = ctk.CTkFrame(parent, fg_color="transparent")
        container.pack(side="left", padx=15)

        try:
            img_data = Image.open(resource_path(icon_name)).convert("RGBA")
            img_data = img_data.resize((200, 200), Image.Resampling.LANCZOS)

            if "tiktok" in icon_name.lower():
                img_data = self.round_pil_image(img_data, radius=40)

            # UPDATED: Icons size 80x80 to fit the tighter header
            icon = ctk.CTkImage(light_image=img_data, dark_image=img_data, size=(80, 80))
            lbl_icon = ctk.CTkLabel(container, image=icon, text="")
            lbl_icon.pack()
        except Exception as e:
            ctk.CTkLabel(container, text="[IMG]", font=("Arial", 12)).pack()

        # UPDATED: Text size 14 to fit
        lbl_text = ctk.CTkLabel(container, text=handle_text, font=("Verdana", 14, "bold"), text_color="#A0A0C0")
        lbl_text.pack(pady=(2, 0))

    def load_data(self):
        file_path = filedialog.askopenfilename(filetypes=[("Excel files", "*.xlsx *.xls")])
        if file_path:
            try:
                df = pd.read_excel(file_path, usecols="A,J")
                df.columns = ['Team Name', 'Total Points']
                df['Total Points'] = pd.to_numeric(df['Total Points'], errors='coerce').fillna(0)
                self.leaderboard_data = df.sort_values(by="Total Points", ascending=False).reset_index(drop=True)
                self.display_leaderboard(self.leaderboard_data)
            except Exception as e:
                print(f"Error: {e}")

    def display_leaderboard(self, df):
        for widget in self.scroll_frame.winfo_children():
            widget.destroy()

        podium_colors = ["#FFD700", "#C0C0C0", "#CD7F32"]

        for index, row in df.iterrows():
            rank = index + 1
            is_podium = index < 3
            accent = podium_colors[index] if is_podium else "#4A4A6A"

            card = ctk.CTkFrame(self.scroll_frame, fg_color="#161625", border_width=1, border_color=accent)
            card.pack(fill="x", pady=4, padx=5)

            ctk.CTkLabel(card, text=f"{rank}", font=("Impact", 28), text_color=accent, width=60).pack(side="left",
                                                                                                      padx=15)

            team_text = str(row['Team Name']).upper()
            ctk.CTkLabel(card, text=team_text, font=("Verdana", 18, "bold"), text_color="white", anchor="w").pack(
                side="left", fill="x", expand=True)

            ctk.CTkLabel(card, text=f"{int(row['Total Points'])} PTS", font=("Courier New", 22, "bold"),
                         text_color=accent, width=120).pack(side="right", padx=15)

    def start_presentation_mode(self):
        if self.leaderboard_data is None: return
        self.pres_frame.place(relx=0, rely=0, relwidth=1, relheight=1)
        self.presentation_index = len(self.leaderboard_data)
        self.show_next_team()

    def show_next_team(self, event=None):
        self.presentation_index -= 1
        if self.presentation_index < 0:
            self.exit_presentation_mode()
            return

        row = self.leaderboard_data.iloc[self.presentation_index]
        rank = self.presentation_index + 1
        name = str(row['Team Name']).upper()

        if len(name) > 40:
            font_size = 45
        elif len(name) > 25:
            font_size = 60
        else:
            font_size = 90

        colors = ["#FFD700", "#C4C4C4", "#CD7F32"]
        accent = colors[self.presentation_index] if self.presentation_index < 3 else "#000080"

        self.pres_rank_label.configure(text=f"Locul #{rank}", text_color=accent)
        self.pres_team_label.configure(text=name, font=("Verdana", font_size, "bold"), text_color="white")
        self.pres_score_label.configure(text=f"{int(row['Total Points'])} Puncte", text_color=accent)
        self.update()

    def exit_presentation_mode(self):
        self.pres_frame.place_forget()


if __name__ == "__main__":
    app = LeaderboardApp()
    app.mainloop()