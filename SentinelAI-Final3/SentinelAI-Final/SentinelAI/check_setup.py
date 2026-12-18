"""Tells you exactly what is wrong if the app will not start.

    python check_setup.py
"""
import importlib
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ok = True


def line(good: bool, text: str) -> None:
    global ok
    ok &= good
    print(("  [ OK ] " if good else "  [FAIL] ") + text)


print(f"Python {sys.version.split()[0]}")
line(sys.version_info >= (3, 10), "Python 3.10 or newer")
line((HERE / "app.py").exists(), f"app.py found in {HERE}")
for pkg in ("streamlit", "pandas", "numpy", "sklearn", "joblib", "reportlab"):
    try:
        mod = importlib.import_module(pkg)
        line(True, f"{pkg} {getattr(mod, '__version__', '')}")
    except ImportError:
        line(False, f"{pkg} is NOT installed  ->  python -m pip install -r requirements.txt")
line((HERE / "data" / "sample" / "UNSW_NB15_sample.csv").exists(), "sample data present")

print()
print("Everything is ready. Start with:  python -m streamlit run app.py" if ok else
      "Fix the [FAIL] lines above, then run this check again.")
