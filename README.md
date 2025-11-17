# Pytomba

<div align="center">
  <img src="assets/logo.png" alt="Pytomba Logo" width="200"/>
  
  **Linguagem de programação em português brasileiro baseada em Python**
  
  [![Python](https://img.shields.io/badge/Python-3.8+-blue.svg)](https://www.python.org/)
  [![License](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)
</div>

## Sobre

Pytomba é uma linguagem de programação que oferece toda a potência do Python com sintaxe em português brasileiro. Projetada para ser intuitiva e acessível, mantém compatibilidade com os conceitos e estruturas do Python enquanto oferece uma experiência de programação natural em português.

## Características

- ✅ **Sintaxe completa em português** - Todos os comandos e palavras-chave traduzidos
- ✅ **Compatível com Python** - Suporta todos os recursos principais (funções, classes, exceções, etc.)
- ✅ **Interpretador próprio** - Execução direta de código Pytomba
- ✅ **Biblioteca Python** - Pode ser importada e usada em projetos Python
- ✅ **Extensão VSCode/Cursor** - Suporte completo com syntax highlighting e auto-complete

## Instalação

```bash
pip install -e .
```

## Uso Rápido

### Demonstração

![Exemplo de execução do Pytomba](docs/images/print1.png)

![Outro exemplo de execução](docs/images/print2.png)

### Executar arquivo

Execute arquivos `.pytomba` usando o módulo Python:

```bash
python -m pytomba examples/ola_mundo.pytomba
```

**Importante:** Use `python -m pytomba` (não apenas `python -m`). O formato correto é:
```bash
python -m pytomba <caminho_do_arquivo.pytomba>
```

Exemplos:
```bash
python -m pytomba examples/funcoes.pytomba
python -m pytomba examples/loops.pytomba
python -m pytomba meu_arquivo.pytomba
```

### Como biblioteca

```python
import pytomba

codigo = """
definir saudacao(nome):
    mostra(f"Olá, {nome}!")
    retorna nome.upper()
"""

resultado = pytomba.executar(codigo)
```

## Sintaxe

Pytomba traduz os comandos Python para português:

| Python | Pytomba |
|--------|---------|
| `def` | `definir` |
| `if/elif/else` | `se/senao_se/senao` |
| `for` | `para` |
| `while` | `enquanto` |
| `print` | `mostra` |
| `return` | `retorna` |
| `class` | `classe` |
| `try/except` | `tenta/exceto` |
| `import` | `importa` |
| `True/False/None` | `Verdadeiro/Falso/Nada` |

### Exemplo

```pytomba
definir calcular_fatorial(n):
    se n <= 1:
        retorna 1
    senao:
        retorna n * calcular_fatorial(n - 1)

para i em intervalo(1, 6):
    resultado = calcular_fatorial(i)
    mostra(f"Fatorial de {i} é {resultado}")
```

## Exemplos

A pasta `examples/` contém diversos exemplos:

- `ola_mundo.pytomba` - Introdução básica
- `funcoes.pytomba` - Definição e uso de funções
- `loops.pytomba` - Estruturas de repetição
- `condicionais.pytomba` - Estruturas condicionais
- `classes.pytomba` - Programação orientada a objetos
- `excecoes.pytomba` - Tratamento de erros
- `estruturas_dados.pytomba` - Listas, dicionários, conjuntos

## Extensão VSCode/Cursor

A extensão oferece:

- Syntax highlighting completo
- Auto-complete inteligente
- Detecção de erros em tempo real
- Indentação automática
- Comando para executar arquivos

**Instalação:**

```bash
cursor --install-extension .vscode-extension/pytomba-0.1.0.vsix
```

Após instalar, recarregue o editor (`Ctrl+Shift+P` → "Reload Window").

## Documentação

- [Guia de Sintaxe](docs/GUIA_SINTAXE.md) - Referência completa da sintaxe
- [Exemplos](examples/) - Códigos de exemplo

## Estrutura do Projeto

```
pytomba/
├── pytomba/          # Código fonte do interpretador
│   ├── lexer.py     # Tokenização
│   ├── parser.py    # Análise sintática
│   └── interpreter.py # Execução
├── examples/        # Exemplos de código
├── docs/            # Documentação
├── .vscode-extension/ # Extensão para editores
└── assets/          # Recursos (logo, etc.)
```

## Desenvolvimento

```bash
# Clonar repositório
git clone https://github.com/pytomba/pytomba.git
cd pytomba

# Instalar em modo desenvolvimento
pip install -e .

# Executar exemplo
python -m pytomba examples/ola_mundo.pytomba
```

## Contribuindo

Contribuições são bem-vindas! Por favor:

1. Faça um fork do projeto
2. Crie uma branch para sua feature (`git checkout -b feature/AmazingFeature`)
3. Commit suas mudanças (`git commit -m 'Add some AmazingFeature'`)
4. Push para a branch (`git push origin feature/AmazingFeature`)
5. Abra um Pull Request

## Licença

Este projeto está sob a licença MIT. Veja o arquivo `LICENSE` para mais detalhes.

## Status

🚧 **Em desenvolvimento ativo** - A linguagem está funcional para a maioria dos casos de uso, com melhorias contínuas sendo adicionadas.

---

<div align="center">
  Feito com ❤️ para a comunidade brasileira de desenvolvedores
</div>
