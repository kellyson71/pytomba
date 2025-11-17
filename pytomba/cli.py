import sys
import os
from .lexer import Lexer
from .parser import Parser
from .interpreter import Interpretador

def main():
    if len(sys.argv) < 2:
        print("Uso: pytomba <arquivo.pytomba>")
        sys.exit(1)
    
    arquivo = sys.argv[1]
    
    if not os.path.exists(arquivo):
        print(f"Erro: Arquivo '{arquivo}' não encontrado.")
        sys.exit(1)
    
    if not arquivo.endswith('.pytomba'):
        print(f"Aviso: Arquivo '{arquivo}' não tem extensão .pytomba")
    
    try:
        with open(arquivo, 'r', encoding='utf-8') as f:
            codigo = f.read()
        
        lexer = Lexer(codigo)
        tokens = lexer.tokenizar()
        
        parser = Parser(tokens)
        ast = parser.parse()
        
        interpretador = Interpretador()
        interpretador.executar(ast)
    
    except FileNotFoundError:
        print(f"Erro: Arquivo '{arquivo}' não encontrado.")
        sys.exit(1)
    except SyntaxError as e:
        print(f"Erro de sintaxe: {e}")
        sys.exit(1)
    except Exception as e:
        print(f"Erro durante execução: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)

if __name__ == "__main__":
    main()

