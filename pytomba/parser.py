from typing import List, Optional
from .lexer import Token, Lexer
from .ast_nodes import *
from .translations import traduzir_para_python

class Parser:
    def __init__(self, tokens: List[Token]):
        self.tokens = tokens
        self.pos = 0
    
    def atual(self) -> Optional[Token]:
        if self.pos >= len(self.tokens):
            return None
        return self.tokens[self.pos]
    
    def avancar(self):
        if self.pos < len(self.tokens):
            self.pos += 1
    
    def esperar(self, tipo: str, valor: Optional[str] = None) -> Token:
        token = self.atual()
        if not token or token.tipo != tipo:
            raise SyntaxError(f"Esperado {tipo}, encontrado {token.tipo if token else 'EOF'}")
        if valor and token.valor != valor:
            raise SyntaxError(f"Esperado {valor}, encontrado {token.valor}")
        self.avancar()
        return token
    
    def consumir_se(self, tipo: str, valor: Optional[str] = None) -> bool:
        token = self.atual()
        if token and token.tipo == tipo:
            if valor is None or token.valor == valor:
                self.avancar()
                return True
        return False
    
    def pular_newlines(self):
        while self.consumir_se("NEWLINE"):
            pass
    
    def parse(self) -> Programa:
        declaracoes = []
        self.pular_newlines()
        while self.atual() and self.atual().tipo != "EOF":
            decl = self.declaracao()
            if decl:
                declaracoes.append(decl)
            self.pular_newlines()
        return Programa(declaracoes)
    
    def declaracao(self):
        if self.consumir_se("PALAVRA_CHAVE", "definir") or self.consumir_se("PALAVRA_CHAVE", "faz"):
            return self.funcao_def()
        if self.consumir_se("PALAVRA_CHAVE", "classe"):
            return self.classe_def()
        if self.consumir_se("PALAVRA_CHAVE", "importa"):
            return self.importa()
        if self.consumir_se("PALAVRA_CHAVE", "de"):
            return self.de_importa()
        if self.consumir_se("PALAVRA_CHAVE", "global"):
            return self.global_decl()
        if self.consumir_se("PALAVRA_CHAVE", "nao_local"):
            return self.nao_local_decl()
        if self.consumir_se("PALAVRA_CHAVE", "del"):
            return self.del_decl()
        return self.statement()
    
    def funcao_def(self):
        nome = self.esperar("IDENTIFICADOR").valor
        self.esperar("OPERADOR", "(")
        parametros = self.lista_parametros()
        self.esperar("OPERADOR", ")")
        self.esperar("OPERADOR", ":")
        self.pular_newlines()
        corpo = self.bloco()
        return FuncaoDef(nome, parametros, corpo)
    
    def lista_parametros(self):
        params = []
        if self.atual() and self.atual().valor == ")":
            return params
        
        while True:
            if self.consumir_se("OPERADOR", "*"):
                if self.consumir_se("OPERADOR", "*"):
                    nome = self.esperar("IDENTIFICADOR").valor
                    params.append(("**kwargs", nome))
                else:
                    nome = self.esperar("IDENTIFICADOR").valor
                    params.append(("*args", nome))
            else:
                nome = self.esperar("IDENTIFICADOR").valor
                default = None
                if self.consumir_se("OPERADOR", "="):
                    default = self.expressao()
                params.append((nome, default))
            
            if not self.consumir_se("OPERADOR", ","):
                break
        return params
    
    def classe_def(self):
        nome = self.esperar("IDENTIFICADOR").valor
        bases = []
        if self.consumir_se("OPERADOR", "("):
            if not self.consumir_se("OPERADOR", ")"):
                while True:
                    bases.append(self.expressao())
                    if not self.consumir_se("OPERADOR", ","):
                        break
                self.esperar("OPERADOR", ")")
        self.esperar("OPERADOR", ":")
        self.pular_newlines()
        corpo = self.bloco()
        return ClasseDef(nome, bases, corpo)
    
    def importa(self):
        modulo = []
        while True:
            modulo.append(self.esperar("IDENTIFICADOR").valor)
            if not self.consumir_se("OPERADOR", "."):
                break
        nome_modulo = ".".join(modulo)
        como = None
        if self.consumir_se("PALAVRA_CHAVE", "como"):
            como = self.esperar("IDENTIFICADOR").valor
        return Importa(nome_modulo, como)
    
    def de_importa(self):
        modulo = []
        while True:
            modulo.append(self.esperar("IDENTIFICADOR").valor)
            if not self.consumir_se("OPERADOR", "."):
                break
        nome_modulo = ".".join(modulo)
        self.esperar("PALAVRA_CHAVE", "importa")
        nomes = []
        while True:
            nome = self.esperar("IDENTIFICADOR").valor
            como = None
            if self.consumir_se("PALAVRA_CHAVE", "como"):
                como = self.esperar("IDENTIFICADOR").valor
            nomes.append((nome, como))
            if not self.consumir_se("OPERADOR", ","):
                break
        return DeImporta(nome_modulo, nomes, None)
    
    def global_decl(self):
        nomes = []
        while True:
            nomes.append(self.esperar("IDENTIFICADOR").valor)
            if not self.consumir_se("OPERADOR", ","):
                break
        return Global(nomes)
    
    def nao_local_decl(self):
        nomes = []
        while True:
            nomes.append(self.esperar("IDENTIFICADOR").valor)
            if not self.consumir_se("OPERADOR", ","):
                break
        return NaoLocal(nomes)
    
    def del_decl(self):
        alvos = []
        while True:
            alvos.append(self.expressao())
            if not self.consumir_se("OPERADOR", ","):
                break
        return Del(alvos)
    
    def statement(self):
        if self.consumir_se("PALAVRA_CHAVE", "se"):
            return self.se()
        if self.consumir_se("PALAVRA_CHAVE", "para"):
            return self.para()
        if self.consumir_se("PALAVRA_CHAVE", "enquanto"):
            return self.enquanto()
        if self.consumir_se("PALAVRA_CHAVE", "tenta"):
            return self.tenta()
        if self.consumir_se("PALAVRA_CHAVE", "retorna") or self.consumir_se("PALAVRA_CHAVE", "devolve"):
            return self.retorna()
        if self.consumir_se("PALAVRA_CHAVE", "quebra") or self.consumir_se("PALAVRA_CHAVE", "para_ai"):
            return Quebra()
        if self.consumir_se("PALAVRA_CHAVE", "continua"):
            return Continua()
        if self.consumir_se("PALAVRA_CHAVE", "passa") or self.consumir_se("PALAVRA_CHAVE", "deixa_ai"):
            return Passa()
        if self.consumir_se("PALAVRA_CHAVE", "levanta") or self.consumir_se("PALAVRA_CHAVE", "joga"):
            return self.levanta()
        if self.consumir_se("PALAVRA_CHAVE", "afirma") or self.consumir_se("PALAVRA_CHAVE", "garante"):
            return self.afirma()
        if self.consumir_se("PALAVRA_CHAVE", "com"):
            return self.com()
        return self.expressao_statement()
    
    def se(self):
        condicao = self.expressao()
        self.esperar("OPERADOR", ":")
        self.pular_newlines()
        corpo = self.bloco()
        senao_se = None
        senao = []
        if self.consumir_se("PALAVRA_CHAVE", "senao_se"):
            senao_se = self.se()
        elif self.consumir_se("PALAVRA_CHAVE", "senao"):
            self.esperar("OPERADOR", ":")
            self.pular_newlines()
            senao = self.bloco()
        return Se(condicao, corpo, senao_se, senao)
    
    def para(self):
        if self.atual() and self.atual().tipo == "IDENTIFICADOR":
            variavel = Nome(self.esperar("IDENTIFICADOR").valor)
        else:
            variavel = self.expressao()
        if not self.consumir_se("OPERADOR_LOGICO", "em"):
            self.esperar("OPERADOR_LOGICO", "em")
        iteravel = self.expressao()
        self.esperar("OPERADOR", ":")
        self.pular_newlines()
        corpo = self.bloco()
        senao = []
        if self.consumir_se("PALAVRA_CHAVE", "senao"):
            self.esperar("OPERADOR", ":")
            self.pular_newlines()
            senao = self.bloco()
        return Para(variavel, iteravel, corpo, senao)
    
    def enquanto(self):
        condicao = self.expressao()
        self.esperar("OPERADOR", ":")
        self.pular_newlines()
        corpo = self.bloco()
        senao = []
        if self.consumir_se("PALAVRA_CHAVE", "senao"):
            self.esperar("OPERADOR", ":")
            self.pular_newlines()
            senao = self.bloco()
        return Enquanto(condicao, corpo, senao)
    
    def tenta(self):
        self.esperar("OPERADOR", ":")
        self.pular_newlines()
        corpo = self.bloco()
        exceto_lista = []
        while self.consumir_se("PALAVRA_CHAVE", "exceto"):
            tipo = None
            nome = None
            if self.atual() and self.atual().tipo != "OPERADOR":
                tipo = self.expressao()
                if self.consumir_se("PALAVRA_CHAVE", "como"):
                    nome = self.esperar("IDENTIFICADOR").valor
            self.esperar("OPERADOR", ":")
            self.pular_newlines()
            corpo_exceto = self.bloco()
            exceto_lista.append(Exceto(tipo, nome, corpo_exceto))
        finalmente = []
        if self.consumir_se("PALAVRA_CHAVE", "finalmente"):
            self.esperar("OPERADOR", ":")
            self.pular_newlines()
            finalmente = self.bloco()
        return Tenta(corpo, exceto_lista, finalmente)
    
    def retorna(self):
        valor = None
        if self.atual() and self.atual().tipo != "NEWLINE" and self.atual().tipo != "EOF":
            valor = self.expressao()
        return Retorna(valor)
    
    def levanta(self):
        excecao = None
        if self.atual() and self.atual().tipo != "NEWLINE" and self.atual().tipo != "EOF":
            excecao = self.expressao()
        return Levanta(excecao)
    
    def afirma(self):
        condicao = self.expressao()
        mensagem = None
        if self.consumir_se("OPERADOR", ","):
            mensagem = self.expressao()
        return Afirma(condicao, mensagem)
    
    def com(self):
        contexto = self.expressao()
        variavel = None
        if self.consumir_se("PALAVRA_CHAVE", "como"):
            variavel = self.expressao()
        self.esperar("OPERADOR", ":")
        self.pular_newlines()
        corpo = self.bloco()
        return Com(contexto, variavel, corpo)
    
    def expressao_statement(self):
        expr = self.expressao()
        if isinstance(expr, Atribuicao):
            return expr
        return Expressao(expr)
    
    def bloco(self):
        statements = []
        self.pular_newlines()
        
        if self.consumir_se("INDENT"):
            while True:
                self.pular_newlines()
                if self.consumir_se("DEDENT"):
                    break
                if not self.atual() or self.atual().tipo == "EOF":
                    break
                stmt = self.statement()
                if stmt:
                    statements.append(stmt)
        else:
            stmt = self.statement()
            if stmt:
                statements.append(stmt)
        
        return statements
    
    def expressao(self):
        return self.expressao_atribuicao()
    
    def expressao_atribuicao(self):
        esquerda = self.expressao_ternaria()
        if self.consumir_se("OPERADOR", "="):
            direita = self.expressao_atribuicao()
            return Atribuicao(esquerda, direita)
        if self.consumir_se("OPERADOR", "+="):
            direita = self.expressao_atribuicao()
            return Atribuicao(esquerda, BinOp(esquerda, "+", direita))
        if self.consumir_se("OPERADOR", "-="):
            direita = self.expressao_atribuicao()
            return Atribuicao(esquerda, BinOp(esquerda, "-", direita))
        if self.consumir_se("OPERADOR", "*="):
            direita = self.expressao_atribuicao()
            return Atribuicao(esquerda, BinOp(esquerda, "*", direita))
        if self.consumir_se("OPERADOR", "/="):
            direita = self.expressao_atribuicao()
            return Atribuicao(esquerda, BinOp(esquerda, "/", direita))
        return esquerda
    
    def expressao_ternaria(self):
        expr = self.expressao_ou()
        if self.consumir_se("OPERADOR", "?"):
            corpo = self.expressao_ternaria()
            self.esperar("OPERADOR", ":")
            senao = self.expressao_ternaria()
            return SeExpressao(expr, corpo, senao)
        return expr
    
    def expressao_ou(self):
        esquerda = self.expressao_e()
        while self.consumir_se("OPERADOR_LOGICO", "ou"):
            direita = self.expressao_e()
            esquerda = BinOp(esquerda, "or", direita)
        return esquerda
    
    def expressao_e(self):
        esquerda = self.expressao_nao()
        while self.consumir_se("OPERADOR_LOGICO", "e"):
            direita = self.expressao_nao()
            esquerda = BinOp(esquerda, "and", direita)
        return esquerda
    
    def expressao_nao(self):
        if self.consumir_se("OPERADOR_LOGICO", "nao"):
            operando = self.expressao_nao()
            return UnaryOp("not", operando)
        return self.expressao_comparacao()
    
    def expressao_comparacao(self):
        esquerda = self.expressao_bitwise()
        ops = []
        comparadores = []
        while True:
            if self.consumir_se("OPERADOR", "<"):
                ops.append("<")
                comparadores.append(self.expressao_bitwise())
            elif self.consumir_se("OPERADOR", ">"):
                ops.append(">")
                comparadores.append(self.expressao_bitwise())
            elif self.consumir_se("OPERADOR", "<="):
                ops.append("<=")
                comparadores.append(self.expressao_bitwise())
            elif self.consumir_se("OPERADOR", ">="):
                ops.append(">=")
                comparadores.append(self.expressao_bitwise())
            elif self.consumir_se("OPERADOR", "=="):
                ops.append("==")
                comparadores.append(self.expressao_bitwise())
            elif self.consumir_se("OPERADOR", "!="):
                ops.append("!=")
                comparadores.append(self.expressao_bitwise())
            elif self.consumir_se("OPERADOR_LOGICO", "eh") or self.consumir_se("OPERADOR_LOGICO", "e"):
                ops.append("is")
                comparadores.append(self.expressao_bitwise())
            elif self.consumir_se("OPERADOR_LOGICO", "nao_eh"):
                ops.append("is not")
                comparadores.append(self.expressao_bitwise())
            elif self.consumir_se("OPERADOR_LOGICO", "em"):
                ops.append("in")
                comparadores.append(self.expressao_bitwise())
            elif self.consumir_se("OPERADOR_LOGICO", "nao_em"):
                ops.append("not in")
                comparadores.append(self.expressao_bitwise())
            else:
                break
        if ops:
            return Comparacao(esquerda, ops, comparadores)
        return esquerda
    
    def expressao_bitwise(self):
        esquerda = self.expressao_shift()
        while True:
            if self.consumir_se("OPERADOR", "|"):
                direita = self.expressao_shift()
                esquerda = BinOp(esquerda, "|", direita)
            elif self.consumir_se("OPERADOR", "^"):
                direita = self.expressao_shift()
                esquerda = BinOp(esquerda, "^", direita)
            elif self.consumir_se("OPERADOR", "&"):
                direita = self.expressao_shift()
                esquerda = BinOp(esquerda, "&", direita)
            else:
                break
        return esquerda
    
    def expressao_shift(self):
        esquerda = self.expressao_aritmetica()
        while True:
            if self.consumir_se("OPERADOR", "<<"):
                direita = self.expressao_aritmetica()
                esquerda = BinOp(esquerda, "<<", direita)
            elif self.consumir_se("OPERADOR", ">>"):
                direita = self.expressao_aritmetica()
                esquerda = BinOp(esquerda, ">>", direita)
            else:
                break
        return esquerda
    
    def expressao_aritmetica(self):
        esquerda = self.expressao_termo()
        while True:
            if self.consumir_se("OPERADOR", "+"):
                direita = self.expressao_termo()
                esquerda = BinOp(esquerda, "+", direita)
            elif self.consumir_se("OPERADOR", "-"):
                direita = self.expressao_termo()
                esquerda = BinOp(esquerda, "-", direita)
            else:
                break
        return esquerda
    
    def expressao_termo(self):
        esquerda = self.expressao_fator()
        while True:
            if self.consumir_se("OPERADOR", "*"):
                direita = self.expressao_fator()
                esquerda = BinOp(esquerda, "*", direita)
            elif self.consumir_se("OPERADOR", "/"):
                direita = self.expressao_fator()
                esquerda = BinOp(esquerda, "/", direita)
            elif self.consumir_se("OPERADOR", "%"):
                direita = self.expressao_fator()
                esquerda = BinOp(esquerda, "%", direita)
            elif self.consumir_se("OPERADOR", "//"):
                direita = self.expressao_fator()
                esquerda = BinOp(esquerda, "//", direita)
            else:
                break
        return esquerda
    
    def expressao_fator(self):
        if self.consumir_se("OPERADOR", "+"):
            return UnaryOp("+", self.expressao_fator())
        if self.consumir_se("OPERADOR", "-"):
            return UnaryOp("-", self.expressao_fator())
        if self.consumir_se("OPERADOR", "~"):
            return UnaryOp("~", self.expressao_fator())
        return self.expressao_power()
    
    def expressao_power(self):
        esquerda = self.expressao_primaria()
        if self.consumir_se("OPERADOR", "**"):
            direita = self.expressao_fator()
            return BinOp(esquerda, "**", direita)
        return esquerda
    
    def expressao_primaria(self):
        if self.consumir_se("OPERADOR", "("):
            expr = self.expressao()
            self.esperar("OPERADOR", ")")
            return expr
        if self.consumir_se("OPERADOR", "["):
            return self.lista()
        if self.consumir_se("OPERADOR", "{"):
            return self.dicionario_ou_conjunto()
        if self.atual() and self.atual().tipo == "VALOR_ESPECIAL":
            token = self.atual()
            self.avancar()
            from .translations import VALORES_ESPECIAIS
            return Constante(VALORES_ESPECIAIS[token.valor])
        if self.atual() and self.atual().tipo in ("INT", "FLOAT"):
            token = self.atual()
            self.avancar()
            if token.tipo == "INT":
                return Constante(int(token.valor))
            return Constante(float(token.valor))
        if self.atual() and self.atual().tipo in ("STRING", "FSTRING"):
            token = self.atual()
            self.avancar()
            if token.tipo == "FSTRING":
                valor_str = eval(token.valor)
                if isinstance(valor_str, str) and '{' in valor_str:
                    return FormatoString(valor_str, [])
            valor = eval(token.valor)
            return Constante(valor)
        if self.atual() and self.atual().tipo == "IDENTIFICADOR":
            token = self.atual()
            if token.valor == "f":
                olhar = self.olhar_ahead()
                if olhar and olhar.tipo in ("STRING", "FSTRING"):
                    self.avancar()
                    string_token = self.esperar("STRING" if self.atual().tipo == "STRING" else "FSTRING")
                    valor_str = eval(string_token.valor)
                    if isinstance(valor_str, str) and '{' in valor_str:
                        return FormatoString(valor_str, [])
                    return Constante(valor_str)
            self.avancar()
            return self.expressao_pos_primaria(Nome(token.valor))
        if self.atual() and self.atual().tipo == "BUILTIN":
            token = self.atual()
            self.avancar()
            nome_python = traduzir_para_python(token.valor)
            return self.expressao_pos_primaria(Nome(nome_python))
        raise SyntaxError(f"Expressão primária inesperada: {self.atual()}")
    
    def expressao_pos_primaria(self, expr):
        while True:
            if self.consumir_se("OPERADOR", "("):
                argumentos = []
                kwargs = {}
                if not self.consumir_se("OPERADOR", ")"):
                    while True:
                        if self.atual() and self.atual().tipo == "IDENTIFICADOR" and self.olhar_ahead() and self.olhar_ahead().valor == "=":
                            nome = self.esperar("IDENTIFICADOR").valor
                            self.esperar("OPERADOR", "=")
                            valor = self.expressao()
                            kwargs[nome] = valor
                        else:
                            argumentos.append(self.expressao())
                        if not self.consumir_se("OPERADOR", ","):
                            break
                    self.esperar("OPERADOR", ")")
                expr = Chamada(expr, argumentos, kwargs)
            elif self.consumir_se("OPERADOR", "["):
                slice_expr = self.expressao()
                self.esperar("OPERADOR", "]")
                expr = Subscript(expr, slice_expr)
            elif self.consumir_se("OPERADOR", "."):
                attr = self.esperar("IDENTIFICADOR").valor
                expr = Atributo(expr, attr)
            else:
                break
        return expr
    
    def olhar_ahead(self):
        if self.pos + 1 < len(self.tokens):
            return self.tokens[self.pos + 1]
        return None
    
    def lista(self):
        elementos = []
        if not self.consumir_se("OPERADOR", "]"):
            while True:
                elementos.append(self.expressao())
                if not self.consumir_se("OPERADOR", ","):
                    break
            self.esperar("OPERADOR", "]")
        return Lista(elementos)
    
    def dicionario_ou_conjunto(self):
        if self.consumir_se("OPERADOR", "}"):
            return Conjunto([])
        primeiro = self.expressao()
        if self.consumir_se("OPERADOR", ":"):
            chaves = [primeiro]
            valores = [self.expressao()]
            while self.consumir_se("OPERADOR", ","):
                if self.consumir_se("OPERADOR", "}"):
                    break
                chaves.append(self.expressao())
                self.esperar("OPERADOR", ":")
                valores.append(self.expressao())
            self.esperar("OPERADOR", "}")
            return Dicionario(chaves, valores)
        else:
            elementos = [primeiro]
            while self.consumir_se("OPERADOR", ","):
                if self.consumir_se("OPERADOR", "}"):
                    break
                elementos.append(self.expressao())
            self.esperar("OPERADOR", "}")
            return Conjunto(elementos)

