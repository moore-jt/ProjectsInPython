import os
import shutil
import time
from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler

# INSTRUCTIONS TO RUN IN BACKGROUND:
# Change the file extention from '.py' to '.pyw
# Double click on the '.pyw' file and open it with python


# CONFIGURATION (Copy the desired folder to path and input here)
SOURCE_DIR = r"C:\Users\Josep\Downloads"
DEST_DIR = r"C:\Users\Josep\Downloads\Organized"


# FILE EXTENSIONS DICTIONARY
DIR_TYPES = {
    # Simple Lists
    "Images": [".jpg", ".jpeg", ".png", ".gif", ".webp", ".heic"],
    "Archives": [".zip", ".tar", ".gz", ".rar", ".7z"],
    "Audio": [".mp3", ".wav", ".aac", ".flac"],
    "Video": [".mp4", ".avi", ".mkv", ".mov"],
    "Code": [".py", ".java", ".c", ".cpp", ".js", ".cs"],

    # Compound Dictionaries
    "Documents": {
        "PDFs": [".pdf", ".html", ".htm"],
        "Word Documents": [".doc", ".docx"],
        "Spreadsheets": [".xls", ".xlsx", ".csv"],
        "Text": [".txt", ".md"],
        "Presentations": [".pptx", ".ppt"]
    }
}



class MoverHandler(FileSystemEventHandler):
    def on_modified(self, event):
        self.sort_files(event.src_path)

    def sort_files(self, file_path):
        # Skip directories and temporary files
        if os.path.isdir(file_path) or ".tmp" in file_path or ".crdownload" in file_path:
            return

        filename = os.path.basename(file_path)
        file_ext = os.path.splitext(filename)[1].lower()

        # Determine destination folder
        main_folder = "Others"
        sub_folder = ""

        found_match = False

        for category, data in DIR_TYPES.items():
            # Check simple categories
            if isinstance(data, list):
                if file_ext in data:
                    main_folder = category
                    found_match = True
                    break
            
            # Check multi-level categories
            elif isinstance(data, dict):
                for sub_cat, extensions in data.items():
                    if file_ext in extensions:
                        main_folder = category
                        sub_folder = sub_cat
                        found_match = True
                        break
            
            if found_match:
                break

        # 3. Create destination path
        if sub_folder:
            target_folder = os.path.join(DEST_DIR, main_folder, sub_folder)
        else:
            target_folder = os.path.join(DEST_DIR, main_folder)
        
        # 4. Move the file
        self.move_file(file_path, target_folder, filename)

    def move_file(self, src, folder_path, filename):
        retries = 0
        while retries < 5:
            try:
                os.makedirs(folder_path, exist_ok=True)
                dest_path = os.path.join(folder_path, filename)

                if os.path.exists(dest_path):
                    base, ext = os.path.splitext(filename)
                    counter = 1
                    while os.path.exists(dest_path):
                        new_name = f"{base}_{counter}{ext}"
                        dest_path = os.path.join(folder_path, new_name)
                        counter += 1
                
                # Move with retry
                shutil.move(src, dest_path)
                print(f"Moved: {filename} -> {folder_path}")
                return # Exit function after success

            except PermissionError:
                # File is still being used/copied
                time.sleep(1)
                retries += 1
            except FileNotFoundError:
                return
            except Exception as e:
                print(f"Error moving file: {e}")
                return


def main():
    # STARTUP SCAN AND ORGANIZATION
    if os.path.exists(SOURCE_DIR):
        print("Scanning existing files...")
        with os.scandir(SOURCE_DIR) as entries:
            handler = MoverHandler()
            for entry in entries:
                if entry.is_file():
                    handler.sort_files(entry.path)
    
    # LIVE WATCHING
    observer = Observer()
    event_handler = MoverHandler()
    observer.schedule(event_handler, SOURCE_DIR, recursive=False)
    
    print(f"Watching {SOURCE_DIR}...")
    observer.start()
    

    # Safety mechanism to stop the loop
    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        observer.stop()
    observer.join() 




if __name__ == "__main__":
    main()