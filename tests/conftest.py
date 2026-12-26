import os
from pathlib import Path
import tempfile
_test_db = (Path(tempfile.gettempdir()) / "margaret_test.db").as_posix()
os.environ.setdefault("DATABASE_URL", f"sqlite:///{_test_db}")
