from typing import Any, Dict, List, Optional
from .ast_nodes import *
from .translations import traduzir_para_python, FUNCOES_BUILTIN, VALORES_ESPECIAIS
import builtins

class Escopo:
    def __init__(self, pai=None):
        self.pai = pai
        self.variaveis = {}
    
    def obter(self, nome: str) -> Any:
        if nome in self.variaveis:
            return self.variaveis[nome]
        if self.pai:
            return self.pai.obter(nome)
        raise NameError(f"Nome '{nome}' não está definido")
    
    def definir(self, nome: str, valor: Any):
        self.variaveis[nome] = valor
    
    def definir_local(self, nome: str, valor: Any):
        self.variaveis[nome] = valor

class Interpretador:
    def __init__(self):
        self.escopo_global = Escopo()
        self.escopo_atual = self.escopo_global
        self.retorno_valor = None
        self.quebrar = False
        self.continuar = False
        self.levantar_excecao = None
        self._inicializar_builtins()
    
    def _inicializar_builtins(self):
        for nome_pytomba, nome_python in FUNCOES_BUILTIN.items():
            if hasattr(builtins, nome_python):
                self.escopo_global.definir(nome_pytomba, getattr(builtins, nome_python))
        self.escopo_global.definir("mostra", print)
        self.escopo_global.definir("escreve", print)
        self.escopo_global.definir("pega", input)
        self.escopo_global.definir("entrada", input)
    
    def executar(self, no: Any) -> Any:
        if isinstance(no, Programa):
            return self.executar_programa(no)
        if isinstance(no, FuncaoDef):
            return self.executar_funcao_def(no)
        if isinstance(no, ClasseDef):
            return self.executar_classe_def(no)
        if isinstance(no, Se):
            return self.executar_se(no)
        if isinstance(no, Para):
            return self.executar_para(no)
        if isinstance(no, Enquanto):
            return self.executar_enquanto(no)
        if isinstance(no, Tenta):
            return self.executar_tenta(no)
        if isinstance(no, Retorna):
            return self.executar_retorna(no)
        if isinstance(no, Quebra):
            return self.executar_quebra()
        if isinstance(no, Continua):
            return self.executar_continua()
        if isinstance(no, Passa):
            return None
        if isinstance(no, Levanta):
            return self.executar_levanta(no)
        if isinstance(no, Afirma):
            return self.executar_afirma(no)
        if isinstance(no, Com):
            return self.executar_com(no)
        if isinstance(no, Importa):
            return self.executar_importa(no)
        if isinstance(no, DeImporta):
            return self.executar_de_importa(no)
        if isinstance(no, Atribuicao):
            return self.executar_atribuicao(no)
        if isinstance(no, Expressao):
            return self.avaliar(no.valor)
        if isinstance(no, Global):
            return self.executar_global(no)
        if isinstance(no, NaoLocal):
            return self.executar_nao_local(no)
        if isinstance(no, Del):
            return self.executar_del(no)
        return self.avaliar(no)
    
    def executar_programa(self, programa: Programa) -> Any:
        resultado = None
        for declaracao in programa.declaracoes:
            resultado = self.executar(declaracao)
            if self.levantar_excecao:
                raise self.levantar_excecao
        return resultado
    
    def executar_funcao_def(self, funcao: FuncaoDef) -> Any:
        def funcao_python(*args, **kwargs):
            escopo_anterior = self.escopo_atual
            self.escopo_atual = Escopo(self.escopo_global)
            try:
                for i, param in enumerate(funcao.parametros):
                    if isinstance(param, tuple):
                        if param[0] == "*args":
                            self.escopo_atual.definir(param[1], list(args[i:]))
                            break
                        elif param[0] == "**kwargs":
                            self.escopo_atual.definir(param[1], kwargs)
                            continue
                        else:
                            nome, default = param
                            if i < len(args):
                                self.escopo_atual.definir(nome, args[i])
                            elif default is not None:
                                self.escopo_atual.definir(nome, self.avaliar(default))
                            else:
                                self.escopo_atual.definir(nome, kwargs.get(nome))
                    else:
                        if i < len(args):
                            self.escopo_atual.definir(param, args[i])
                        else:
                            self.escopo_atual.definir(param, kwargs.get(param))
                resultado = None
                for stmt in funcao.corpo:
                    resultado = self.executar(stmt)
                    if self.retorno_valor is not None:
                        resultado = self.retorno_valor
                        self.retorno_valor = None
                        break
                    if self.quebrar or self.continuar:
                        break
                return resultado
            finally:
                self.escopo_atual = escopo_anterior
        
        self.escopo_atual.definir(funcao.nome, funcao_python)
        return funcao_python
    
    def executar_classe_def(self, classe: ClasseDef) -> Any:
        bases = []
        for base in classe.bases:
            bases.append(self.avaliar(base))
        escopo_classe = Escopo(self.escopo_global)
        escopo_anterior = self.escopo_atual
        self.escopo_atual = escopo_classe
        try:
            for stmt in classe.corpo:
                self.executar(stmt)
            atributos = escopo_classe.variaveis.copy()
            tipo_classe = type(classe.nome, tuple(bases) if bases else (object,), atributos)
            escopo_anterior.definir(classe.nome, tipo_classe)
            return tipo_classe
        finally:
            self.escopo_atual = escopo_anterior
    
    def executar_se(self, se: Se) -> Any:
        if self.avaliar(se.condicao):
            for stmt in se.corpo:
                resultado = self.executar(stmt)
                if self.retorno_valor is not None or self.quebrar or self.continuar:
                    return resultado
        elif se.senao_se:
            return self.executar_se(se.senao_se)
        else:
            for stmt in se.senao:
                resultado = self.executar(stmt)
                if self.retorno_valor is not None or self.quebrar or self.continuar:
                    return resultado
        return None
    
    def executar_para(self, para: Para) -> Any:
        iteravel = self.avaliar(para.iteravel)
        try:
            iterador = iter(iteravel)
            while True:
                try:
                    valor = next(iterador)
                    escopo_anterior = self.escopo_atual
                    self.escopo_atual = Escopo(escopo_anterior)
                    try:
                        if isinstance(para.variavel, Nome):
                            self.escopo_atual.definir(para.variavel.id, valor)
                        else:
                            self.executar_atribuicao(Atribuicao(para.variavel, Constante(valor)))
                        for stmt in para.corpo:
                            resultado = self.executar(stmt)
                            if self.quebrar:
                                self.quebrar = False
                                return resultado
                            if self.continuar:
                                self.continuar = False
                                break
                            if self.retorno_valor is not None:
                                return resultado
                    finally:
                        self.escopo_atual = escopo_anterior
                except StopIteration:
                    break
            if para.senao:
                for stmt in para.senao:
                    self.executar(stmt)
        except TypeError:
            raise TypeError(f"'{type(iteravel).__name__}' não é iterável")
        return None
    
    def executar_enquanto(self, enquanto: Enquanto) -> Any:
        while self.avaliar(enquanto.condicao):
            for stmt in enquanto.corpo:
                resultado = self.executar(stmt)
                if self.quebrar:
                    self.quebrar = False
                    return resultado
                if self.continuar:
                    self.continuar = False
                    break
                if self.retorno_valor is not None:
                    return resultado
        if enquanto.senao:
            for stmt in enquanto.senao:
                self.executar(stmt)
        return None
    
    def executar_tenta(self, tenta: Tenta) -> Any:
        try:
            for stmt in tenta.corpo:
                self.executar(stmt)
        except Exception as e:
            for exceto in tenta.exceto:
                if exceto.tipo is None:
                    if exceto.nome:
                        self.escopo_atual.definir(exceto.nome, e)
                    for stmt in exceto.corpo:
                        self.executar(stmt)
                    return None
                tipo_exceto = self.avaliar(exceto.tipo)
                if isinstance(e, tipo_exceto):
                    if exceto.nome:
                        self.escopo_atual.definir(exceto.nome, e)
                    for stmt in exceto.corpo:
                        self.executar(stmt)
                    return None
            raise
        finally:
            if tenta.finalmente:
                for stmt in tenta.finalmente:
                    self.executar(stmt)
        return None
    
    def executar_retorna(self, retorna: Retorna) -> Any:
        if retorna.valor is not None:
            self.retorno_valor = self.avaliar(retorna.valor)
        else:
            self.retorno_valor = None
        return self.retorno_valor
    
    def executar_quebra(self) -> Any:
        self.quebrar = True
        return None
    
    def executar_continua(self) -> Any:
        self.continuar = True
        return None
    
    def executar_levanta(self, levanta: Levanta) -> Any:
        if levanta.excecao:
            excecao = self.avaliar(levanta.excecao)
            raise excecao
        raise RuntimeError("Exceção não especificada")
    
    def executar_afirma(self, afirma: Afirma) -> Any:
        if not self.avaliar(afirma.condicao):
            mensagem = self.avaliar(afirma.mensagem) if afirma.mensagem else "AssertionError"
            raise AssertionError(mensagem)
        return None
    
    def executar_com(self, com: Com) -> Any:
        contexto = self.avaliar(com.contexto)
        try:
            if com.variavel:
                self.escopo_atual.definir(com.variavel.id if isinstance(com.variavel, Nome) else str(com.variavel), contexto)
            for stmt in com.corpo:
                self.executar(stmt)
        finally:
            if hasattr(contexto, '__exit__'):
                contexto.__exit__(None, None, None)
        return None
    
    def executar_importa(self, importa: Importa) -> Any:
        modulo = __import__(importa.modulo, fromlist=[''])
        if importa.como:
            self.escopo_atual.definir(importa.como, modulo)
        else:
            partes = importa.modulo.split('.')
            self.escopo_atual.definir(partes[0], modulo)
        return modulo
    
    def executar_de_importa(self, de_importa: DeImporta) -> Any:
        modulo = __import__(de_importa.modulo, fromlist=[nome for nome, _ in de_importa.nomes])
        for nome, como in de_importa.nomes:
            valor = getattr(modulo, nome)
            nome_final = como if como else nome
            self.escopo_atual.definir(nome_final, valor)
        return modulo
    
    def executar_atribuicao(self, atribuicao: Atribuicao) -> Any:
        valor = self.avaliar(atribuicao.valor)
        if isinstance(atribuicao.alvo, Nome):
            self.escopo_atual.definir(atribuicao.alvo.id, valor)
        elif isinstance(atribuicao.alvo, Subscript):
            container = self.avaliar(atribuicao.alvo.valor)
            indice = self.avaliar(atribuicao.alvo.slice)
            container[indice] = valor
        elif isinstance(atribuicao.alvo, Atributo):
            objeto = self.avaliar(atribuicao.alvo.valor)
            setattr(objeto, atribuicao.alvo.attr, valor)
        else:
            raise SyntaxError(f"Atribuição inválida: {atribuicao.alvo}")
        return valor
    
    def executar_global(self, global_stmt: Global) -> Any:
        for nome in global_stmt.nomes:
            if nome not in self.escopo_global.variaveis:
                self.escopo_global.definir(nome, None)
        return None
    
    def executar_nao_local(self, nao_local: NaoLocal) -> Any:
        return None
    
    def executar_del(self, del_stmt: Del) -> Any:
        for alvo in del_stmt.alvos:
            if isinstance(alvo, Nome):
                if alvo.id in self.escopo_atual.variaveis:
                    del self.escopo_atual.variaveis[alvo.id]
                elif self.escopo_atual.pai and alvo.id in self.escopo_atual.pai.variaveis:
                    del self.escopo_atual.pai.variaveis[alvo.id]
        return None
    
    def avaliar(self, no: Any) -> Any:
        if no is None:
            return None
        if isinstance(no, Constante):
            return no.valor
        if isinstance(no, Nome):
            nome = no.id
            from .translations import traduzir_de_python, FUNCOES_BUILTIN
            try:
                return self.escopo_atual.obter(nome)
            except NameError:
                if nome in FUNCOES_BUILTIN.values():
                    nome_pytomba = traduzir_de_python(nome)
                    try:
                        return self.escopo_atual.obter(nome_pytomba)
                    except NameError:
                        pass
                raise
        if isinstance(no, BinOp):
            esquerda = self.avaliar(no.esquerda)
            direita = self.avaliar(no.direita)
            op = no.op
            if op == "+":
                return esquerda + direita
            if op == "-":
                return esquerda - direita
            if op == "*":
                return esquerda * direita
            if op == "/":
                return esquerda / direita
            if op == "//":
                return esquerda // direita
            if op == "%":
                return esquerda % direita
            if op == "**":
                return esquerda ** direita
            if op == "&":
                return esquerda & direita
            if op == "|":
                return esquerda | direita
            if op == "^":
                return esquerda ^ direita
            if op == "<<":
                return esquerda << direita
            if op == ">>":
                return esquerda >> direita
            if op == "and":
                return esquerda and direita
            if op == "or":
                return esquerda or direita
            raise ValueError(f"Operador binário desconhecido: {op}")
        if isinstance(no, UnaryOp):
            operando = self.avaliar(no.operando)
            if no.op == "+":
                return +operando
            if no.op == "-":
                return -operando
            if no.op == "~":
                return ~operando
            if no.op == "not":
                return not operando
            raise ValueError(f"Operador unário desconhecido: {no.op}")
        if isinstance(no, Comparacao):
            esquerda = self.avaliar(no.esquerda)
            for i, op in enumerate(no.ops):
                direita = self.avaliar(no.comparadores[i])
                if op == "<":
                    if not (esquerda < direita):
                        return False
                elif op == ">":
                    if not (esquerda > direita):
                        return False
                elif op == "<=":
                    if not (esquerda <= direita):
                        return False
                elif op == ">=":
                    if not (esquerda >= direita):
                        return False
                elif op == "==":
                    if not (esquerda == direita):
                        return False
                elif op == "!=":
                    if not (esquerda != direita):
                        return False
                elif op == "is":
                    if not (esquerda is direita):
                        return False
                elif op == "is not":
                    if not (esquerda is not direita):
                        return False
                elif op == "in":
                    if not (esquerda in direita):
                        return False
                elif op == "not in":
                    if not (esquerda not in direita):
                        return False
                else:
                    raise ValueError(f"Operador de comparação desconhecido: {op}")
                esquerda = direita
            return True
        if isinstance(no, Chamada):
            funcao = self.avaliar(no.funcao)
            argumentos = [self.avaliar(arg) for arg in no.argumentos]
            kwargs = {}
            if isinstance(no.kwargs, dict):
                kwargs = {k: self.avaliar(v) for k, v in no.kwargs.items()}
            return funcao(*argumentos, **kwargs)
        if isinstance(no, Lista):
            return [self.avaliar(elem) for elem in no.elementos]
        if isinstance(no, Tupla):
            return tuple(self.avaliar(elem) for elem in no.elementos)
        if isinstance(no, Dicionario):
            chaves = [self.avaliar(k) for k in no.chaves]
            valores = [self.avaliar(v) for v in no.valores]
            return dict(zip(chaves, valores))
        if isinstance(no, Conjunto):
            return {self.avaliar(elem) for elem in no.elementos}
        if isinstance(no, Subscript):
            valor = self.avaliar(no.valor)
            indice = self.avaliar(no.slice)
            return valor[indice]
        if isinstance(no, Atributo):
            valor = self.avaliar(no.valor)
            return getattr(valor, no.attr)
        if isinstance(no, Lambda):
            def lambda_func(*args, **kwargs):
                escopo_anterior = self.escopo_atual
                self.escopo_atual = Escopo(escopo_anterior)
                try:
                    for i, param in enumerate(no.parametros):
                        if i < len(args):
                            self.escopo_atual.definir(param, args[i])
                        else:
                            self.escopo_atual.definir(param, kwargs.get(param))
                    return self.avaliar(no.corpo)
                finally:
                    self.escopo_atual = escopo_anterior
            return lambda_func
        if isinstance(no, SeExpressao):
            if self.avaliar(no.condicao):
                return self.avaliar(no.corpo)
            return self.avaliar(no.senao)
        if isinstance(no, ListaComp):
            resultado = []
            for gerador in no.geradores:
                iteravel = self.avaliar(gerador.iteravel)
                for item in iteravel:
                    escopo_anterior = self.escopo_atual
                    self.escopo_atual = Escopo(escopo_anterior)
                    try:
                        if isinstance(gerador.alvo, Nome):
                            self.escopo_atual.definir(gerador.alvo.id, item)
                        else:
                            self.executar_atribuicao(Atribuicao(gerador.alvo, Constante(item)))
                        condicoes_ok = True
                        for cond in gerador.condicoes:
                            if not self.avaliar(cond):
                                condicoes_ok = False
                                break
                        if condicoes_ok:
                            resultado.append(self.avaliar(no.elemento))
                    finally:
                        self.escopo_atual = escopo_anterior
            return resultado
        if isinstance(no, FormatoString):
            import re
            valor = no.valor
            if no.expressoes:
                padrao = r'\{([^}]+)\}'
                def substituir(match):
                    if no.expressoes:
                        expr = no.expressoes.pop(0)
                        resultado = self.avaliar(expr)
                        return str(resultado)
                    return match.group(0)
                valor = re.sub(padrao, substituir, valor)
            else:
                padrao = r'\{([^}]+)\}'
                def substituir(match):
                    nome_var = match.group(1).strip()
                    try:
                        valor_var = self.escopo_atual.obter(nome_var)
                        return str(valor_var)
                    except:
                        return match.group(0)
                valor = re.sub(padrao, substituir, valor)
            return valor
        raise TypeError(f"Tipo de nó não suportado para avaliação: {type(no)}")

