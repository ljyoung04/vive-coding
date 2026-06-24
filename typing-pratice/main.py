import time
import tkinter as tk
from tkinter import filedialog, messagebox, ttk


DEFAULT_CODE = """def fibonacci(n):
    if n <= 1:
        return n

    return fibonacci(n - 1) + fibonacci(n - 2)


for i in range(10):
    print(i, fibonacci(i))
"""

TEXT = {
    "title": "\ucf54\ub4dc \ud0c0\uc774\ud551 \uc5f0\uc2b5",
    "open_file": "\ud30c\uc77c \uc5f4\uae30",
    "start": "\uc5f0\uc2b5 \uc2dc\uc791",
    "setup_help": "\uc5f0\uc2b5\ud560 \ucf54\ub4dc\ub97c \ubd99\uc5ec\ub123\uac70\ub098 \ucf54\ub4dc \ud30c\uc77c\uc744 \ubd88\ub7ec\uc624\uc138\uc694.",
    "choose_file": "\uc5f0\uc2b5\ud560 \ucf54\ub4dc \ud30c\uc77c \uc120\ud0dd",
    "open_failed": "\ud30c\uc77c \uc5f4\uae30 \uc2e4\ud328",
    "no_code": "\ucf54\ub4dc\uac00 \uc5c6\uc2b5\ub2c8\ub2e4",
    "enter_code": "\uc5f0\uc2b5\ud560 \ucf54\ub4dc\ub97c \uba3c\uc800 \uc785\ub825\ud558\uc138\uc694.",
    "back": "\ub4a4\ub85c",
    "reset": "\ucd08\uae30\ud654",
    "progress": "\uc9c4\ud589\ub960",
    "accuracy": "\uc815\ud655\ub3c4",
    "errors": "\uc624\ud0c0",
    "line": "\uc904",
    "col": "\uce78",
    "complete": "\uc644\ub8cc",
    "complete_message": "\uc5f0\uc2b5\uc744 \uc644\ub8cc\ud588\uc2b5\ub2c8\ub2e4!",
}


