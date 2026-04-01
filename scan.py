import ast
import os
import glob

def find_sql_injection():
    for f in glob.glob('*.py'):
        try:
            with open(f, 'r', encoding='utf-8') as file:
                code = file.read()
            tree = ast.parse(code)
            for node in ast.walk(tree):
                if isinstance(node, ast.Call):
                    if isinstance(node.func, ast.Attribute) and node.func.attr == 'execute':
                        if len(node.args) == 1:
                            arg = node.args[0]
                            if isinstance(arg, ast.JoinedStr):
                                print(f'{f}:{arg.lineno}: f-string in execute')
                            elif isinstance(arg, ast.BinOp):
                                if isinstance(arg.op, ast.Add) or isinstance(arg.op, ast.Mod):
                                    print(f'{f}:{arg.lineno}: concatenation in execute')
                            elif isinstance(arg, ast.Call):
                                if isinstance(arg.func, ast.Attribute) and arg.func.attr == 'format':
                                    print(f'{f}:{arg.lineno}: format in execute')
        except Exception as e:
            pass
find_sql_injection()
