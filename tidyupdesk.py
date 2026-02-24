import os
import shutil
import json
import datetime
import tkinter as tk
from tkinter import filedialog, messagebox

# --- CONFIGURATION ---
# You can add any custom extensions here
EXTENSIONS = {
    '.jpg': 'Images', '.png': 'Images', '.jpeg': 'Images', '.gif': 'Images',
    '.pdf': 'Documents', '.docx': 'Documents', '.txt': 'Notes', '.xlsx': 'Spreadsheets',
    '.exe': 'Applications', '.msi': 'Applications',
    '.zip': 'Compressed', '.rar': 'Compressed', '.7z': 'Compressed',
    '.mp3': 'Music', '.wav': 'Music',
    '.mp4': 'Video', '.mov': 'Video'
}

def log_action(path, message):
    """Writes a timestamped message to cleanup_log.txt in the target folder."""
    log_file = os.path.join(path, "cleanup_log.txt")
    timestamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    with open(log_file, "a", encoding="utf-8") as f:
        f.write(f"[{timestamp}] {message}\n")

def clean_folder():
    """Main logic to sort files and save undo history."""
    root = tk.Tk()
    root.withdraw()
    path = filedialog.askdirectory(title="Select Folder to Clean")
    
    if not path: 
        return

    items = os.listdir(path)
    history = {} # Key: New Path, Value: Original Path
    
    for filename in items:
        file_path = os.path.join(path, filename)
        
        # Skip directories, the log file, and the hidden history file
        if os.path.isdir(file_path) or filename in ["cleanup_log.txt", ".undo_history.json"]:
            continue

        _, extension = os.path.splitext(filename)
        extension = extension.lower()

        if extension in EXTENSIONS:
            dest_folder = EXTENSIONS[extension]
            dest_dir = os.path.join(path, dest_folder)
            
            # Create category folder if it doesn't exist
            if not os.path.exists(dest_dir):
                os.makedirs(dest_dir)

            new_path = os.path.join(dest_dir, filename)
            
            try:
                shutil.move(file_path, new_path)
                history[new_path] = file_path # Save for undo logic
                log_action(path, f"MOVED: {filename} -> {dest_folder}")
            except Exception as e:
                log_action(path, f"FAILED: {filename} | Error: {str(e)}")

    # Save Undo history to a hidden JSON file
    if history:
        with open(os.path.join(path, ".undo_history.json"), "w") as f:
            json.dump(history, f)
        messagebox.showinfo("Success", f"Cleaned up {len(history)} files!\nLog updated.")
    else:
        messagebox.showinfo("Done", "No files were found that matched the categories.")

def undo_cleanup():
    """Reads the JSON history and moves files back to their original spots."""
    root = tk.Tk()
    root.withdraw()
    path = filedialog.askdirectory(title="Select Folder to UNDO")
    
    if not path:
        return

    history_file = os.path.join(path, ".undo_history.json")
    
    if not os.path.exists(history_file):
        messagebox.showerror("Error", "No undo history found in this folder!")
        return

    try:
        with open(history_file, "r") as f:
            history = json.load(f)

        undone_count = 0
        for current_path, original_path in history.items():
            if os.path.exists(current_path):
                shutil.move(current_path, original_path)
                undone_count += 1
        
        # Clean up the history file so we don't undo twice
        os.remove(history_file) 
        log_action(path, f"UNDO: Reversed {undone_count} file moves.")
        messagebox.showinfo("Undo Complete", f"Successfully restored {undone_count} files.")
    except Exception as e:
        messagebox.showerror("Error", f"Undo failed: {str(e)}")

# --- THE GRAPHICAL MENU ---
def start_app():
    main_window = tk.Tk()
    main_window.title("TidyUp")
    main_window.geometry("400x250")
    
    # UI Styling
    tk.Label(main_window, text="🧹 TidyUp", font=("Segoe UI", 16, "bold")).pack(pady=20)
    
    clean_btn = tk.Button(main_window, text="Clean a Folder", 
                          command=clean_folder, 
                          bg="#4CAF50", fg="white", 
                          font=("Segoe UI", 10, "bold"),
                          width=20, height=2)
    clean_btn.pack(pady=10)

    undo_btn = tk.Button(main_window, text="Undo Last Cleanup", 
                         command=undo_cleanup, 
                         bg="#FF9800", fg="white", 
                         font=("Segoe UI", 10, "bold"),
                         width=20)
    undo_btn.pack(pady=5)

    tk.Label(main_window, text="Note: Log file and history stay inside the target folder.", 
             font=("Segoe UI", 8), fg="gray").pack(side="bottom", pady=10)

    main_window.mainloop()

if __name__ == "__main__":
    start_app()