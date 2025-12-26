"""
Common utility module shared by copy.py and sync.py
"""

import os
import hashlib
import json
import fnmatch
import logging
from pathlib import Path
from typing import List, Dict, Optional

# Default configuration file name
CONFIG_FILE = "config.json"


def setup_logging(log_file: Optional[str] = None, verbose: bool = False):
    """Configure logging system with console and optional file handlers"""
    log_level = logging.DEBUG if verbose else logging.INFO

    handlers: List[logging.Handler] = []

    # Console handler
    console_handler = logging.StreamHandler()
    console_handler.setLevel(log_level)
    console_formatter = logging.Formatter('%(message)s')
    console_handler.setFormatter(console_formatter)
    handlers.append(console_handler)

    # File handler (optional)
    if log_file:
        file_handler = logging.FileHandler(log_file, encoding='utf-8')
        file_handler.setLevel(logging.DEBUG)
        file_formatter = logging.Formatter('%(asctime)s - %(levelname)s - %(message)s')
        file_handler.setFormatter(file_formatter)
        handlers.append(file_handler)

    logging.basicConfig(
        level=log_level,
        handlers=handlers
    )

    return logging.getLogger(__name__)


def load_config(config_file: str = CONFIG_FILE) -> Optional[Dict]:
    """Load and parse configuration file"""
    config_path = Path(config_file)

    if not config_path.exists():
        print(f"[ERROR] Configuration file not found: {config_file}")
        print(f"Please create {config_file}")
        return None

    try:
        with open(config_path, 'r', encoding='utf-8') as f:
            config = json.load(f)

        # Handle Windows drive letter paths (e.g., "D:" -> "D:\")
        source = config.get("source_dir", "")
        if source and len(source) == 2 and source[1] == ':':
            config["source_dir"] = source + "\\"

        return config
    except json.JSONDecodeError as e:
        print(f"[ERROR] Invalid JSON format: {e}")
        return None
    except Exception as e:
        print(f"[ERROR] Failed to load config: {e}")
        return None


def get_file_hash(file_path: Path) -> str:
    """Calculate SHA-256 hash of a file"""
    sha256 = hashlib.sha256()
    try:
        with open(file_path, 'rb') as f:
            # Read in chunks to avoid memory issues with large files
            for chunk in iter(lambda: f.read(8192), b''):
                sha256.update(chunk)
        return sha256.hexdigest()
    except Exception:
        return ""


def should_ignore(relative_path: Path, ignore_list: List[str]) -> bool:
    """
    Determine if a relative path should be ignored based on ignore patterns

    Supports two modes:
    1. Anchored mode (starts with "/"): Only matches paths at source root level
    2. Global mode (no leading "/"): Matches any part of the path, supports wildcards
    """
    if not ignore_list:
        return False

    # Normalize path separators to forward slashes
    path_str = str(relative_path).replace("\\", "/")

    for pattern in ignore_list:
        if not pattern:
            continue

        clean_pattern = pattern.strip()

        if clean_pattern.startswith("/"):
            # Anchored mode: Match only at root level
            target = clean_pattern.lstrip("/")

            # Support patterns like '/Program Files*' using fnmatch
            if fnmatch.fnmatch(path_str, target + "*") or path_str.startswith(target + "/"):
                return True
        else:
            # Global mode: Check each path component
            for part in relative_path.parts:
                if fnmatch.fnmatch(part, clean_pattern):
                    return True

    return False


def is_file_modified(src: Path, dst: Path) -> bool:
    """Check if source file is modified compared to destination"""
    if not dst.exists():
        return True
    if src.stat().st_size != dst.stat().st_size:
        return True
    # Allow 2 seconds tolerance for timestamp comparison
    if abs(src.stat().st_mtime - dst.stat().st_mtime) > 2:
        return True
    return False


def count_files(source_dir: Path, ignore_list: List[str]) -> int:
    """Count total number of files to process (excluding ignored paths)"""
    total = 0
    for root, dirs, files in os.walk(source_dir):
        current_path = Path(root)
        try:
            rel_path = current_path.relative_to(source_dir)
        except ValueError:
            rel_path = Path(".")

        # Prune ignored directories from traversal
        for i in range(len(dirs) - 1, -1, -1):
            dir_rel_path = rel_path / dirs[i]
            if should_ignore(dir_rel_path, ignore_list):
                del dirs[i]

        # Count non-ignored files
        for file in files:
            file_rel_path = rel_path / file
            if not should_ignore(file_rel_path, ignore_list):
                total += 1

    return total
