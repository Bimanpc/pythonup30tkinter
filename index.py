import tkinter as tk
from tkinter import filedialog, messagebox, scrolledtext, ttk
import subprocess
import sys

class SimpleIDE:
    def __init__(self, root):
        self.root = root
        self.root.title("Simple Python IDE")
        self.root.geometry("1000x700")
        
        self.current_file = None
        
        # Main menu
        self.create_menu()
        
        # Create main frame
        main_frame = tk.Frame(root)
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        # Left panel - Code editor
        left_frame = tk.Frame(main_frame, width=650)
        left_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        
        # Text editor with scrollbar
        editor_frame = tk.Frame(left_frame)
        editor_frame.pack(fill=tk.BOTH, expand=True)
        
        scrollbar_x = tk.Scrollbar(editor_frame, orient=tk.HORIZONTAL)
        scrollbar_y = tk.Scrollbar(editor_frame, orient=tk.VERTICAL)
        
        self.editor = scrolledtext.ScrolledText(
            editor_frame,
            wrap=tk.NONE,
            font=("Consolas", 12),
            undo=True,
            yscrollcommand=scrollbar_y.set,
            xscrollcommand=scrollbar_x.set
        )
        self.editor.pack(fill=tk.BOTH, expand=True)
        
        scrollbar_x.config(command=self.editor.xview)
        scrollbar_y.config(command=self.editor.yview)
        
        # Right panel - Output console
        right_frame = tk.Frame(main_frame, width=350, bg="#f0f0f0")
        right_frame.pack(side=tk.RIGHT, fill=tk.BOTH, padx=(5, 0))
        
        output_label = tk.Label(right_frame, text="Output Console", 
                               bg="#f0f0f0", font=("Arial", 12, "bold"))
        output_label.pack(pady=(10, 5))
        
        self.output = scrolledtext.ScrolledText(
            right_frame,
            wrap=tk.WORD,
            font=("Consolas", 11),
            state='disabled',
            bg="#1e1e1e",
            fg="#ffffff"
        )
        self.output.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        # Status bar
        self.status_bar = tk.Label(root, text="Ready | Line 1, Col 1", 
                                   bd=1, relief=tk.SUNKEN, anchor=tk.W)
        self.status_bar.pack(side=tk.BOTTOM, fill=tk.X)
        
        # Bind events
        self.editor.bind('<KeyRelease>', self.on_key_release)
        self.editor.bind('<ButtonRelease>', self.update_status)
        
        # Configure tags for syntax highlighting
        self.setup_syntax_highlighting()
    
    def create_menu(self):
        menubar = tk.Menu(self.root)
        
        # File menu
        file_menu = tk.Menu(menubar, tearoff=0)
        file_menu.add_command(label="New", command=self.new_file)
        file_menu.add_command(label="Open", command=self.open_file)
        file_menu.add_command(label="Save", command=self.save_file)
        file_menu.add_command(label="Save As", command=self.save_as_file)
        file_menu.add_separator()
        file_menu.add_command(label="Exit", command=self.root.quit)
        menubar.add_cascade(label="File", menu=file_menu)
        
        # Edit menu
        edit_menu = tk.Menu(menubar, tearoff=0)
        edit_menu.add_command(label="Undo", command=self.editor.edit_undo)
        edit_menu.add_command(label="Redo", command=self.editor.edit_redo)
        edit_menu.add_separator()
        edit_menu.add_command(label="Cut", command=lambda: self.editor.event_generate("<<Cut>>"))
        edit_menu.add_command(label="Copy", command=lambda: self.editor.event_generate("<<Copy>>"))
        edit_menu.add_command(label="Paste", command=lambda: self.editor.event_generate("<<Paste>>"))
        menubar.add_cascade(label="Edit", menu=edit_menu)
        
        # Run menu
        run_menu = tk.Menu(menubar, tearoff=0)
        run_menu.add_command(label="Run Python File", command=self.run_code)
        menubar.add_cascade(label="Run", menu=run_menu)
        
        # Help menu
        help_menu = tk.Menu(menubar, tearoff=0)
        help_menu.add_command(label="About", command=self.about)
        menubar.add_cascade(label="Help", menu=help_menu)
        
        self.root.config(menu=menubar)
    
    def setup_syntax_highlighting(self):
        keywords = [
            'def', 'class', 'import', 'from', 'return', 'if', 'else', 'elif',
            'for', 'while', 'break', 'continue', 'pass', 'lambda', 'try', 'except',
            'finally', 'with', 'as', 'True', 'False', 'None', 'and', 'or', 'not'
        ]
        
        # Keywords
        self.editor.tag_config('keyword', foreground='#CC7832')
        # Strings
        self.editor.tag_config('string', foreground='#6A8759')
        # Numbers
        self.editor.tag_config('number', foreground='#6897BB')
        # Comments
        self.editor.tag_config('comment', foreground='#808080')
        # Functions
        self.editor.tag_config('function', foreground='#FFC66D')
        # Errors in output
        self.output.tag_config('error', foreground='#ff4444')
    
    def highlight_syntax(self, event=None):
        text_content = self.editor.get("1.0", tk.END)
        
        # Clear all tags
        for tag in ['keyword', 'string', 'number', 'comment', 'function']:
            self.editor.tag_remove(tag, "1.0", tk.END)
        
        # Highlight comments (single line)
        start = "1.0"
        while True:
            pos = self.editor.search('#', start, stopindex=tk.END)
            if not pos:
                break
            end = f"{pos} lineend"
            self.editor.tag_add('comment', pos, end)
            start = end
        
        # Highlight strings (simple matching)
        for quote in ['"""', "'''", '"', "'"]:
            start = "1.0"
            while True:
                pos = self.editor.search(quote, start, stopindex=tk.END)
                if not pos:
                    break
                next_pos = self.editor.index(f"{pos}+{len(quote)}c")
                end_quote = self.editor.search(quote, next_pos, stopindex=tk.END)
                if end_quote:
                    if quote in ['"""', "'''"]:
                        next_end = self.editor.index(f"{end_quote}+{len(quote)}c")
                    else:
                        next_end = f"{end_quote}+{len(quote)}c"
                    self.editor.tag_add('string', pos, next_end)
                    start = next_end
                else:
                    break
        
        # Highlight keywords
        for keyword in keywords:
            pattern = rf'\b{keyword}\b'
            start = "1.0"
            while True:
                pos = self.editor.search(keyword, start, stopindex=tk.END)
                if not pos:
                    break
                try:
                    # Check word boundaries
                    before = self.editor.get(f"{pos}-1c", pos)
                    after = self.editor.get(pos, f"{pos}+1c")
                    if not (before.isalnum() or after.isalnum()):
                        self.editor.tag_add('keyword', pos, f"{pos}+{len(keyword)}c")
                    start = f"{pos}+{len(keyword)}c"
                except:
                    start = f"{pos}+1c"
        
        # Highlight function definitions
        start = "1.0"
        while True:
            pos = self.editor.search('def ', start, stopindex=tk.END)
            if not pos:
                break
            func_start = f"{pos}+4c"
            func_name_end = self.editor.search('(', func_start, stopindex=tk.END)
            if func_name_end:
                self.editor.tag_add('function', func_start, func_name_end)
            start = func_name_end
    
    def on_key_release(self, event=None):
        self.update_status(event)
        # Debounce syntax highlighting (call after typing stops briefly)
        self.root.after(500, self.highlight_syntax)
    
    def update_status(self, event=None):
        cursor_pos = self.editor.index(tk.INSERT)
        line, col = cursor_pos.split('.')
        self.status_bar.config(text=f"Ready | Line {line}, Col {col}")
    
    def new_file(self):
        self.editor.delete("1.0", tk.END)
        self.current_file = None
        self.root.title("Simple Python IDE - Untitled")
    
    def open_file(self):
        filepath = filedialog.askopenfilename(
            defaultextension=".py",
            filetypes=[("Python files", "*.py"), ("All files", "*.*")]
        )
        if filepath:
            try:
                with open(filepath, 'r', encoding='utf-8') as f:
                    content = f.read()
                self.editor.delete("1.0", tk.END)
                self.editor.insert("1.0", content)
                self.current_file = filepath
                self.root.title(f"Simple Python IDE - {filepath}")
                self.highlight_syntax()
            except Exception as e:
                messagebox.showerror("Error", f"Could not open file: {str(e)}")
    
    def save_file(self):
        if self.current_file:
            try:
                content = self.editor.get("1.0", tk.END)
                with open(self.current_file, 'w', encoding='utf-8') as f:
                    f.write(content)
                self.status_bar.config(text=f"Saved: {self.current_file}")
            except Exception as e:
                messagebox.showerror("Error", f"Could not save file: {str(e)}")
        else:
            self.save_as_file()
    
    def save_as_file(self):
        filepath = filedialog.asksaveasfilename(
            defaultextension=".py",
            filetypes=[("Python files", "*.py"), ("All files", "*.*")]
        )
        if filepath:
            self.current_file = filepath
            self.root.title(f"Simple Python IDE - {filepath}")
            self.save_file()
    
    def run_code(self):
        filename = self.current_file if self.current_file else "temp.py"
        
        # Save current content first
        content = self.editor.get("1.0", tk.END)
        
        try:
            with open(filename, 'w', encoding='utf-8') as f:
                f.write(content)
            
            # Enable output
            self.output.config(state='normal')
            self.output.delete("1.0", tk.END)
            
            # Execute the file
            result = subprocess.run(
                [sys.executable, filename],
                capture_output=True,
                text=True,
                timeout=30
            )
            
            # Show output
            if result.stdout:
                self.output.insert(tk.END, result.stdout)
            if result.stderr:
                self.output.insert(tk.END, result.stderr, 'error')
            
            if result.returncode == 0:
                self.output.insert(tk.END, "\n--- Execution completed successfully ---\n")
            else:
                self.output.insert(tk.END, f"\n--- Exit code: {result.returncode} ---\n")
            
            self.output.config(state='disabled')
            
        except subprocess.TimeoutExpired:
            self.output.config(state='normal')
            self.output.insert(tk.END, "Execution timed out (>30 seconds)\n")
            self.output.config(state='disabled')
        except Exception as e:
            self.output.config(state='normal')
            self.output.insert(tk.END, f"Error executing: {str(e)}\n")
            self.output.config(state='disabled')
    
    def about(self):
        messagebox.showinfo(
            "About Simple IDE",
            "Simple Python IDE v1.0\n\nBuilt with Python & Tkinter\nFeatures:\n- Syntax highlighting\n- File operations\n- Code execution\n- Error console"
        )


if __name__ == "__main__":
    root = tk.Tk()
    app = SimpleIDE(root)
    root.mainloop()
