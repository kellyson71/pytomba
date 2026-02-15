import sys
import os
import tokenize
import io
from .translations import KEYWORDS

def translate(source_code):
    try:
        tokens = tokenize.generate_tokens(io.StringIO(source_code).readline)
        translated_tokens = []
        
        for toknum, tokval, _, _, _ in tokens:
            if toknum == tokenize.NAME and tokval in KEYWORDS:
                translated_tokens.append((toknum, KEYWORDS[tokval]))
            else:
                translated_tokens.append((toknum, tokval))
                
        return tokenize.untokenize(translated_tokens)
    except tokenize.TokenError as e:
        print(f"Erro de sintaxe no código fonte: {e}")
        sys.exit(1)

def executar_codigo(codigo, filename="<string>"):
    python_code = translate(codigo)
    exec_globals = {
        '__builtins__': __builtins__,
        '__name__': '__main__',
        '__file__': filename
    }
    try:
        exec(python_code, exec_globals)
    except Exception as e:
        print(f"Erro ao executar o programa: {e}")
        import traceback
        traceback.print_exc()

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
            
        executar_codigo(codigo, arquivo)
    except Exception as e:
        print(f"Erro ao ler o arquivo: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()
