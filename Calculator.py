"""
Модерен калкулатор в стил Windows 11 - Версия 3
- Светла / тъмна тема
- Научен режим (sin, cos, tan, log, ln, pi, e)
- Панел с история
Изисква: pip install customtkinter
"""
import customtkinter as ctk
import tkinter as tk
import math

ctk.set_appearance_mode("dark")

THEMES = {
    "dark":  dict(bg="#202020", num="#3b3b3b", num_hover="#323232",
                  op="#323232", op_hover="#3b3b3b", text="white",
                  sub="#9a9a9a", accent="#4cc2ff", accent_hover="#47b1e8",
                  accent_text="black", panel="#2b2b2b"),
    "light": dict(bg="#f3f3f3", num="#ffffff", num_hover="#f9f9f9",
                  op="#f9f9f9", op_hover="#ffffff", text="black",
                  sub="#666666", accent="#0067c0", accent_hover="#1975c5",
                  accent_text="white", panel="#ffffff"),
}

class Calculator(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("Калкулатор")
        self.geometry("360x560")
        self.resizable(False, False)

        self.theme_name = "dark"
        self.scientific = False
        self.history_open = False
        self.expression = ""
        self.history_items = []
        self.all_buttons = []  # (button, kind)

        # --- Горна лента ---
        top = ctk.CTkFrame(self, fg_color="transparent")
        top.pack(fill="x", padx=12, pady=(10, 0))
        self.btn_sci = self._top_btn(top, "Научен", self.toggle_scientific)
        self.btn_sci.pack(side="left")
        self.btn_hist = self._top_btn(top, "↺", self.toggle_history)
        self.btn_hist.pack(side="right", padx=(6, 0))
        self.btn_theme = self._top_btn(top, "☀", self.toggle_theme)
        self.btn_theme.pack(side="right")

        # --- Основна област: калкулатор + история ---
        self.main = ctk.CTkFrame(self, fg_color="transparent")
        self.main.pack(fill="both", expand=True)

        self.calc_frame = ctk.CTkFrame(self.main, fg_color="transparent")
        self.calc_frame.pack(side="left", fill="both", expand=True)

        # Дисплей - поправен: обикновен Segoe UI bold + фиксирана височина
        self.history_var = ctk.StringVar(value="")
        self.result_var = ctk.StringVar(value="0")

        # Обикновени tk.Label - native Windows, не изчезват при screenshot
        self.lbl_history = tk.Label(
            self.calc_frame, textvariable=self.history_var,
            font=("Segoe UI", 14), anchor="e", justify="right", bd=0)
        self.lbl_history.pack(fill="x", padx=20, pady=(16, 0))

        self.lbl_result = tk.Label(
            self.calc_frame, textvariable=self.result_var,
            font=("Segoe UI", 48, "bold"), anchor="e", justify="right", bd=0)
        self.lbl_result.pack(fill="x", padx=20, pady=(0, 8))

        # Научен панел (скрит в началото)
        self.sci_frame = ctk.CTkFrame(self.calc_frame, fg_color="transparent")
        sci_buttons = [["sin", "cos", "tan", "π"],
                       ["ln", "log", "e", "^"],
                       ["(", ")", "n!", "mod"]]
        for r, row in enumerate(sci_buttons):
            self.sci_frame.columnconfigure(r, weight=1)
            for c, text in enumerate(row):
                b = ctk.CTkButton(self.sci_frame, text=text, corner_radius=8,
                                  font=("Segoe UI", 15), height=40,
                                  command=lambda t=text: self.on_click(t))
                b.grid(row=r, column=c, sticky="nsew", padx=2, pady=2)
                self.all_buttons.append((b, "op"))

        # Стандартни бутони
        buttons = [
            [("%","func"),("CE","func"),("C","func"),("⌫","func")],
            [("1/x","func"),("x²","func"),("√x","func"),("÷","op")],
            [("7","num"),("8","num"),("9","num"),("×","op")],
            [("4","num"),("5","num"),("6","num"),("-","op")],
            [("1","num"),("2","num"),("3","num"),("+","op")],
            [("±","num"),("0","num"),(".","num"),("=","equal")],
        ]
        grid = ctk.CTkFrame(self.calc_frame, fg_color="transparent")
        grid.pack(fill="both", expand=True, padx=12, pady=12)
        for i in range(4):
            grid.columnconfigure(i, weight=1)
        for i in range(len(buttons)):
            grid.rowconfigure(i, weight=1)
        for r, row in enumerate(buttons):
            for c, (text, kind) in enumerate(row):
                b = ctk.CTkButton(grid, text=text, corner_radius=8,
                                  font=("Segoe UI", 18 if kind=="num" else 16),
                                  command=lambda t=text: self.on_click(t))
                b.grid(row=r, column=c, sticky="nsew", padx=2, pady=2)
                self.all_buttons.append((b, kind))

        # Панел с история (скрит в началото)
        self.hist_frame = ctk.CTkFrame(self.main, width=220, corner_radius=0)
        ctk.CTkLabel(self.hist_frame, text="История",
                     font=("Segoe UI", 16, "bold")).pack(anchor="w", padx=14, pady=12)
        self.hist_scroll = ctk.CTkScrollableFrame(self.hist_frame, fg_color="transparent")
        self.hist_scroll.pack(fill="both", expand=True, padx=6)
        self.lbl_empty = ctk.CTkLabel(self.hist_scroll, text="Още няма изчисления",
                                      font=("Segoe UI", 13))
        self.lbl_empty.pack(pady=10)
        ctk.CTkButton(self.hist_frame, text="Изчисти историята", corner_radius=8,
                      command=self.clear_history).pack(padx=12, pady=12, fill="x")

        self.bind("<Key>", self.on_key)
        self.apply_theme()

    def _top_btn(self, parent, text, cmd):
        return ctk.CTkButton(parent, text=text, width=44, height=34,
                             corner_radius=8, font=("Segoe UI", 15), command=cmd)

    # ---------- Тема ----------
    def toggle_theme(self):
        self.theme_name = "light" if self.theme_name == "dark" else "dark"
        ctk.set_appearance_mode(self.theme_name)
        self.btn_theme.configure(text="🌙" if self.theme_name == "light" else "☀")
        self.apply_theme()

    def apply_theme(self):
        t = THEMES[self.theme_name]
        self.configure(fg_color=t["bg"])
        self.lbl_result.configure(fg=t["text"], bg=t["bg"])
        self.lbl_history.configure(fg=t["sub"], bg=t["bg"])
        self.hist_frame.configure(fg_color=t["panel"])
        styles = {
            "num":   dict(fg_color=t["num"], hover_color=t["num_hover"], text_color=t["text"]),
            "op":    dict(fg_color=t["op"], hover_color=t["op_hover"], text_color=t["text"]),
            "func":  dict(fg_color=t["op"], hover_color=t["op_hover"], text_color=t["text"]),
            "equal": dict(fg_color=t["accent"], hover_color=t["accent_hover"], text_color=t["accent_text"]),
        }
        for btn, kind in self.all_buttons:
            btn.configure(**styles[kind])
        for btn in (self.btn_sci, self.btn_hist, self.btn_theme):
            btn.configure(**styles["op"])

    # ---------- Панели ----------
    def _resize(self):
        w = 360 + (240 if self.history_open else 0)
        h = 560 + (140 if self.scientific else 0)
        self.geometry(f"{w}x{h}")

    def toggle_scientific(self):
        self.scientific = not self.scientific
        if self.scientific:
            self.sci_frame.pack(fill="x", padx=12, pady=(0, 4),
                                after=self.lbl_result)
        else:
            self.sci_frame.pack_forget()
        self._resize()

    def toggle_history(self):
        self.history_open = not self.history_open
        if self.history_open:
            self.hist_frame.pack(side="right", fill="y")
            self.hist_frame.pack_propagate(False)
        else:
            self.hist_frame.pack_forget()
        self._resize()

    def add_history(self, expr, result):
        self.history_items.append((expr, result))
        self.lbl_empty.pack_forget()
        t = THEMES[self.theme_name]
        btn = ctk.CTkButton(
            self.hist_scroll, text=f"{expr} =\n{result}", anchor="e",
            fg_color="transparent", hover_color=t["op_hover"],
            text_color=t["text"], font=("Segoe UI", 15), corner_radius=8,
            command=lambda r=result: self.use_history(r))
        btn.pack(fill="x", pady=2)

    def use_history(self, result):
        self.expression = str(result)
        self.result_var.set(self.expression)

    def clear_history(self):
        self.history_items.clear()
        for w in self.hist_scroll.winfo_children():
            w.destroy()
        self.lbl_empty = ctk.CTkLabel(self.hist_scroll, text="Още няма изчисления",
                                      font=("Segoe UI", 13))
        self.lbl_empty.pack(pady=10)

    # ---------- Логика ----------
    def on_key(self, event):
        if event.char in "0123456789.+-*/%()":
            self.on_click(event.char.replace("*","×").replace("/","÷"))
        elif event.keysym in ("Return","KP_Enter"):
            self.on_click("=")
        elif event.keysym == "BackSpace":
            self.on_click("⌫")
        elif event.keysym == "Escape":
            self.on_click("C")

    def _eval(self, expr):
        expr = (expr.replace("×","*").replace("÷","/").replace("^","**")
                    .replace("π","pi").replace("mod","%"))
        ns = {"sin": lambda x: math.sin(math.radians(x)),
              "cos": lambda x: math.cos(math.radians(x)),
              "tan": lambda x: math.tan(math.radians(x)),
              "ln": math.log, "log": math.log10,
              "pi": math.pi, "e": math.e, "sqrt": math.sqrt}
        return eval(expr, {"__builtins__": {}}, ns)

    @staticmethod
    def _fmt(v):
        return str(int(v)) if float(v).is_integer() else str(round(float(v), 10))

    def on_click(self, key):
        try:
            if key == "C":
                self.expression = ""; self.history_var.set(""); self.result_var.set("0")
            elif key == "CE":
                self.expression = ""; self.result_var.set("0")
            elif key == "⌫":
                self.expression = self.expression[:-1]
                self.result_var.set(self.expression or "0")
            elif key == "=":
                if not self.expression:
                    return
                result = self._fmt(self._eval(self.expression))
                self.history_var.set(self.expression + " =")
                self.add_history(self.expression, result)
                self.result_var.set(result)
                self.expression = result
            elif key == "±":
                self.expression = self.expression[1:] if self.expression.startswith("-") \
                    else ("-" + self.expression if self.expression else "")
                self.result_var.set(self.expression or "0")
            elif key in ("x²","√x","1/x","%","n!"):
                val = float(self._eval(self.expression))
                result = {"x²": val**2, "√x": math.sqrt(val), "1/x": 1/val,
                          "%": val/100, "n!": math.factorial(int(val))}[key]
                self.history_var.set(f"{key}({val:g})")
                self.expression = self._fmt(result)
                self.result_var.set(self.expression)
                self.add_history(self.history_var.get(), self.expression)
            elif key in ("sin","cos","tan","ln","log"):
                self.expression += key + "("
                self.result_var.set(self.expression)
            elif key == "mod":
                self.expression += " mod "
                self.result_var.set(self.expression)
            else:
                if self.expression in ("", "0") and (key.isdigit() or key in "πe("):
                    self.expression = key
                else:
                    self.expression += key
                self.result_var.set(self.expression)
        except Exception:
            self.result_var.set("Грешка")
            self.expression = ""

if __name__ == "__main__":
    Calculator().mainloop()
