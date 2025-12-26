#!/usr/bin/env python3
"""
File synchronization tool - Moves deleted files from backup directory to trash folder

Features:
- Scan backup directory to find orphaned files (deleted from source)
- Move orphaned files to trash folder
- Support dry-run preview mode
- Detailed logging
"""

import os
import shutil
import argparse
from pathlib import Path
from typing import Optional, List, Tuple

# Import shared utility functions
from common import (
    setup_logging,
    load_config,
    should_ignore,
    CONFIG_FILE
)


def scan_orphaned_files(
    source_dir: Path,
    backup_dir: Path,
    ignore_list: List[str],
    verbose: bool = False
) -> Tuple[List[Tuple[Path, Path]], List[Tuple[Path, Path]]]:
    """
    Scan backup directory for orphaned files (files that no longer exist in source)

    Args:
        source_dir: Source directory
        backup_dir: Backup directory
        ignore_list: List of ignore patterns
        verbose: Enable verbose output

    Returns:
        Tuple of (orphaned_files, orphaned_dirs) where each is a list of
        (absolute_path, relative_path) tuples
    """
    import logging
    logger = logging.getLogger(__name__)

    orphaned_files = []
    orphaned_dirs = []

    # Scan backup directory
    for root, dirs, files in os.walk(backup_dir):
        current_backup_path = Path(root)

        # Calculate relative path from backup root
        try:
            rel_path = current_backup_path.relative_to(backup_dir)
        except ValueError:
            rel_path = Path(".")

        # Prune ignored directories from traversal
        for i in range(len(dirs) - 1, -1, -1):
            dir_rel_path = rel_path / dirs[i]
            if should_ignore(dir_rel_path, ignore_list):
                if verbose:
                    logger.debug(f"[忽略目錄] {dir_rel_path}")
                del dirs[i]

        # Check if current directory exists in source
        corresponding_source_dir = source_dir / rel_path
        if rel_path != Path(".") and not corresponding_source_dir.exists():
            # Entire directory has been deleted from source
            orphaned_dirs.append((current_backup_path, rel_path))
            if verbose:
                logger.debug(f"[孤兒目錄] {rel_path}")
            # Clear dirs to skip subdirectories (entire directory will be handled)
            dirs.clear()
            continue

        # Check files
        for file in files:
            file_rel_path = rel_path / file

            # Skip ignored files
            if should_ignore(file_rel_path, ignore_list):
                continue

            # Check if file exists in source
            source_file = source_dir / file_rel_path
            if not source_file.exists():
                backup_file = current_backup_path / file
                orphaned_files.append((backup_file, file_rel_path))
                if verbose:
                    logger.debug(f"[孤兒檔案] {file_rel_path}")

    return orphaned_files, orphaned_dirs


