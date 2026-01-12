import customtkinter as ctk
import wikipedia
import pyttsx3
import threading
import json
import os

class WikipediaApp(ctk.CTk):
    def __init__(self):
        super().__init__()

        # --- Fenster-Konfiguration ---
        self.title("xQuex Intel - Wiki Assistent 2026")
        self.geometry("700x750")
        
        if os.path.exists("unbekannt.ico"):
            self.iconbitmap("Unbekannt.ico")
        
        ctk.set_appearance_mode("dark")
        ctk.set_default_color_theme("blue")
        
        # Variablen
        self.sidebar_open = False
        self.is_speaking = False
        self.current_lang = "Deutsch"
        self.settings_file = "settings.json"
        wikipedia.set_lang("de")

        # --- UI Layout ---
        self.grid_columnconfigure(0, weight=1)
        
        self.entry = ctk.CTkEntry(self, width=450, placeholder_text="Thema suchen...")
        self.entry.pack(pady=(20, 10), padx=20)
        self.entry.bind("<Return>", lambda e: self.start_search())

        # --- Haupt-Buttons ---
        self.btn_frame = ctk.CTkFrame(self, fg_color="transparent")
        self.btn_frame.pack(pady=5)
        
        self.search_btn = ctk.CTkButton(self.btn_frame, text="🔎 Suche", width=120, command=self.start_search)
        self.search_btn.grid(row=0, column=0, padx=5)
        
        self.speak_btn = ctk.CTkButton(self.btn_frame, text="🔊 Vorlesen", width=120, fg_color="green", command=self.start_speaking)
        self.speak_btn.grid(row=0, column=1, padx=5)

        self.copy_btn = ctk.CTkButton(self.btn_frame, text="📋 Kopieren", width=120, command=self.copy_to_clipboard)
        self.copy_btn.grid(row=0, column=2, padx=5)

        self.menu_btn = ctk.CTkButton(self, text="⚙ Menü", width=100, command=self.toggle_sidebar)
        self.menu_btn.pack(pady=10)

        self.output = ctk.CTkTextbox(self, width=600, height=350, font=("Inter", 13), wrap="word")
        self.output.pack(pady=10, padx=20)

        # --- Sidebar (Menü) ---
        self.sidebar = ctk.CTkFrame(self, width=220, corner_radius=0, border_width=1, fg_color=("#ebebeb", "#1a1a1a"))
        self.sidebar.place(relx=-0.35, rely=0, relheight=1)
        
        self.label_settings = ctk.CTkLabel(self.sidebar, text="EINSTELLUNGEN", font=("Arial", 16, "bold"))
        self.label_settings.pack(pady=20)

        self.entermodeswitch = ctk.CTkSwitch(self.sidebar, text="Enter-Suche")
        self.entermodeswitch.pack(pady=10, padx=20)
        self.entermodeswitch.select() 

        self.modeswitch = ctk.CTkCheckBox(self.sidebar, text="Darkmode", command=self.dark_light_mode)
        self.modeswitch.pack(pady=10, padx=20)
        self.modeswitch.select() 

        # Wiki Sprache
        ctk.CTkLabel(self.sidebar, text="Wiki Sprache:").pack(pady=(10, 0))
        self.sprachauswahl = ctk.CTkOptionMenu(self.sidebar, values=["Deutsch", "English"], command=self.sprachenwechsel)
        self.sprachauswahl.pack(pady=10, padx=20)
        self.sprachauswahl.set("Deutsch")

        # Schriftart
        ctk.CTkLabel(self.sidebar, text="Schriftart:").pack(pady=(10, 0))
        self.font_selection = ctk.CTkOptionMenu(self.sidebar, values=["Inter", "Roboto","Cyber"], command=self.change_font)
        self.font_selection.pack(pady=10, padx=20)
        self.font_selection.set("Inter")

        # Vorlese Stimme (Männlich/Weiblich)
        self.label_voice_gen = ctk.CTkLabel(self.sidebar, text="Vorlese Stimme:")
        self.label_voice_gen.pack(pady=(10, 0))
        self.gender_selection = ctk.CTkOptionMenu(self.sidebar, values=["Deutsch", "English"])
        self.gender_selection.pack(pady=10, padx=20)
        self.gender_selection.set("Weiblich")

        # Geschwindigkeit
        ctk.CTkLabel(self.sidebar, text="Geschwindigkeit:").pack(pady=(10, 0))
        self.speed_slider = ctk.CTkSlider(self.sidebar, from_=100, to=300, number_of_steps=20)
        self.speed_slider.pack(pady=10, padx=20)
        self.speed_slider.set(170)

        # Transparenz
        ctk.CTkLabel(self.sidebar, text="Durchsichtigkeit:").pack(pady=(10, 0))
        self.trns = ctk.CTkSlider(self.sidebar, from_=0.3, to=1.0, fg_color="green", command=self.change_transparency)
        self.trns.pack(pady=10, padx=20)
        self.trns.set(1.0)

        self.save_btn = ctk.CTkButton(self.sidebar, text="💾 Speichern", fg_color="blue", command=self.save_settings)
        self.save_btn.pack(pady=20, padx=20)

        self.close_btn = ctk.CTkButton(self.sidebar, text="Schließen", fg_color="transparent", border_width=1, command=self.toggle_sidebar)
        self.close_btn.pack(side="bottom", pady=20)
        
        self.load_settings()

    # --- FUNKTIONEN ---
    def change_transparency(self, value):
        self.attributes("-alpha", value)

    def change_font(self, choice):
        font_name = "Inter"
        if choice == "Roboto": font_name = "Roboto"
        elif choice == "Cyber": font_name = "Jetbrains Mono"
        self.output.configure(font=(font_name, 12))

    def toggle_sidebar(self):
        self.sidebar.lift()
        if not self.sidebar_open:
            self.sidebar.place(relx=0)
            self.sidebar_open = True
        else:
            self.sidebar.place(relx=-0.35)
            self.sidebar_open = False

    def sprachenwechsel(self, choice):
        self.current_lang = choice
        wikipedia.set_lang("de" if choice == "Deutsch" else "en")

    def dark_light_mode(self):
        ctk.set_appearance_mode("dark" if self.modeswitch.get() == 1 else "light")

    def start_search(self):
        thema = self.entry.get().strip()
        if thema:
            self.output.delete("0.0", "end")
            self.output.insert("0.0", "Suche läuft...")
            threading.Thread(target=self.run_wiki_search, args=(thema,), daemon=True).start()

    def run_wiki_search(self, thema):
        try:
            ergebnis = wikipedia.summary(thema, sentences=7, auto_suggest=False)
            self.output.delete("0.0", "end")
            self.output.insert("0.0", ergebnis)
        except:
            self.output.delete("0.0", "end")
            self.output.insert("0.0", "Fehler: Thema nicht gefunden.")

    def copy_to_clipboard(self):
        self.clipboard_clear()
        self.clipboard_append(self.output.get("0.0", "end"))

    def start_speaking(self):
        if self.is_speaking:
            self.is_speaking = False
            return
        text = self.output.get("0.0", "end").strip()
        if text and text != "Suche läuft...":
            self.is_speaking = True
            self.speak_btn.configure(text="🛑 Stopp", fg_color="red")
            threading.Thread(target=self.run_speech, args=(text,), daemon=True).start()

    def run_speech(self, text):
        try:
            engine = pyttsx3.init()
            voices = engine.getProperty('voices')
            
            # Stimme auswählen (Männlich = Index 0, Weiblich = Index 1)
            idx = 1 if self.gender_selection.get() == "Weiblich" else 0
            if len(voices) > idx:
                engine.setProperty('voice', voices[idx].id)
            
            for s in text.split('.'):
                if not self.is_speaking: break
                engine.setProperty('rate', self.speed_slider.get())
                engine.say(s)
                engine.runAndWait()
        finally:
            self.is_speaking = False
            self.speak_btn.configure(text="🔊 Vorlesen", fg_color="green")

    def save_settings(self):
        settings = {
            "dark": self.modeswitch.get(), 
            "speed": self.speed_slider.get(),
            "Schriftarten": self.font_selection.get(),
            "gender": self.gender_selection.get(),
            "trans": self.trns.get()
        }
        with open(self.settings_file, "w") as f:
            json.dump(settings, f)

    def load_settings(self):
        if os.path.exists(self.settings_file):
            try:
                with open(self.settings_file, "r") as f:
                    s = json.load(f)
                    self.speed_slider.set(s.get("speed", 170))
                    self.trns.set(s.get("trans", 1.0))
                    self.attributes("-alpha", s.get("trans", 1.0))
                    self.font_selection.set(s.get("Schriftarten", "Inter"))
                    self.change_font(s.get("Schriftarten", "Inter"))
                    self.gender_selection.set(s.get("gender", "Weiblich"))
            except: pass

if __name__ == "__main__":
    app = WikipediaApp()
    app.mainloop()