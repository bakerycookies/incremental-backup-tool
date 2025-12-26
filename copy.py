import os
import shutil
import time
import argparse
from datetime import datetime
from pathlib import Path
from typing import Optional

# Import shared utility functions
from common import (
    setup_logging,
    load_config,
    get_file_hash,
    should_ignore,
    is_file_modified,
    count_files,
    CONFIG_FILE
)


def backup_files(dry_run: bool = False, no_verify: bool = False, verify_size_limit: Optional[int] = None,
                 config_file: str = CONFIG_FILE, verbose: bool = False, log_file: Optional[str] = None):
    """
    Execute incremental backup task

    Args:
        dry_run: Preview mode - show operations without executing them
        no_verify: Skip hash verification
        verify_size_limit: File size limit (MB) for hash verification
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
    ignore_list = config.get("ignore_list", [])

    # Use config file value if command line argument not provided
    if verify_size_limit is None:
        verify_size_limit = config.get("verify_size_limit_mb", 100)

    if not source_dir.exists():
        logger.error(f"來源路徑不存在: {source_dir}")
        return

    mode_str = "[預覽模式]" if dry_run else ""
    logger.info(f"--- 開始備份任務 {mode_str} ---")
    logger.info(f"來源: {source_dir}")
    logger.info(f"目的: {backup_dir}")
    if dry_run:
        logger.info("[注意] 這是預覽模式，不會實際複製檔案")

    # 計算總檔案數
    logger.info("正在掃描檔案...")
    total_files = count_files(source_dir, ignore_list)
    logger.info(f"找到 {total_files} 個檔案需要處理\n")

    copied_count = 0
    skipped_count = 0
    ignored_count = 0
    error_count = 0
    processed = 0
    error_list = []  # Collect error details

    start_time = time.time()

    # Use os.walk instead of rglob to prune ignored directories during traversal
    for root, dirs, files in os.walk(source_dir):
        # Calculate relative path from source root
        current_path = Path(root)
        try:
            rel_path = current_path.relative_to(source_dir)
        except ValueError:
            rel_path = Path(".")

        # Prune ignored directories from traversal (iterate backwards to safely delete)
        for i in range(len(dirs) - 1, -1, -1):
            dir_rel_path = rel_path / dirs[i]
            if should_ignore(dir_rel_path, ignore_list):
                if verbose:
                    logger.debug(f"[忽略目錄] {dir_rel_path}")
                del dirs[i]
                ignored_count += 1

        # Process files
        for file in files:
            file_rel_path = rel_path / file

            # Skip ignored files
            if should_ignore(file_rel_path, ignore_list):
                ignored_count += 1
                continue

            src_file = current_path / file
            dest_file = backup_dir / file_rel_path

            processed += 1
            progress = (processed / total_files * 100) if total_files > 0 else 0

            try:
                if is_file_modified(src_file, dest_file):
                    file_size_mb = src_file.stat().st_size / (1024 * 1024)

                    if dry_run:
                        logger.info(f"[{processed}/{total_files}] ({progress:.1f}%) [將複製] {file_rel_path}")
                        copied_count += 1
                    else:
                        dest_file.parent.mkdir(parents=True, exist_ok=True)

                        logger.info(f"[{processed}/{total_files}] ({progress:.1f}%) [複製] {file_rel_path} ({file_size_mb:.2f} MB)")
                        shutil.copy2(src_file, dest_file)

                        # Hash verification check
                        need_verify = True
                        if no_verify:
                            need_verify = False
                        elif verify_size_limit and file_size_mb > verify_size_limit:
                            need_verify = False
                            if verbose:
                                logger.debug(f"  └─ 檔案過大 ({file_size_mb:.2f} MB > {verify_size_limit} MB)，跳過驗證")

                        if need_verify:
                            if verbose:
                                logger.debug("  └─ 驗證中...")
                            if get_file_hash(src_file) == get_file_hash(dest_file):
                                if verbose:
                                    logger.debug("  └─ 驗證 OK")
                                copied_count += 1
                            else:
                                error_msg = f"Hash 驗證失敗: {file_rel_path}"
                                logger.error("  └─ 驗證失敗 (Hash mismatch)")
                                error_list.append(error_msg)
                                error_count += 1
                        else:
                            copied_count += 1
                else:
                    skipped_count += 1
                    if verbose:
                        logger.debug(f"[{processed}/{total_files}] ({progress:.1f}%) [跳過] {file_rel_path}")
            except PermissionError:
                error_msg = f"權限不足: {file_rel_path}"
                logger.warning(f"[{processed}/{total_files}] ({progress:.1f}%) [權限不足] {file_rel_path}")
                error_list.append(error_msg)
                error_count += 1
            except Exception as e:
                error_msg = f"{type(e).__name__}: {file_rel_path} - {str(e)}"
                logger.error(f"[{processed}/{total_files}] ({progress:.1f}%) [錯誤] {file_rel_path}: {e}")
                error_list.append(error_msg)
                error_count += 1

    elapsed_time = time.time() - start_time

    logger.info("\n--- 統計結果 ---")
    logger.info(f"總處理時間: {elapsed_time:.2f} 秒")
    logger.info(f"已複製: {copied_count}")
    logger.info(f"已跳過: {skipped_count}")
    logger.info(f"已忽略: {ignored_count}")
    logger.info(f"錯誤: {error_count}")

    # Display error details if any
    if error_count > 0:
        logger.info("\n--- 錯誤詳情 ---")
        for i, error in enumerate(error_list, 1):
            logger.info(f"{i}. {error}")

    if dry_run:
        logger.info("\n[提示] 這是預覽模式，若要實際執行請移除 --dry-run 參數")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        description="檔案備份工具 - 支援增量備份、智慧型篩選和完整性驗證",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
範例:
  python copy.py                          # 使用預設設定執行備份
  python copy.py --dry-run                # 預覽模式，不實際複製
  python copy.py --verbose                # 詳細輸出模式
  python copy.py --no-verify              # 跳過所有 Hash 驗證
  python copy.py --verify-limit 500       # 只驗證小於 500 MB 的檔案
  python copy.py --config custom.json     # 使用自訂設定檔
  python copy.py --log backup.log         # 儲存日誌到檔案
        """
    )

    parser.add_argument("--dry-run", action="store_true",
                        help="預覽模式，顯示將要執行的操作但不實際複製檔案")
    parser.add_argument("--verbose", "-v", action="store_true",
                        help="詳細輸出模式，顯示更多訊息")
    parser.add_argument("--no-verify", action="store_true",
                        help="跳過所有檔案的 Hash 驗證（加快速度但不檢查完整性）")
    parser.add_argument("--verify-limit", type=int, metavar="MB",
                        help="Hash 驗證的檔案大小上限 (MB)，超過此大小的檔案將跳過驗證 (預設: 100)")
    parser.add_argument("--config", "-c", metavar="FILE", default=CONFIG_FILE,
                        help=f"指定設定檔路徑 (預設: {CONFIG_FILE})")
    parser.add_argument("--log", "-l", metavar="FILE",
                        help="儲存日誌到指定檔案")

    args = parser.parse_args()

    # 如果指定了 --log，自動產生日誌檔名（包含時間戳記）
    log_file = args.log
    if log_file and log_file.lower() == "auto":
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        log_file = f"backup_{timestamp}.log"

    backup_files(
        dry_run=args.dry_run,
        no_verify=args.no_verify,
        verify_size_limit=args.verify_limit,
        config_file=args.config,
        verbose=args.verbose,
        log_file=log_file
    )