def sync_files(
    dry_run: bool = False,
    delete_mode: bool = False,
    config_file: str = CONFIG_FILE,
    verbose: bool = False,
    log_file: Optional[str] = None
):
    """
    Execute file synchronization task

    Args:
        dry_run: Preview mode - show operations without executing them
        delete_mode: Delete files directly instead of moving to trash
        config_file: Path to configuration file
        verbose: Enable verbose output
        log_file: Path to log file
    """
    # Setup logging
    logger = setup_logging(log_file, verbose)

    # Load configuration
    config = load_config(config_file)
    if not config:
        return

    source_dir = Path(config.get("source_dir", ""))
    backup_dir = Path(config.get("backup_dir", ""))
    trash_dir = Path(config.get("trash_dir", backup_dir / ".trash"))
    ignore_list = config.get("ignore_list", [])

    if not source_dir.exists():
        logger.error(f"來源路徑不存在: {source_dir}")
        return

    if not backup_dir.exists():
        logger.error(f"備份路徑不存在: {backup_dir}")
        return

    mode_str = "[預覽模式]" if dry_run else ""
    action_str = "刪除" if delete_mode else f"移至 {trash_dir.name}"

    logger.info(f"--- 開始同步任務 {mode_str} ---")
    logger.info(f"來源: {source_dir}")
    logger.info(f"備份: {backup_dir}")
    logger.info(f"動作: {action_str}")
    if dry_run:
        logger.info("[注意] 這是預覽模式，不會實際執行操作")

    # Scan for orphaned files and directories
    logger.info("\n正在掃描孤兒檔案...")
    orphaned_files, orphaned_dirs = scan_orphaned_files(
        source_dir, backup_dir, ignore_list, verbose
    )

    total_orphaned = len(orphaned_files) + len(orphaned_dirs)
    logger.info(f"找到 {total_orphaned} 個項目需要處理 (檔案: {len(orphaned_files)}, 目錄: {len(orphaned_dirs)})\n")

    if total_orphaned == 0:
        logger.info("✅ 沒有需要同步的項目")
        return

    # Process orphaned files and directories
    processed_count = 0
    error_count = 0
    error_list = []

    # Process orphaned directories first
    for backup_path, rel_path in orphaned_dirs:
        processed_count += 1
        try:
            if delete_mode:
                if dry_run:
                    logger.info(f"[{processed_count}/{total_orphaned}] [將刪除目錄] {rel_path}")
                else:
                    logger.info(f"[{processed_count}/{total_orphaned}] [刪除目錄] {rel_path}")
                    shutil.rmtree(backup_path)
            else:
                dest_path = trash_dir / rel_path
                if dry_run:
                    logger.info(f"[{processed_count}/{total_orphaned}] [將移動目錄] {rel_path} → {trash_dir.name}/{rel_path}")
                else:
                    dest_path.parent.mkdir(parents=True, exist_ok=True)
                    logger.info(f"[{processed_count}/{total_orphaned}] [移動目錄] {rel_path} → {trash_dir.name}/{rel_path}")
                    shutil.move(str(backup_path), str(dest_path))
        except PermissionError:
            error_msg = f"權限不足: {rel_path}"
            logger.warning(f"[{processed_count}/{total_orphaned}] [權限不足] {rel_path}")
            error_list.append(error_msg)
            error_count += 1
        except Exception as e:
            error_msg = f"{type(e).__name__}: {rel_path} - {str(e)}"
            logger.error(f"[{processed_count}/{total_orphaned}] [錯誤] {rel_path}: {e}")
            error_list.append(error_msg)
            error_count += 1

    # Process orphaned files
    for backup_file, rel_path in orphaned_files:
        processed_count += 1
        try:
            if delete_mode:
                if dry_run:
                    logger.info(f"[{processed_count}/{total_orphaned}] [將刪除] {rel_path}")
                else:
                    logger.info(f"[{processed_count}/{total_orphaned}] [刪除] {rel_path}")
                    backup_file.unlink()
            else:
                dest_file = trash_dir / rel_path
                if dry_run:
                    logger.info(f"[{processed_count}/{total_orphaned}] [將移動] {rel_path} → {trash_dir.name}/{rel_path}")
                else:
                    dest_file.parent.mkdir(parents=True, exist_ok=True)
                    logger.info(f"[{processed_count}/{total_orphaned}] [移動] {rel_path} → {trash_dir.name}/{rel_path}")
                    shutil.move(str(backup_file), str(dest_file))
        except PermissionError:
            error_msg = f"權限不足: {rel_path}"
            logger.warning(f"[{processed_count}/{total_orphaned}] [權限不足] {rel_path}")
            error_list.append(error_msg)
            error_count += 1
        except Exception as e:
            error_msg = f"{type(e).__name__}: {rel_path} - {str(e)}"
            logger.error(f"[{processed_count}/{total_orphaned}] [錯誤] {rel_path}: {e}")
            error_list.append(error_msg)
            error_count += 1

    # Calculate statistics
    success_count = total_orphaned - error_count

    logger.info("\n--- 統計結果 ---")
    logger.info(f"已處理: {success_count}")
    logger.info(f"錯誤: {error_count}")

    # Display error details if any
    if error_count > 0:
        logger.info("\n--- 錯誤詳情 ---")
        for i, error in enumerate(error_list, 1):
            logger.info(f"{i}. {error}")

    if dry_run:
        logger.info("\n[提示] 這是預覽模式，若要實際執行請移除 --dry-run 參數")
    elif not delete_mode:
        logger.info(f"\n[提示] 檔案已移至 {trash_dir}，確認無誤後可手動刪除")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        description="檔案同步工具 - 將備份目錄中已刪除的檔案移至 trash 資料夾",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
範例:
  python sync.py --dry-run                # 預覽模式，查看將要處理的檔案
  python sync.py                          # 執行同步，移動到 trash 資料夾
  python sync.py --delete                 # 直接刪除而非移至 trash（危險！）
  python sync.py --verbose                # 詳細輸出模式
  python sync.py --config custom.json     # 使用自訂設定檔
  python sync.py --log sync.log           # 儲存日誌到檔案

警告:
  此工具會處理備份目錄中的檔案！
  建議先使用 --dry-run 預覽，確認無誤後再執行。
        """
    )

    parser.add_argument("--dry-run", action="store_true",
                        help="預覽模式，顯示將要執行的操作但不實際執行")
    parser.add_argument("--delete", action="store_true",
                        help="直接刪除檔案而非移至 trash（危險！建議先用 --dry-run）")
    parser.add_argument("--verbose", "-v", action="store_true",
                        help="詳細輸出模式，顯示更多訊息")
    parser.add_argument("--config", "-c", metavar="FILE", default=CONFIG_FILE,
                        help=f"指定設定檔路徑 (預設: {CONFIG_FILE})")
    parser.add_argument("--log", "-l", metavar="FILE",
                        help="儲存日誌到指定檔案")

    args = parser.parse_args()

    # Confirm before executing delete mode
    if args.delete and not args.dry_run:
        print("⚠️  警告：您即將直接刪除檔案，而非移至 trash 資料夾！")
        print("建議先使用 --dry-run 預覽要刪除的檔案。")
        response = input("確定要繼續嗎？ (yes/no): ")
        if response.lower() not in ['yes', 'y']:
            print("操作已取消")
            exit(0)

    sync_files(
        dry_run=args.dry_run,
        delete_mode=args.delete,
        config_file=args.config,
        verbose=args.verbose,
        log_file=args.log
    )
