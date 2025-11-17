class ASTNode:
    def __init__(self, tipo, **kwargs):
        self.tipo = tipo
        for key, value in kwargs.items():
            setattr(self, key, value)
    
    def __repr__(self):
        attrs = ", ".join(f"{k}={v!r}" for k, v in self.__dict__.items() if k != "tipo")
        return f"{self.tipo}({attrs})"

class Programa(ASTNode):
    def __init__(self, declaracoes):
        super().__init__("Programa", declaracoes=declaracoes)

class FuncaoDef(ASTNode):
    def __init__(self, nome, parametros, corpo, decoradores=None):
        super().__init__("FuncaoDef", nome=nome, parametros=parametros or [], corpo=corpo or [], decoradores=decoradores or [])

class ClasseDef(ASTNode):
    def __init__(self, nome, bases, corpo, decoradores=None):
        super().__init__("ClasseDef", nome=nome, bases=bases or [], corpo=corpo or [], decoradores=decoradores or [])

class Se(ASTNode):
    def __init__(self, condicao, corpo, senao_se=None, senao=None):
        super().__init__("Se", condicao=condicao, corpo=corpo or [], senao_se=senao_se, senao=senao or [])

class Para(ASTNode):
    def __init__(self, variavel, iteravel, corpo, senao=None):
        super().__init__("Para", variavel=variavel, iteravel=iteravel, corpo=corpo or [], senao=senao or [])

class Enquanto(ASTNode):
    def __init__(self, condicao, corpo, senao=None):
        super().__init__("Enquanto", condicao=condicao, corpo=corpo or [], senao=senao or [])

class Tenta(ASTNode):
    def __init__(self, corpo, exceto=None, finalmente=None):
        super().__init__("Tenta", corpo=corpo or [], exceto=exceto or [], finalmente=finalmente or [])

class Exceto(ASTNode):
    def __init__(self, tipo=None, nome=None, corpo=None):
        super().__init__("Exceto")
        self.tipo = tipo
        self.nome = nome
        self.corpo = corpo or []

class Retorna(ASTNode):
    def __init__(self, valor=None):
        super().__init__("Retorna", valor=valor)

class Quebra(ASTNode):
    def __init__(self):
        super().__init__("Quebra")

class Continua(ASTNode):
    def __init__(self):
        super().__init__("Continua")

class Passa(ASTNode):
    def __init__(self):
        super().__init__("Passa")

class Levanta(ASTNode):
    def __init__(self, excecao=None):
        super().__init__("Levanta", excecao=excecao)

class Afirma(ASTNode):
    def __init__(self, condicao, mensagem=None):
        super().__init__("Afirma", condicao=condicao, mensagem=mensagem)

class Com(ASTNode):
    def __init__(self, contexto, variavel=None, corpo=None):
        super().__init__("Com", contexto=contexto, variavel=variavel, corpo=corpo or [])

class Importa(ASTNode):
    def __init__(self, modulo, como=None):
        super().__init__("Importa", modulo=modulo, como=como)

class DeImporta(ASTNode):
    def __init__(self, modulo, nomes, como=None):
        super().__init__("DeImporta", modulo=modulo, nomes=nomes, como=como)

class Atribuicao(ASTNode):
    def __init__(self, alvo, valor):
        super().__init__("Atribuicao", alvo=alvo, valor=valor)

class Expressao(ASTNode):
    def __init__(self, valor):
        super().__init__("Expressao", valor=valor)

class Chamada(ASTNode):
    def __init__(self, funcao, argumentos=None, kwargs=None):
        super().__init__("Chamada", funcao=funcao, argumentos=argumentos or [], kwargs=kwargs or [])

class Nome(ASTNode):
    def __init__(self, id):
        super().__init__("Nome", id=id)

class Constante(ASTNode):
    def __init__(self, valor):
        super().__init__("Constante", valor=valor)

class BinOp(ASTNode):
    def __init__(self, esquerda, op, direita):
        super().__init__("BinOp", esquerda=esquerda, op=op, direita=direita)

class UnaryOp(ASTNode):
    def __init__(self, op, operando):
        super().__init__("UnaryOp", op=op, operando=operando)

class Comparacao(ASTNode):
    def __init__(self, esquerda, ops, comparadores):
        super().__init__("Comparacao", esquerda=esquerda, ops=ops, comparadores=comparadores)

class Lista(ASTNode):
    def __init__(self, elementos=None):
        super().__init__("Lista", elementos=elementos or [])

class Tupla(ASTNode):
    def __init__(self, elementos=None):
        super().__init__("Tupla", elementos=elementos or [])

class Dicionario(ASTNode):
    def __init__(self, chaves=None, valores=None):
        super().__init__("Dicionario", chaves=chaves or [], valores=valores or [])

class Conjunto(ASTNode):
    def __init__(self, elementos=None):
        super().__init__("Conjunto", elementos=elementos or [])

class Subscript(ASTNode):
    def __init__(self, valor, slice):
        super().__init__("Subscript", valor=valor, slice=slice)

class Atributo(ASTNode):
    def __init__(self, valor, attr):
        super().__init__("Atributo", valor=valor, attr=attr)

class Lambda(ASTNode):
    def __init__(self, parametros, corpo):
        super().__init__("Lambda", parametros=parametros or [], corpo=corpo)

class SeExpressao(ASTNode):
    def __init__(self, condicao, corpo, senao):
        super().__init__("SeExpressao", condicao=condicao, corpo=corpo, senao=senao)

class ListaComp(ASTNode):
    def __init__(self, elemento, geradores):
        super().__init__("ListaComp", elemento=elemento, geradores=geradores)

class Gerador(ASTNode):
    def __init__(self, alvo, iteravel, condicoes=None):
        super().__init__("Gerador", alvo=alvo, iteravel=iteravel, condicoes=condicoes or [])

class Global(ASTNode):
    def __init__(self, nomes):
        super().__init__("Global", nomes=nomes)

class NaoLocal(ASTNode):
    def __init__(self, nomes):
        super().__init__("NaoLocal", nomes=nomes)

class Del(ASTNode):
    def __init__(self, alvos):
        super().__init__("Del", alvos=alvos)

class FormatoString(ASTNode):
    def __init__(self, valor, expressoes=None):
        super().__init__("FormatoString", valor=valor, expressoes=expressoes or [])

