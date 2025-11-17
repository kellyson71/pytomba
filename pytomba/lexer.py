import re
from typing import List, Tuple, Optional
from .translations import PALAVRAS_CHAVE, OPERADORES_LOGICOS, VALORES_ESPECIAIS, FUNCOES_BUILTIN

class Token:
    def __init__(self, tipo: str, valor: str, linha: int, coluna: int):
        self.tipo = tipo
        self.valor = valor
        self.linha = linha
        self.coluna = coluna
    
    def __repr__(self):
        return f"Token({self.tipo}, {self.valor!r}, linha={self.linha}, coluna={self.coluna})"

class Lexer:
    def __init__(self, codigo: str):
        self.codigo = codigo
        self.pos = 0
        self.linha = 1
        self.coluna = 1
        self.tokens = []
        self.pilha_indentacao = [0]
    
    def erro(self, mensagem: str):
        raise SyntaxError(f"Erro de sintaxe na linha {self.linha}, coluna {self.coluna}: {mensagem}")
    
    def avancar(self, n: int = 1):
        for _ in range(n):
            if self.pos < len(self.codigo) and self.codigo[self.pos] == '\n':
                self.linha += 1
                self.coluna = 1
            else:
                self.coluna += 1
            self.pos += 1
    
    def atual(self) -> Optional[str]:
        if self.pos >= len(self.codigo):
            return None
        return self.codigo[self.pos]
    
    def olhar_ahead(self, n: int = 1) -> Optional[str]:
        pos = self.pos + n
        if pos >= len(self.codigo):
            return None
        return self.codigo[pos]
    
    def pular_espacos(self):
        while self.atual() and self.atual() in ' \t\r':
            self.avancar()
    
    def obter_indentacao(self) -> int:
        inicio = self.pos
        espacos = 0
        tabs = 0
        while inicio < len(self.codigo) and self.codigo[inicio] in ' \t':
            if self.codigo[inicio] == ' ':
                espacos += 1
            elif self.codigo[inicio] == '\t':
                tabs += 1
            inicio += 1
        return espacos + (tabs * 4)
    
    def pular_comentario(self):
        if self.atual() == '#':
            while self.atual() and self.atual() != '\n':
                self.avancar()
    
    def ler_numero(self, linha: str = None) -> str:
        if linha is None:
            linha = self.codigo
        inicio = self.pos
        atual_char = linha[self.pos] if self.pos < len(linha) else None
        proximo_char = linha[self.pos + 1] if self.pos + 1 < len(linha) else None
        
        if atual_char == '0' and proximo_char and proximo_char in 'xX':
            self.pos += 2
            while self.pos < len(linha) and re.match(r'[0-9a-fA-F]', linha[self.pos]):
                self.pos += 1
        elif atual_char == '0' and proximo_char and proximo_char in 'oO':
            self.pos += 2
            while self.pos < len(linha) and re.match(r'[0-7]', linha[self.pos]):
                self.pos += 1
        elif atual_char == '0' and proximo_char and proximo_char in 'bB':
            self.pos += 2
            while self.pos < len(linha) and linha[self.pos] in '01':
                self.pos += 1
        else:
            while self.pos < len(linha) and re.match(r'[0-9]', linha[self.pos]):
                self.pos += 1
            if self.pos < len(linha) and linha[self.pos] == '.':
                self.pos += 1
                while self.pos < len(linha) and re.match(r'[0-9]', linha[self.pos]):
                    self.pos += 1
            if self.pos < len(linha) and linha[self.pos] in 'eE':
                self.pos += 1
                if self.pos < len(linha) and linha[self.pos] in '+-':
                    self.pos += 1
                while self.pos < len(linha) and re.match(r'[0-9]', linha[self.pos]):
                    self.pos += 1
        return linha[inicio:self.pos]
    
    def ler_string(self, delimitador: str) -> str:
        inicio = self.pos
        self.avancar()
        escape = False
        while self.atual():
            if escape:
                escape = False
                self.avancar()
                continue
            if self.atual() == '\\':
                escape = True
                self.avancar()
                continue
            if self.atual() == delimitador:
                self.avancar()
                return self.codigo[inicio:self.pos]
            self.avancar()
        self.erro("String não fechada")
    
    def ler_identificador(self) -> str:
        inicio = self.pos
        if self.atual() and (self.atual() == '_' or self.atual().isalpha()):
            self.avancar()
            while self.atual() and (self.atual() == '_' or self.atual().isalnum()):
                self.avancar()
        return self.codigo[inicio:self.pos]
    
    def ler_operador(self) -> Optional[str]:
        operadores = [
            '==', '!=', '<=', '>=', '//', '**', '<<', '>>',
            '+=', '-=', '*=', '/=', '%=', '//=', '**=', '&=', '|=', '^=',
            '<<=', '>>=', ':=',
            '...',
        ]
        for op in operadores:
            if self.codigo[self.pos:self.pos+len(op)] == op:
                self.avancar(len(op))
                return op
        
        op_simples = '+-*/%&|^~<>()[]{}.,:;@='
        if self.atual() in op_simples:
            char = self.atual()
            self.avancar()
            return char
        return None
    
    def ler_operador_linha(self, linha: str) -> Optional[str]:
        operadores = [
            '==', '!=', '<=', '>=', '//', '**', '<<', '>>',
            '+=', '-=', '*=', '/=', '%=', '//=', '**=', '&=', '|=', '^=',
            '<<=', '>>=', ':=',
            '...',
        ]
        for op in operadores:
            if linha[self.pos:self.pos+len(op)] == op:
                self.pos += len(op)
                return op
        
        op_simples = '+-*/%&|^~<>()[]{}.,:;@='
        if self.pos < len(linha) and linha[self.pos] in op_simples:
            char = linha[self.pos]
            self.pos += 1
            return char
        return None
    
    def ler_identificador_linha(self, linha: str) -> str:
        inicio = self.pos
        if self.pos < len(linha) and (linha[self.pos] == '_' or linha[self.pos].isalpha()):
            self.pos += 1
            while self.pos < len(linha) and (linha[self.pos] == '_' or linha[self.pos].isalnum()):
                self.pos += 1
        return linha[inicio:self.pos]
    
    def tokenizar_linha(self, linha: str, num_linha: int):
        tokens = []
        indentacao = 0
        i = 0
        
        while i < len(linha) and linha[i] in ' \t':
            if linha[i] == ' ':
                indentacao += 1
            elif linha[i] == '\t':
                indentacao += 4
            i += 1
        
        linha_sem_indent = linha[i:].strip()
        if not linha_sem_indent or linha_sem_indent.startswith('#'):
            return tokens, indentacao
        
        pos_original = self.pos
        linha_original = self.linha
        coluna_original = self.coluna
        
        self.pos = i
        self.linha = num_linha
        self.coluna = i + 1
        
        codigo_original = self.codigo
        self.codigo = linha
        
        while self.pos < len(linha):
            if linha[self.pos] in ' \t':
                self.pos += 1
                self.coluna += 1
                continue
            
            if linha[self.pos] == '#':
                break
            
            linha_atual = self.linha
            coluna_atual = self.coluna
            
            if linha[self.pos] in '\'"':
                delimitador = linha[self.pos]
                is_fstring = False
                if self.pos > 0 and linha[self.pos - 1] == 'f':
                    is_fstring = True
                inicio_string = self.pos
                self.avancar()
                escape = False
                while self.pos < len(linha):
                    if escape:
                        escape = False
                        self.pos += 1
                        self.coluna += 1
                        continue
                    if linha[self.pos] == '\\':
                        escape = True
                        self.pos += 1
                        self.coluna += 1
                        continue
                    if linha[self.pos] == delimitador:
                        self.pos += 1
                        self.coluna += 1
                        valor = linha[inicio_string:self.pos]
                        if is_fstring:
                            tokens.append(Token("FSTRING", valor, linha_atual, coluna_atual))
                        else:
                            tokens.append(Token("STRING", valor, linha_atual, coluna_atual))
                        break
                    self.pos += 1
                else:
                    self.codigo = codigo_original
                    self.erro("String não fechada")
                continue
            
            if linha[self.pos] in '0123456789':
                inicio_num = self.pos
                valor = self.ler_numero(linha)
                self.coluna += len(valor)
                if '.' in valor or 'e' in valor.lower():
                    tokens.append(Token("FLOAT", valor, linha_atual, coluna_atual))
                else:
                    tokens.append(Token("INT", valor, linha_atual, coluna_atual))
                continue
            
            op = self.ler_operador_linha(linha)
            if op:
                tokens.append(Token("OPERADOR", op, linha_atual, coluna_atual))
                self.coluna += len(op)
                continue
            
            ident = self.ler_identificador_linha(linha)
            if ident:
                self.coluna += len(ident)
                if ident in PALAVRAS_CHAVE:
                    tokens.append(Token("PALAVRA_CHAVE", ident, linha_atual, coluna_atual))
                elif ident in OPERADORES_LOGICOS:
                    tokens.append(Token("OPERADOR_LOGICO", ident, linha_atual, coluna_atual))
                elif ident in VALORES_ESPECIAIS:
                    tokens.append(Token("VALOR_ESPECIAL", ident, linha_atual, coluna_atual))
                elif ident in FUNCOES_BUILTIN:
                    tokens.append(Token("BUILTIN", ident, linha_atual, coluna_atual))
                else:
                    tokens.append(Token("IDENTIFICADOR", ident, linha_atual, coluna_atual))
                continue
            
            self.codigo = codigo_original
            self.erro(f"Caractere inesperado: {linha[self.pos]!r}")
        
        self.codigo = codigo_original
        self.pos = pos_original
        self.linha = linha_original
        self.coluna = coluna_original
        
        return tokens, indentacao
    
    def tokenizar(self) -> List[Token]:
        tokens_brutos = []
        linhas = self.codigo.split('\n')
        indentacoes = []
        
        for num_linha, linha in enumerate(linhas, 1):
            tokens_linha, indentacao = self.tokenizar_linha(linha, num_linha)
            if tokens_linha:
                for token in tokens_linha:
                    token.coluna = indentacao + (token.coluna - 1)
                tokens_brutos.append((tokens_linha, indentacao, num_linha))
            else:
                tokens_brutos.append(([], indentacao, num_linha))
        
        tokens_processados = []
        pilha_indentacao = [0]
        
        for i, (tokens_linha, indentacao, num_linha) in enumerate(tokens_brutos):
            if i > 0:
                tokens_processados.append(Token("NEWLINE", "\n", num_linha - 1, 1))
            
            if not tokens_linha:
                continue
            
            indentacao_atual = pilha_indentacao[-1]
            
            if indentacao > indentacao_atual:
                pilha_indentacao.append(indentacao)
                tokens_processados.append(Token("INDENT", "", num_linha, 1))
            elif indentacao < indentacao_atual:
                while len(pilha_indentacao) > 1 and indentacao < pilha_indentacao[-1]:
                    tokens_processados.append(Token("DEDENT", "", num_linha, 1))
                    pilha_indentacao.pop()
                if indentacao != pilha_indentacao[-1]:
                    self.linha = num_linha
                    self.erro(f"Indentação inconsistente")
            
            tokens_processados.extend(tokens_linha)
        
        while len(pilha_indentacao) > 1:
            tokens_processados.append(Token("DEDENT", "", len(linhas), 1))
            pilha_indentacao.pop()
        
        tokens_processados.append(Token("EOF", "", len(linhas) + 1, 1))
        return tokens_processados
