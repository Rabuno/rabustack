import ast
import sys


def rust_ranges(path):
    from crapper.languages.rust import functions_in_source

    with open(path, encoding="utf-8") as source:
        for fn in functions_in_source(source.read(), path):
            print(f"{path}\t{fn.name}\t{fn.start_line}\t{fn.end_line}")


for path in filter(None, sys.stdin.read().splitlines()):
    if path.endswith(".rs"):
        rust_ranges(path)
        continue
    with open(path, encoding="utf-8") as source:
        tree = ast.parse(source.read(), path)
    for node in ast.walk(tree):
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            print(f"{path}\t{node.name}\t{node.lineno}\t{node.end_lineno}")
