from .lexer import Lexer
from .parser import Parser
from .interpreter import Interpretador

def executar(codigo: str):
    lexer = Lexer(codigo)
    tokens = lexer.tokenizar()
    
    parser = Parser(tokens)
    ast = parser.parse()
    
    interpretador = Interpretador()
    return interpretador.executar(ast)

def executar_arquivo(caminho: str):
    with open(caminho, 'r', encoding='utf-8') as f:
        codigo = f.read()
    return executar(codigo)

__all__ = ['executar', 'executar_arquivo', 'Lexer', 'Parser', 'Interpretador']