class TypingPracticeApp(tk.Tk):
    BG = "#0b0f14"
    PANEL_BG = "#111827"
    TOOLBAR_BG = "#161f2a"
    TEXT_FG = "#f9fafb"
    MUTED_FG = "#6b7280"
    ACCENT = "#60a5fa"
    ERROR_FG = "#fecaca"
    ERROR_BG = "#7f1d1d"
    CURRENT_BG = "#334155"

    def __init__(self):
        super().__init__()
        self.title("Code Typing Practice")
        self.geometry("1100x720")
        self.minsize(900, 560)

        self.target_code = DEFAULT_CODE
        self.typed_chars = []
        self.start_time = None
        self.completed = False

        self._configure_style()
        self._build_setup_view()

    def _configure_style(self):
        self.configure(bg=self.BG)
        style = ttk.Style(self)
        style.theme_use("clam")
        style.configure("TFrame", background=self.BG)
        style.configure("Toolbar.TFrame", background=self.TOOLBAR_BG)
        style.configure("TLabel", background=self.BG, foreground=self.TEXT_FG)
        style.configure("Title.TLabel", font=("Segoe UI", 18, "bold"))
        style.configure("Metric.TLabel", font=("Segoe UI", 11, "bold"))
        style.configure(
            "TButton",
            padding=(12, 7),
            background="#1f2937",
            foreground=self.TEXT_FG,
            bordercolor="#374151",
            lightcolor="#374151",
            darkcolor="#111827",
        )
        style.map(
            "TButton",
            background=[("active", "#374151"), ("pressed", "#0f172a")],
            foreground=[("disabled", "#9ca3af")],
        )

    def _clear_root(self):
        for child in self.winfo_children():
            child.destroy()

    def _build_setup_view(self):
        self._clear_root()

        container = ttk.Frame(self, padding=18)
        container.pack(fill=tk.BOTH, expand=True)

        header = ttk.Frame(container)
        header.pack(fill=tk.X, pady=(0, 12))

        ttk.Label(header, text=TEXT["title"], style="Title.TLabel").pack(side=tk.LEFT)

        actions = ttk.Frame(header)
        actions.pack(side=tk.RIGHT)
        ttk.Button(actions, text=TEXT["open_file"], command=self._load_code_file).pack(side=tk.LEFT, padx=(0, 8))
        ttk.Button(actions, text=TEXT["start"], command=self._start_practice).pack(side=tk.LEFT)

        ttk.Label(
            container,
            text=TEXT["setup_help"],
        ).pack(anchor=tk.W, pady=(0, 8))

        editor_frame = ttk.Frame(container)
        editor_frame.pack(fill=tk.BOTH, expand=True)

        self.code_editor = tk.Text(
            editor_frame,
            wrap=tk.NONE,
            undo=True,
            font=("Consolas", 12),
            bg=self.PANEL_BG,
            fg=self.TEXT_FG,
            insertbackground=self.ACCENT,
            selectbackground="#1d4ed8",
            relief=tk.FLAT,
            padx=12,
            pady=12,
        )
        self.code_editor.insert("1.0", self.target_code)
        self.code_editor.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        y_scroll = ttk.Scrollbar(editor_frame, orient=tk.VERTICAL, command=self.code_editor.yview)
        y_scroll.pack(side=tk.RIGHT, fill=tk.Y)
        self.code_editor.configure(yscrollcommand=y_scroll.set)

        x_scroll = ttk.Scrollbar(container, orient=tk.HORIZONTAL, command=self.code_editor.xview)
        x_scroll.pack(fill=tk.X)
        self.code_editor.configure(xscrollcommand=x_scroll.set)

        self.code_editor.bind("<Tab>", self._insert_tab)

    def _load_code_file(self):
        path = filedialog.askopenfilename(
            title=TEXT["choose_file"],
            filetypes=[
                ("Code files", "*.py *.js *.ts *.tsx *.jsx *.java *.c *.cpp *.cs *.go *.rs *.html *.css *.json *.md *.txt"),
                ("All files", "*.*"),
            ],
        )
        if not path:
            return

        try:
            with open(path, "r", encoding="utf-8") as file:
                content = file.read()
        except UnicodeDecodeError:
            with open(path, "r", encoding="cp949") as file:
                content = file.read()
        except OSError as exc:
            messagebox.showerror(TEXT["open_failed"], str(exc))
            return

        self.code_editor.delete("1.0", tk.END)
        self.code_editor.insert("1.0", content)

    def _start_practice(self):
        code = self.code_editor.get("1.0", "end-1c")
        if not code:
            messagebox.showwarning(TEXT["no_code"], TEXT["enter_code"])
            return

        self.target_code = code
        self._reset_state()
        self._build_practice_view()

    def _reset_state(self):
        self.typed_chars = []
        self.start_time = None
        self.completed = False

    def _build_practice_view(self):
        self._clear_root()

        toolbar = ttk.Frame(self, style="Toolbar.TFrame", padding=(14, 10))
        toolbar.pack(fill=tk.X)

        ttk.Button(toolbar, text=TEXT["back"], command=self._build_setup_view).pack(side=tk.LEFT)
        ttk.Button(toolbar, text=TEXT["reset"], command=self._reset_practice).pack(side=tk.LEFT, padx=(8, 0))

        self.progress_label = ttk.Label(toolbar, text=f"{TEXT['progress']} 0%", style="Metric.TLabel")
        self.progress_label.pack(side=tk.LEFT, padx=(24, 0))
        self.accuracy_label = ttk.Label(toolbar, text=f"{TEXT['accuracy']} 100%", style="Metric.TLabel")
        self.accuracy_label.pack(side=tk.LEFT, padx=(18, 0))
        self.wpm_label = ttk.Label(toolbar, text="WPM 0", style="Metric.TLabel")
        self.wpm_label.pack(side=tk.LEFT, padx=(18, 0))
        self.error_label = ttk.Label(toolbar, text=f"{TEXT['errors']} 0", style="Metric.TLabel")
        self.error_label.pack(side=tk.LEFT, padx=(18, 0))

        self.position_label = ttk.Label(toolbar, text=f"{TEXT['line']} 1, {TEXT['col']} 1", style="Metric.TLabel")
        self.position_label.pack(side=tk.RIGHT)

        body = ttk.Frame(self, padding=14)
        body.pack(fill=tk.BOTH, expand=True)

        self.practice_text = tk.Text(
            body,
            wrap=tk.NONE,
            undo=False,
            font=("Consolas", 13),
            bg=self.PANEL_BG,
            fg=self.MUTED_FG,
            insertbackground=self.ACCENT,
            selectbackground="#1d4ed8",
            relief=tk.FLAT,
            padx=16,
            pady=16,
        )
        self.practice_text.insert("1.0", self.target_code)
        self.practice_text.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        y_scroll = ttk.Scrollbar(body, orient=tk.VERTICAL, command=self.practice_text.yview)
        y_scroll.pack(side=tk.RIGHT, fill=tk.Y)
        self.practice_text.configure(yscrollcommand=y_scroll.set)

        x_scroll = ttk.Scrollbar(self, orient=tk.HORIZONTAL, command=self.practice_text.xview)
        x_scroll.pack(fill=tk.X, padx=14, pady=(0, 14))
        self.practice_text.configure(xscrollcommand=x_scroll.set)

        self.practice_text.tag_configure("ghost", foreground=self.MUTED_FG)
        self.practice_text.tag_configure("correct", foreground=self.TEXT_FG)
        self.practice_text.tag_configure("wrong", foreground=self.ERROR_FG, background=self.ERROR_BG)
        self.practice_text.tag_configure("current", background=self.CURRENT_BG, underline=True)

        self.practice_text.bind("<KeyPress>", self._handle_practice_key)
        self.practice_text.bind("<Tab>", self._handle_tab_key)
        self.practice_text.bind("<Shift-Tab>", self._handle_tab_key)
        self.practice_text.bind("<Button-1>", self._focus_practice_text)
        self.practice_text.bind("<Control-a>", lambda event: "break")
        self.practice_text.bind("<Control-v>", lambda event: "break")
        self.practice_text.bind("<Control-x>", lambda event: "break")
        self.practice_text.bind("<Control-z>", lambda event: "break")
        self.practice_text.focus_set()

        self._refresh_practice_text()
        self._update_metrics()

    def _handle_practice_key(self, event):
        if event.keysym == "BackSpace":
            self._erase_last_char()
            return "break"

        if event.keysym in {"Left", "Right", "Up", "Down", "Home", "End", "Prior", "Next"}:
            return "break"

        char = self._event_to_char(event)
        if char is None:
            return "break"

        return self._type_char(char)

    def _handle_tab_key(self, event):
        index = len(self.typed_chars)
        if index >= len(self.target_code):
            return "break"

        if self.target_code[index] == "\t":
            return self._type_text("\t")

        if self.target_code[index] == " ":
            return self._type_text(self._target_tab_spaces(index))

        return "break"

    def _type_char(self, char):
        return self._type_text(char)

    def _type_text(self, text):
        if len(self.typed_chars) >= len(self.target_code):
            return "break"

        if self.start_time is None:
            self.start_time = time.monotonic()

        for char in text:
            index = len(self.typed_chars)
            if index >= len(self.target_code):
                break
            self.typed_chars.append(char)
            self._replace_char(index, char)

        self._refresh_practice_text()
        self._update_metrics()
        self._check_complete()
        return "break"

    def _target_tab_spaces(self, offset):
        line_start = self.target_code.rfind("\n", 0, offset) + 1
        column = offset - line_start
        next_tab_stop = ((column // 4) + 1) * 4
        desired_count = max(next_tab_stop - column, 1)

        available_count = 0
        index = offset
        while index < len(self.target_code) and self.target_code[index] == " ":
            available_count += 1
            index += 1

        return " " * min(desired_count, available_count)

    def _event_to_char(self, event):
        if event.keysym == "Return":
            return "\n"
        if event.keysym == "Tab":
            return None
        if event.keysym == "space":
            return " "
        if len(event.char) == 1 and event.char >= " ":
            return event.char
        return None

    def _erase_last_char(self):
        if not self.typed_chars:
            return

        index = len(self.typed_chars) - 1
        self.typed_chars.pop()
        self._replace_char(index, self.target_code[index])
        self.completed = False
        self._refresh_practice_text()
        self._update_metrics()

    def _replace_char(self, offset, char):
        start = self._offset_to_index(offset)
        end = self._offset_to_index(offset + 1)
        self.practice_text.delete(start, end)
        self.practice_text.insert(start, char)

    def _refresh_practice_text(self):
        for tag in ("ghost", "correct", "wrong", "current"):
            self.practice_text.tag_remove(tag, "1.0", tk.END)

        target_len = len(self.target_code)
        typed_len = len(self.typed_chars)

        if typed_len < target_len:
            self.practice_text.tag_add("ghost", self._offset_to_index(typed_len), tk.END)

        for index, char in enumerate(self.typed_chars):
            tag = "correct" if char == self.target_code[index] else "wrong"
            self.practice_text.tag_add(tag, self._offset_to_index(index), self._offset_to_index(index + 1))

        if typed_len < target_len:
            current = self._offset_to_index(typed_len)
            self.practice_text.tag_add("current", current, self._offset_to_index(typed_len + 1))
            self.practice_text.mark_set(tk.INSERT, current)
            self.practice_text.see(current)
        else:
            self.practice_text.mark_set(tk.INSERT, tk.END)

    def _update_metrics(self):
        typed_len = len(self.typed_chars)
        target_len = max(len(self.target_code), 1)
        correct = sum(
            1
            for index, char in enumerate(self.typed_chars)
            if index < len(self.target_code) and char == self.target_code[index]
        )
        errors = typed_len - correct
        accuracy = (correct / typed_len * 100) if typed_len else 100
        progress = min(typed_len / target_len * 100, 100)

        elapsed = 0 if self.start_time is None else max(time.monotonic() - self.start_time, 0.1)
        wpm = 0 if not typed_len else int((correct / 5) / (elapsed / 60))

        self.progress_label.configure(text=f"{TEXT['progress']} {progress:.0f}%")
        self.accuracy_label.configure(text=f"{TEXT['accuracy']} {accuracy:.0f}%")
        self.wpm_label.configure(text=f"WPM {wpm}")
        self.error_label.configure(text=f"{TEXT['errors']} {errors}")

        line, column = self._line_column_for_offset(min(typed_len, len(self.target_code)))
        self.position_label.configure(text=f"{TEXT['line']} {line}, {TEXT['col']} {column}")

    def _check_complete(self):
        if self.completed:
            return
        if len(self.typed_chars) != len(self.target_code):
            return
        if "".join(self.typed_chars) != self.target_code:
            return

        self.completed = True
        messagebox.showinfo(TEXT["complete"], TEXT["complete_message"])

    def _focus_practice_text(self, event):
        self.practice_text.focus_set()
        self._refresh_practice_text()
        return "break"

    def _offset_to_index(self, offset):
        return f"1.0 + {offset} chars"

    def _line_column_for_offset(self, offset):
        before = self.target_code[:offset]
        line = before.count("\n") + 1
        last_newline = before.rfind("\n")
        column = offset + 1 if last_newline == -1 else offset - last_newline
        return line, column

    def _insert_tab(self, event):
        event.widget.insert(tk.INSERT, "\t")
        return "break"

    def _reset_practice(self):
        self._reset_state()
        self.practice_text.delete("1.0", tk.END)
        self.practice_text.insert("1.0", self.target_code)
        self._refresh_practice_text()
        self._update_metrics()
        self.practice_text.focus_set()


if __name__ == "__main__":
    app = TypingPracticeApp()
    app.mainloop()
