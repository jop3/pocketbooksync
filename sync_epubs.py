#!/usr/bin/env python3
"""
Simple EPUB sync script for PocketBook Cloud
Syncs EPUB files from a folder to PocketBook Cloud via WebDAV and moves them to a done folder
"""

import os
import sys
import json
import logging
from pathlib import Path
from datetime import datetime
from webdav3.client import Client

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    datefmt='%Y-%m-%d %H:%M:%S'
)
logger = logging.getLogger(__name__)


def load_config(config_path='config.json'):
    """Load configuration from JSON file"""
    try:
        with open(config_path, 'r') as f:
            config = json.load(f)

        # Validate required fields
        required = ['pocketbook_email', 'pocketbook_password', 'source_folder', 'done_folder']
        missing = [field for field in required if field not in config]

        if missing:
            logger.error(f"Missing required config fields: {', '.join(missing)}")
            sys.exit(1)

        return config
    except FileNotFoundError:
        logger.error(f"Config file '{config_path}' not found!")
        logger.info("Please create config.json based on config.example.json")
        sys.exit(1)
    except json.JSONDecodeError as e:
        logger.error(f"Invalid JSON in config file: {e}")
        sys.exit(1)


def setup_webdav_client(email, password):
    """Setup WebDAV client for PocketBook Cloud"""
    options = {
        'webdav_hostname': "https://cloud.pocketbook.digital/remote.php/webdav/",
        'webdav_login': email,
        'webdav_password': password,
        'webdav_timeout': 30,
    }

    client = Client(options)

    # Test connection
    try:
        client.list()
        logger.info("Successfully connected to PocketBook Cloud")
        return client
    except Exception as e:
        logger.error(f"Failed to connect to PocketBook Cloud: {e}")
        logger.error("Please check your email and password in config.json")
        sys.exit(1)


def ensure_remote_folder(client, remote_folder):
    """Ensure the remote folder exists"""
    if remote_folder and remote_folder != '/':
        try:
            if not client.check(remote_folder):
                logger.info(f"Creating remote folder: {remote_folder}")
                client.mkdir(remote_folder)
        except Exception as e:
            logger.warning(f"Could not create/check remote folder: {e}")


def get_epub_files(source_folder):
    """Get all EPUB files from source folder"""
    source_path = Path(source_folder)

    if not source_path.exists():
        logger.error(f"Source folder does not exist: {source_folder}")
        sys.exit(1)

    epub_files = list(source_path.glob('*.epub')) + list(source_path.glob('*.EPUB'))
    return sorted(epub_files)


def upload_file(client, local_file, remote_folder):
    """Upload a file to PocketBook Cloud"""
    try:
        remote_path = f"{remote_folder}/{local_file.name}" if remote_folder else local_file.name

        logger.info(f"Uploading: {local_file.name} -> {remote_path}")
        client.upload_sync(remote_path=remote_path, local_path=str(local_file))

        # Verify upload
        if client.check(remote_path):
            logger.info(f"✓ Successfully uploaded: {local_file.name}")
            return True
        else:
            logger.error(f"✗ Upload verification failed: {local_file.name}")
            return False

    except Exception as e:
        logger.error(f"✗ Failed to upload {local_file.name}: {e}")
        return False


def move_to_done(file_path, done_folder):
    """Move file to done folder"""
    try:
        done_path = Path(done_folder)
        done_path.mkdir(parents=True, exist_ok=True)

        destination = done_path / file_path.name

        # Handle duplicate filenames
        if destination.exists():
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            stem = destination.stem
            suffix = destination.suffix
            destination = done_path / f"{stem}_{timestamp}{suffix}"

        file_path.rename(destination)
        logger.info(f"Moved to done: {destination.name}")
        return True

    except Exception as e:
        logger.error(f"Failed to move file to done folder: {e}")
        return False


def main():
    """Main sync function"""
    logger.info("=" * 60)
    logger.info("PocketBook EPUB Sync Starting")
    logger.info("=" * 60)

    # Load configuration
    config = load_config()

    # Setup WebDAV client
    client = setup_webdav_client(config['pocketbook_email'], config['pocketbook_password'])

    # Ensure remote folder exists
    remote_folder = config.get('remote_folder', '').strip('/')
    if remote_folder:
        ensure_remote_folder(client, remote_folder)

    # Get EPUB files
    epub_files = get_epub_files(config['source_folder'])

    if not epub_files:
        logger.info("No EPUB files found in source folder")
        logger.info("Nothing to sync")
        return

    logger.info(f"Found {len(epub_files)} EPUB file(s) to sync")

    # Upload each file
    uploaded_count = 0
    failed_count = 0

    for epub_file in epub_files:
        if upload_file(client, epub_file, remote_folder):
            if config.get('move_after_sync', True):
                if move_to_done(epub_file, config['done_folder']):
                    uploaded_count += 1
                else:
                    logger.warning(f"File uploaded but not moved: {epub_file.name}")
                    uploaded_count += 1
            else:
                uploaded_count += 1
        else:
            failed_count += 1

    # Summary
    logger.info("=" * 60)
    logger.info(f"Sync Complete: {uploaded_count} uploaded, {failed_count} failed")
    logger.info("=" * 60)


if __name__ == '__main__':
    try:
        main()
    except KeyboardInterrupt:
        logger.info("\nSync cancelled by user")
        sys.exit(0)
    except Exception as e:
        logger.error(f"Unexpected error: {e}")
        sys.exit(1)
