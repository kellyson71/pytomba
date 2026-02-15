from .cli import executar_codigo, translate

def executar(codigo: str):
    executar_codigo(codigo)

def executar_arquivo(caminho: str):
    with open(caminho, 'r', encoding='utf-8') as f:
        codigo = f.read()
    executar_codigo(codigo, caminho)

__all__ = ['executar', 'executar_arquivo', 'translate']
