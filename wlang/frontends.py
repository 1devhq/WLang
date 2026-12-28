"""Separate source parsers for the intentionally small WC and WPY subsets."""
import ast
import re
from .core import Function, WLangError, validate_functions, MAX_SOURCE, MAX_EXPR_DEPTH, MAX_ARGS, i64, MIN_I64

def parse_source(language, source):
    if not isinstance(source,str) or len(source.encode("utf-8")) > MAX_SOURCE:
        raise WLangError("source size limit exceeded")
    try:
        if language == "WC": return validate_functions(CParser(source).parse())
        if language == "WPY": return validate_functions(parse_python(source))
        raise WLangError("unsupported adapter: " + language)
    except (SyntaxError, RecursionError, ValueError, UnicodeError) as error:
        raise WLangError("invalid or overly complex source") from error

def insert(functions, name, fn):
    if name in functions: raise WLangError("duplicate function: " + name)
    functions[name] = fn

def parse_python(source):
    tree = ast.parse(source, mode="exec")
    functions = {}
    def expr(n, depth=0):
        if depth > MAX_EXPR_DEPTH: raise WLangError("expression too deep")
        def sub(x): return expr(x,depth+1)
        if isinstance(n, ast.Constant) and type(n.value) is int: return ("int",i64(n.value))
        if isinstance(n, ast.Name): return ("var",n.id)
        if isinstance(n, ast.UnaryOp) and isinstance(n.op, ast.USub):
            if isinstance(n.operand,ast.Constant) and type(n.operand.value) is int and n.operand.value == -MIN_I64:
                return ("int", MIN_I64)
            return ("neg",sub(n.operand))
        if isinstance(n, ast.BinOp):
            ops = {ast.Add:"+",ast.Sub:"-",ast.Mult:"*",ast.FloorDiv:"//",ast.Mod:"%"}
            op = ops.get(type(n.op))
            if op: return ("bin",op,sub(n.left),sub(n.right))
        if isinstance(n, ast.Call) and isinstance(n.func,ast.Name) and not n.keywords and len(n.args)<=MAX_ARGS+2:
            func=n.func.id
            if func=="emit" and len(n.args)==1: return ("emit",sub(n.args[0]))
            if func=="wcall" and len(n.args)>=2 and all(isinstance(x,ast.Constant) and type(x.value) is str for x in n.args[:2]):
                return ("cross",n.args[0].value,n.args[1].value,tuple(map(sub,n.args[2:])))
            if func not in {"emit","wcall"}: return ("call",func,tuple(map(sub,n.args)))
        raise WLangError("unsupported WPY expression: "+type(n).__name__)
    def typed(n): return isinstance(n,ast.Name) and n.id=="int"
    for fn in tree.body:
        if not isinstance(fn,ast.FunctionDef) or fn.decorator_list or getattr(fn,"type_params",[]) or not typed(fn.returns):
            raise WLangError("WPY requires undecorated int-annotated functions")
        a=fn.args
        if a.posonlyargs or a.kwonlyargs or a.vararg or a.kwarg or a.defaults or a.kw_defaults or not all(typed(p.annotation) for p in a.args):
            raise WLangError("WPY requires ordinary int parameters")
        if len(fn.body)!=1 or not isinstance(fn.body[0],ast.Return) or fn.body[0].value is None:
            raise WLangError("WPY function body must contain exactly one return expression")
        insert(functions,fn.name,Function(tuple(p.arg for p in a.args),expr(fn.body[0].value)))
    return functions

TOKEN = re.compile(r'\s+|//[^\n]*|/\*[\s\S]*?\*/|[A-Za-z_][A-Za-z0-9_]*|[0-9]+|"[A-Za-z_][A-Za-z0-9_]*"|[(){},;*+/%-]')
class CParser:
    def __init__(self,source):
        self.tokens=[]
        pos=0
        while pos<len(source):
            m=TOKEN.match(source,pos)
            if not m: raise WLangError(f"unsupported WC token at offset {pos}")
            s=m.group()
            if not s.isspace() and not s.startswith(("//","/*")): self.tokens.append(s)
            pos=m.end()
            if len(self.tokens)>4096: raise WLangError("too many WC tokens")
        self.tokens.append("")
        self.p=0

    def peek(self): return self.tokens[self.p]
    def take(self):
        t=self.peek()
        if not t: raise WLangError("unexpected end of WC source")
        self.p+=1
        return t
    def eat(self,t):
        if self.peek()==t:
            self.take()
            return True
        return False
    def need(self,t):
        if not self.eat(t): raise WLangError(f"expected {t!r}, got {self.peek()!r}")
    def ident(self):
        t=self.take()
        if not re.fullmatch(r"[A-Za-z_][A-Za-z0-9_]*",t): raise WLangError("expected identifier")
        return t
    def literal_name(self):
        t=self.take()
        if not t.startswith('"'): raise WLangError("expected literal module/function name")
        return t[1:-1]
    def args(self):
        result=[]
        if not self.eat(")"):
            while True:
                result.append(self.expr())
                if len(result)>MAX_ARGS: raise WLangError("too many arguments")
                if self.eat(")"): break
                self.need(",")
        return tuple(result)
    def expr(self,minprec=0):
        t=self.take()
        if t=="-":
            if self.peek().isdigit() and int(self.peek())==-MIN_I64:
                self.take(); left=("int",MIN_I64)
            else: left=("neg",self.expr(3))
        elif t=="(":
            left=self.expr(); self.need(")")
        elif t.isdigit(): left=("int",i64(int(t)))
        elif re.fullmatch(r"[A-Za-z_][A-Za-z0-9_]*",t):
            if self.eat("("):
                if t=="wcall":
                    module=self.literal_name(); self.need(","); func=self.literal_name()
                    if self.eat(")"): args=()
                    else: self.need(","); args=self.args()
                    left=("cross",module,func,args)
                elif t=="emit":
                    arg=self.expr(); self.need(")"); left=("emit",arg)
                else: left=("call",t,self.args())
            else: left=("var",t)
        else: raise WLangError("unexpected expression token: "+t)
        precedence={"+":1,"-":1,"*":2,"/":2,"%":2}
        while self.peek() in precedence and precedence[self.peek()]>=minprec:
            op=self.take()
            right=self.expr(precedence[op]+1)
            left=("bin","c%" if op=="%" else op,left,right)
        return left
    def parse(self):
        functions={}
        while self.peek():
            self.need("int64_t"); name=self.ident(); self.need("(")
            params=[]
            if not self.eat(")"):
                if self.eat("void"): self.need(")")
                else:
                    while True:
                        self.need("int64_t"); params.append(self.ident())
                        if self.eat(")"): break
                        self.need(",")
            self.need("{"); self.need("return"); expr=self.expr(); self.need(";"); self.need("}")
            insert(functions,name,Function(tuple(params),expr))
        return functions
