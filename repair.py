"""Propose a narrow fix for a reported shared default. Never import the target."""
import argparse
import ast
import difflib
from pathlib import Path
from review import inspect_file


def propose(source, line):
    tree = ast.parse(source)
    lines = source.splitlines(keepends=True)
    for fn in ast.walk(tree):
        if not isinstance(fn, (ast.FunctionDef, ast.AsyncFunctionDef)):
            continue
        args = fn.args
        params = args.posonlyargs + args.args
        defaults = list(zip(params[len(params)-len(args.defaults):], args.defaults))
        defaults += list(zip(args.kwonlyargs, args.kw_defaults))
        for arg, value in defaults:
            if getattr(value, "lineno", None) != line or not isinstance(value, (ast.List, ast.Dict)):
                continue
            literal = ast.get_source_segment(source, value)
            if literal not in ("[]", "{}") or fn.decorator_list or arg.annotation:
                raise ValueError("Needs manual review: nonempty, annotated or decorated")
            body = fn.body[1:] if ast.get_docstring(fn) is not None else fn.body
            if not body or body[0].lineno <= max(fn.lineno, value.lineno):
                raise ValueError("Needs a multiline body")
            at = body[0].lineno - 1
            indent = lines[at][:body[0].col_offset]
            if indent.strip() or not indent:
                raise ValueError("Unsupported indentation")
            row = lines[line-1].encode()
            lines[line-1] = (row[:value.col_offset] + b"None" + row[value.end_col_offset:]).decode()
            lines.insert(at, f"{indent}if {arg.arg} is None:\n{indent}    {arg.arg} = {literal}\n")
            result = "".join(lines)
            ast.parse(result)
            if inspect_file("target.py", result, {line}, {}):
                raise ValueError("Review still reports a finding")
            return result
    raise ValueError("Expected an empty list or dict default on the reported line")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("file", type=Path)
    parser.add_argument("line", type=int)
    args = parser.parse_args()
    before = args.file.read_text()
    after = propose(before, args.line)
    print("".join(difflib.unified_diff(before.splitlines(True), after.splitlines(True),
                                       "a/"+str(args.file), "b/"+str(args.file))), end="")
