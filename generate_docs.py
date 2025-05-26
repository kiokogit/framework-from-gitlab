# generate_docs.py
import os
from pathlib import Path

REF_DIR = Path("docs/reference")
PKG = "ardhi_framework"

def generate():
    REF_DIR.mkdir(parents=True, exist_ok=True)
    for root, _, files in os.walk(PKG):
        for file in files:
            if file.endswith(".py") and file != "__init__.py":
                rel_path = Path(root, file).with_suffix("")
                import_path = ".".join(rel_path.parts)
                doc_filename = REF_DIR / f"{rel_path.stem}.md"
                doc_content = f"# `{import_path}` Module\n\n::: {import_path}\n    options:\n      members: true\n      show_source: true\n"
                doc_filename.write_text(doc_content)
                print(f"Written {doc_filename}")

if __name__ == "__main__":
    generate()
