"""Tạo bộ dữ liệu ẩn danh data/tsq_demo.db từ cơ sở dữ liệu game.

Cách dùng:
    python scripts/build_dataset.py                       # dùng đường dẫn mặc định trong src/tsq/config.py
    python scripts/build_dataset.py "D:/duong/dan/tutien.db"
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from tsq import config, etl  # noqa: E402


def main():
    source = Path(sys.argv[1]) if len(sys.argv) > 1 else config.DEFAULT_SOURCE
    report = etl.run_etl(source, config.DEMO_DB)
    print(report.frame().to_string(index=False))
    print(f"\nĐã tạo {config.DEMO_DB}")


if __name__ == "__main__":
    main()
