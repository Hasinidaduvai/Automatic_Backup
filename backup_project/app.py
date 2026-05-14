import os
import time
import zipfile
import shutil
from datetime import datetime
from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler

# --- STEP 1: CONFIGURATION (The Safety Sandbox) ---
# Replace 'YourName' with your actual Windows username.
# Ensure these folders exist inside your main project folder.
SOURCE_DIR = r'C:\project\backup_project\source'
DEST_DIR = r'C:\project\backup_project\Archieve'

class BackupHandler(FileSystemEventHandler):
    """
    This class 'listens' for file changes and triggers the backup logic.
    """
    def on_modified(self, event):
        # SAFETY: Ignore folder changes, only watch files.
        if event.is_directory:
            return

        # SAFETY: Ignore temporary files (like those created by Word or Excel)
        if "~$" in event.src_path or event.src_path.endswith('.tmp'):
            return

        print(f"🔍 Change detected: {os.path.basename(event.src_path)}")
        self.create_zip_backup(event.src_path)

    def create_zip_backup(self, file_path):
        try:
            # SAFETY: Wait 1 second to ensure the file is fully saved/closed by the OS.
            time.sleep(1) 

            file_name = os.path.basename(file_path)
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            zip_name = f"{file_name}_{timestamp}.zip"
            target_path = os.path.join(DEST_DIR, zip_name)

            # SAFETY: 'with' statement ensures the file is closed properly even if an error occurs.
            # This creates a NEW zip file. Your original file is NEVER modified.
            with zipfile.ZipFile(target_path, 'w', zipfile.ZIP_DEFLATED) as zipf:
                zipf.write(file_path, arcname=file_name)
            
            print(f"✅ Safe Backup Created: {zip_name}")

        except Exception as e:
            # SAFETY: Catch errors (like 'File in Use') so the script doesn't crash.
            print(f"⚠️ Skipping backup for now (File might be locked): {e}")

# --- STEP 2: THE ENGINE (Starting the Watcher) ---
if __name__ == "__main__":
    # Safety Check: Create folders if they don't exist yet
    if not os.path.exists(SOURCE_DIR):
        os.makedirs(SOURCE_DIR)
    if not os.path.exists(DEST_DIR):
        os.makedirs(DEST_DIR)

    event_handler = BackupHandler()
    observer = Observer()
    
    # SAFETY: recursive=False ensures it doesn't wander into other system folders.
    observer.schedule(event_handler, SOURCE_DIR, recursive=False)

    print("-" * 50)
    print(f"🚀 UTILITY ACTIVE")
    print(f"Watching: {SOURCE_DIR}")
    print(f"Backing up to: {DEST_DIR}")
    print("Press Ctrl+C in this terminal to stop safely.")
    print("-" * 50)

    observer.start()
    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        observer.stop()
        print("\n🛑 Utility shut down safely. No system files were affected.")
    observer.join()