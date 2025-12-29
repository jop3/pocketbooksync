# PocketBook EPUB Sync

A simple Python script to sync EPUB files from a folder to PocketBook Cloud and move them to a "done" folder. Designed to run easily on Android via Termux.

## Features

- 📚 Automatically syncs EPUB files to PocketBook Cloud
- 🔄 Moves synced files to a "done" folder
- ⚙️ Simple JSON configuration
- 📱 Works on Android 14 (via Termux)
- 🚫 No UI - just run and forget
- ✅ Upload verification

## Prerequisites

### On Android (Termux)

1. Install Termux - **Best options:**
   - **Recommended**: Download from [GitHub Releases](https://github.com/termux/termux-app/releases)
     - Get the latest `termux-app_vX.XXX.apk` file
     - Install the APK (you may need to enable "Install from unknown sources")
   - **Alternative**: F-Droid repo (may be outdated, but easier to update)
   - **Don't use**: Google Play version (abandoned, won't work)

2. Update packages and install Python:
   ```bash
   pkg update && pkg upgrade
   pkg install python git
   ```

3. Grant Termux storage access:
   ```bash
   termux-setup-storage
   ```

## Installation

1. Clone this repository:
   ```bash
   git clone https://github.com/yourusername/pocketbooksync.git
   cd pocketbooksync
   ```

2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

3. Create your config file:
   ```bash
   cp config.example.json config.json
   ```

4. Edit `config.json` with your settings:
   ```bash
   nano config.json
   ```

## Configuration

Edit `config.json` with your details:

```json
{
  "pocketbook_email": "your_email@example.com",
  "pocketbook_password": "your_password",
  "source_folder": "/storage/emulated/0/Download/epubs",
  "done_folder": "/storage/emulated/0/Download/epubs_done",
  "remote_folder": "",
  "move_after_sync": true
}
```

### Configuration Options

- **pocketbook_email**: Your PocketBook Cloud email
- **pocketbook_password**: Your PocketBook Cloud password
- **source_folder**: Folder containing EPUB files to sync
- **done_folder**: Folder to move synced files to
- **remote_folder**: Optional subfolder in PocketBook Cloud (leave empty for root)
- **move_after_sync**: Move files to done folder after successful upload (true/false)

### Finding Android Folder Paths

In Termux, Android storage is mounted at `/storage/emulated/0/`. Common paths:

- Downloads: `/storage/emulated/0/Download`
- Documents: `/storage/emulated/0/Documents`
- Custom folder: `/storage/emulated/0/YourFolder`

To browse and find paths:
```bash
cd /storage/emulated/0
ls
```

## Usage

Simply run:

```bash
python sync_epubs.py
```

Or make it executable and run directly:

```bash
chmod +x sync_epubs.py
./sync_epubs.py
```

### Creating a Quick Command

Add an alias to your `~/.bashrc` for easy access:

```bash
echo "alias syncbooks='cd ~/pocketbooksync && python sync_epubs.py'" >> ~/.bashrc
source ~/.bashrc
```

Then you can just type `syncbooks` from anywhere!

## Automating with Termux:Widget

To add a home screen shortcut:

1. Install Termux:Widget from F-Droid
2. Create a shortcuts folder:
   ```bash
   mkdir -p ~/.shortcuts
   ```

3. Create a sync shortcut:
   ```bash
   cat > ~/.shortcuts/sync-books.sh << 'EOF'
   #!/data/data/com.termux/files/usr/bin/bash
   cd ~/pocketbooksync
   python sync_epubs.py
   EOF
   chmod +x ~/.shortcuts/sync-books.sh
   ```

4. Add the Termux:Widget to your home screen
5. Tap the widget to run the sync!

## Troubleshooting

### "Config file not found"
Make sure you've created `config.json` from `config.example.json` and it's in the same directory as the script.

### "Failed to connect to PocketBook Cloud"
- Check your email and password in `config.json`
- Ensure you have an active internet connection
- Verify your PocketBook Cloud account is active at https://cloud.pocketbook.digital

### "Source folder does not exist"
- Make sure you've granted Termux storage access: `termux-setup-storage`
- Verify the path in `config.json` is correct
- Check folder permissions

### "No EPUB files found"
The script looks for files with `.epub` or `.EPUB` extension. Ensure your files have the correct extension.

## How It Works

1. Reads configuration from `config.json`
2. Connects to PocketBook Cloud via WebDAV
3. Scans source folder for EPUB files
4. Uploads each file to PocketBook Cloud
5. Verifies the upload was successful
6. Moves uploaded files to the done folder
7. Shows a summary of uploaded and failed files

## Security Notes

- Your `config.json` contains your password - keep it secure
- The repository `.gitignore` excludes `config.json` to prevent accidentally committing credentials
- Consider using an app-specific password if PocketBook supports it

## License

See LICENSE file for details.

## Contributing

This is a simple utility script. Feel free to fork and modify for your needs!

## Support

For issues with:
- PocketBook Cloud: Contact PocketBook support
- This script: Open an issue on GitHub
- Termux: Check Termux documentation

---

**Note**: This is an unofficial tool and is not affiliated with PocketBook International.
