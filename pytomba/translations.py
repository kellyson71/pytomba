PALAVRAS_CHAVE = {
    "definir": "def",
    "faz": "def",
    "se": "if",
    "senao_se": "elif",
    "senao": "else",
    "para": "for",
    "enquanto": "while",
    "retorna": "return",
    "devolve": "return",
    "quebra": "break",
    "para_ai": "break",
    "continua": "continue",
    "passa": "pass",
    "deixa_ai": "pass",
    "importa": "import",
    "de": "from",
    "como": "as",
    "classe": "class",
    "tenta": "try",
    "exceto": "except",
    "finalmente": "finally",
    "levanta": "raise",
    "joga": "raise",
    "afirma": "assert",
    "garante": "assert",
    "com": "with",
    "lambda": "lambda",
    "funcao_rapida": "lambda",
    "produz": "yield",
    "entrega": "yield",
    "assincrono": "async",
    "espera": "await",
    "global": "global",
    "nao_local": "nonlocal",
    "del": "del",
    "se_não": "if not",
}

OPERADORES_LOGICOS = {
    "e": "and",
    "ou": "or",
    "nao": "not",
    "em": "in",
    "eh": "is",
    "e": "is",
    "nao_em": "not in",
    "nao_eh": "is not",
}

VALORES_ESPECIAIS = {
    "Nada": None,
    "Nenhum": None,
    "Verdadeiro": True,
    "E": True,
    "Falso": False,
    "Nao": False,
}

FUNCOES_BUILTIN = {
    "mostra": "print",
    "escreve": "print",
    "tamanho": "len",
    "intervalo": "range",
    "pega": "input",
    "entrada": "input",
    "texto": "str",
    "inteiro": "int",
    "decimal": "float",
    "lista": "list",
    "dicionario": "dict",
    "conjunto": "set",
    "tupla": "tuple",
    "tipo": "type",
    "abre": "open",
    "fecha": "close",
    "itera": "iter",
    "proximo": "next",
    "enumera": "enumerate",
    "zipa": "zip",
    "mapa": "map",
    "filtra": "filter",
    "maximo": "max",
    "minimo": "min",
    "absoluto": "abs",
    "arredonda": "round",
    "ordena": "sorted",
    "reverte": "reversed",
    "qualquer": "any",
    "todos": "all",
    "bool": "bool",
    "bytes": "bytes",
    "bytearray": "bytearray",
    "complexo": "complex",
    "divmod": "divmod",
    "hash": "hash",
    "id": "id",
    "isinstancia": "isinstance",
    "issubclasse": "issubclass",
    "pow": "pow",
    "repr": "repr",
    "vars": "vars",
    "dir": "dir",
    "hasattr": "hasattr",
    "getattr": "getattr",
    "setattr": "setattr",
    "delattr": "delattr",
    "super": "super",
    "property": "property",
    "staticmethod": "staticmethod",
    "classmethod": "classmethod",
}

MAPEAMENTO_REVERSO = {}
for pytomba, python in PALAVRAS_CHAVE.items():
    MAPEAMENTO_REVERSO[python] = pytomba
for pytomba, python in OPERADORES_LOGICOS.items():
    MAPEAMENTO_REVERSO[python] = pytomba
for pytomba, python in FUNCOES_BUILTIN.items():
    MAPEAMENTO_REVERSO[python] = pytomba

TODOS_MAPEAMENTOS = {
    **PALAVRAS_CHAVE,
    **OPERADORES_LOGICOS,
    **FUNCOES_BUILTIN,
}

def traduzir_para_python(token):
    return TODOS_MAPEAMENTOS.get(token, token)

def traduzir_de_python(token):
    return MAPEAMENTO_REVERSO.get(token, token)

