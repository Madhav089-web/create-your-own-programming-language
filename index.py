import sys, re
from dataclasses import dataclass

def make_token(kind, val=None):
    return {"kind": kind, "val": val}

def make_number(value):
    return {"type": "number", "value": value}

def make_var(name):
    return {"type": "var", "name": name}

def make_bin(left, op, right):
    return {"type": "binop", "op": op, "left": left, "right": right}

def make_assign(name, expr):
    return {"type": "assign", "name": name, "expr": expr}

def make_show(expr):
    return {"type": "show", "expr": expr}

def make_program(statements):
    return {"type": "program", "statements": statements}


# ----------------------------
#            LEXER
# ----------------------------

def lex(text):
    pos = 0
    n = len(text)
    tokens = []
    keywords = {"show"}

    def peek():
        return text[pos] if pos < n else ""

    def advance():
        nonlocal pos
        pos += 1

    while pos < n:
        c = peek()

        if c.isspace():
            advance()
            continue

        if c.isalpha() or c == "_":
            start = pos
            while peek().isalnum() or peek() == "_":
                advance()
            advance()
            word = text[start:pos]
            if word in keywords:
                tokens.append(make_token(word.upper()))
            else:
                tokens.append(make_token("IDENT", word))
            continue

        if c.isdigit():
            start = pos
            dot = False
            while peek().isdigit() or (peek() == "." and not dot):
                if peek() == ".":
                    dot = True
                advance()
            advance()
            num = text[start:pos]
            val = float(num) if "." in num else int(num)
            tokens.append(make_token("NUMBER", val))
            continue

        if text[pos:pos+2] in ("==", "!=", "<=", ">="):
            tokens.append(make_token(text[pos:pos+2]))
            pos += 2
            continue

        if c in "+-*/=(){};,<>":
            tokens.append(make_token(c))
            advance()
            continue

        if c == "/" and pos+1 < n and text[pos+1] == "/":
            while pos < n and peek() != "\n":
                advance()
            continue

        raise SyntaxError("Unexpected character " + repr(c))

    tokens.append(make_token("EOF"))
    return tokens






def parse(tokens):
    pos = 0

    

    def cur():
        return tokens[pos]

    def eat(kind=None):
        nonlocal pos
        tok = cur()
        if kind and tok["kind"] != kind:
            raise SyntaxError("expected " + kind + " got " + tok["kind"])
        pos += 1
        return tok

    def look():




        return tokens[pos+1] if pos+1 < len(tokens) else make_token("EOF")

    def parse_program():

        stmts = []
        while cur()["kind"] != "EOF":


            stmts.append(parse_statement())
        return make_program(stmts)

    def parse_statement():
        if cur()["kind"] == "IDENT" and look()["kind"] == "=":



            name = eat("IDENT")["val"]
            eat("=")
            ex = parse_expr()
            if cur()["kind"] == ";":

                eat(";")
            return make_assign(name, ex)

        if cur()["kind"] == "SHOW":

            eat("SHOW")
            ex = parse_expr()

            if cur()["kind"] == ";":


                eat(";")
            return make_show(ex)

        ex = parse_expr()

        if cur()["kind"] == ";":



            eat(";")
        return ex

    def parse_expr():


        return parse_add()

    def parse_add():
        node = parse_mul()


        while cur()["kind"] in ("+", "-"):



            op = eat()["kind"]



            right = parse_mul()




            node = make_bin(node, op, right)
        return node

    def parse_mul():

        node = parse_unary()


        while cur()["kind"] in ("*", "/"):



            op = eat()["kind"]


            right = parse_unary()


            node = make_bin(node, op, right)


        return node

    def parse_unary():



        if cur()["kind"] == "-":

            eat("-")
            node = parse_unary()



            return make_bin(make_number(0), "-", node)
        



        return parse_primary()

    def parse_primary():
        t = cur()




        if t["kind"] == "NUMBER":
            eat("NUMBER")
            return make_number(t["val"])
        




        if t["kind"] == "IDENT":




            eat("IDENT")
            return make_var(t["val"])
        if t["kind"] == "(":
            eat("(")



            node = parse_expr()
            eat(")")
            return node
        raise SyntaxError("Unexpected token " + t["kind"])

    return parse_program()


def valid_ident(name):
    if re.match(r"^[A-Za-z_][A-Za-z0-9_]*$", name):




        return name
    


    return "_" + re.sub(r"[^A-Za-z0-9_]", "_", name)

def expr_to_py(node):
    t = node["type"]



    if t == "number":
        return repr(node["value"])
    



    if t == "var":
        return valid_ident(node["name"])
    if t == "binop":
        l = expr_to_py(node["left"])





        r = expr_to_py(node["right"])
        return f"({l} {node['op']} {r})"
    





    return "None"

def stmt_to_py(node, out):
    t = node["type"]
    if t == "assign":
        out.append(f"{valid_ident(node['name'])} = {expr_to_py(node['expr'])}")
    elif t == "show":
        out.append(f"print({expr_to_py(node['expr'])})")
    elif t in ("number","var","binop"):
        out.append(expr_to_py(node))

def convert(ast):
    out = []
    for st in ast["statements"]:
        stmt_to_py(st, out)
    return "from __future__ import annotations\n" + "\n".join(out)

def compile_spawn_to_python(source):
    tokens = lex(source)
    ast = parse(tokens)
    return convert(ast)

def compile_file(src, out=None):
    if not src.endswith(".spawn"):




        raise ValueError("Must be .spawn file")
    with open(src, "r", encoding="utf8") as f:




        source = f.read()
    py = compile_spawn_to_python(source)
    if out is None:
        out = src[:-6] + ".py"




    with open(out, "w", encoding="utf8") as f:
        f.write(py)
    return out


def run_cli(argv):
    if len(argv) < 2:




        print("Usage: spawnc file.spawn")
        return
    src = argv[1]
    out = None
    if len(argv) >= 3:
        out = argv[2]




    target = compile_file(src, out)



    print("Compiled to", target)





if __name__ == "__main__":


    run_cli(sys.argv)
