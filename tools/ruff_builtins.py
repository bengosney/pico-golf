"""Copy the PicoSystem globals from __builtins__.pyi into ruff's builtins list.

The firmware puts its API in builtins, which ty reads from the stub but ruff
can't, so ruff needs the names listed to check for undefined ones.
"""

import ast
import re
from pathlib import Path

STUB = Path("__builtins__.pyi")
PYPROJECT = Path("pyproject.toml")
BUILTINS = re.compile(r"^builtins = \[.*?\]$", re.MULTILINE | re.DOTALL)


def stub_names(path: Path) -> list[str]:
    names = set()
    for node in ast.parse(path.read_text()).body:
        if isinstance(node, (ast.FunctionDef, ast.ClassDef)):
            names.add(node.name)
        elif isinstance(node, ast.AnnAssign) and isinstance(node.target, ast.Name):
            names.add(node.target.id)
        elif isinstance(node, ast.Assign):
            names.update(t.id for t in node.targets if isinstance(t, ast.Name))
    return sorted(names)


def main() -> None:
    names = stub_names(STUB)
    listed = "".join(f'    "{name}",\n' for name in names)
    config = PYPROJECT.read_text()
    if not BUILTINS.search(config):
        raise SystemExit(f"{PYPROJECT} needs a builtins = [] line under [tool.ruff]")
    PYPROJECT.write_text(BUILTINS.sub(f"builtins = [\n{listed}]", config, count=1))
    print(f"{len(names)} names from {STUB} written to {PYPROJECT}")


if __name__ == "__main__":
    main()
