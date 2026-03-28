#!/usr/bin/env python3
"""Pure Python Lisp interpreter."""
import re,sys,math,operator as op
def tokenize(s): return s.replace("("," ( ").replace(")"," ) ").split()
def parse(tokens):
    if not tokens: raise SyntaxError("unexpected EOF")
    t=tokens.pop(0)
    if t=="(":
        L=[]
        while tokens[0]!=")": L.append(parse(tokens))
        tokens.pop(0); return L
    elif t==")": raise SyntaxError("unexpected )")
    else:
        try: return int(t)
        except:
            try: return float(t)
            except: return t
def standard_env():
    env={"pi":math.pi,"e":math.e,"+":op.add,"-":op.sub,"*":op.mul,"/":op.truediv,
        "//":op.floordiv,"%":op.mod,"=":op.eq,"<":op.lt,">":op.gt,"<=":op.le,">=":op.ge,
        "not":op.not_,"abs":abs,"max":max,"min":min,"round":round,
        "car":lambda x:x[0],"cdr":lambda x:x[1:],"cons":lambda x,y:[x]+y,
        "list":lambda *x:list(x),"len":len,"null?":lambda x:x==[],
        "number?":lambda x:isinstance(x,(int,float)),"print":lambda x:print(x) or x,
        "map":lambda f,l:list(map(f,l)),"filter":lambda f,l:list(filter(f,l)),
        "apply":lambda f,args:f(*args),"begin":lambda *x:x[-1]}
    return env
class Env(dict):
    def __init__(self,params=(),args=(),outer=None):
        self.update(zip(params,args)); self.outer=outer
    def find(self,var):
        if var in self: return self
        if self.outer: return self.outer.find(var)
        raise NameError(var)
def eval(x,env):
    if isinstance(x,str): return env.find(x)[x]
    elif not isinstance(x,list): return x
    elif x[0]=="quote": return x[1]
    elif x[0]=="if": return eval(x[2] if eval(x[1],env) else x[3],env)
    elif x[0]=="define": env[x[1]]=eval(x[2],env); return None
    elif x[0]=="set!": env.find(x[1])[x[1]]=eval(x[2],env)
    elif x[0]=="lambda": return lambda *args:eval(x[2],Env(x[1],args,env))
    elif x[0]=="let":
        bindings=x[1]; body=x[2]
        new_env=Env(outer=env)
        for b in bindings: new_env[b[0]]=eval(b[1],env)
        return eval(body,new_env)
    else:
        proc=eval(x[0],env); args=[eval(a,env) for a in x[1:]]
        return proc(*args)
def run(program):
    env=Env(outer=None); env.update(standard_env())
    result=None
    for expr in program.split("\n"):
        expr=expr.strip()
        if expr and not expr.startswith(";"): result=eval(parse(tokenize(expr)),env)
    return result
if __name__=="__main__":
    env=Env(outer=None); env.update(standard_env())
    tests=["(+ 1 2)","(* 3 (+ 4 5))","(if (> 3 2) 1 0)"]
    for t in tests:
        r=eval(parse(tokenize(t)),env); print(f"{t} => {r}")
    eval(parse(tokenize("(define fib (lambda (n) (if (< n 2) n (+ (fib (- n 1)) (fib (- n 2))))))")),env)
    r=eval(parse(tokenize("(fib 10)")),env)
    assert r==55; print(f"(fib 10) => {r}")
    print("Lisp OK")
