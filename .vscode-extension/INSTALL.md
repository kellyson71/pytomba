# Como Instalar a Extensão Pytomba

## Método 1: Instalação do Pacote .vsix (Recomendado)

A extensão já está empacotada! Para instalar:

```bash
cd .vscode-extension
code --install-extension pytomba-0.1.0.vsix
```

Ou arraste o arquivo `pytomba-0.1.0.vsix` para a janela do VSCode.

## Método 2: Instalação Manual (Desenvolvimento)

1. Abra o VSCode
2. Pressione `F5` ou vá em `Run > Start Debugging`
3. Uma nova janela do VSCode abrirá com a extensão carregada
4. Abra um arquivo `.pytomba` para testar

## Método 3: Reempacotar

Se você fez alterações e quer reempacotar:

```bash
cd .vscode-extension
npm install
npm run compile
npm run package
```

Isso criará um novo arquivo `pytomba-0.1.0.vsix` na pasta.

## Funcionalidades Implementadas

✅ Syntax highlighting completo
✅ Auto-complete de palavras-chave
✅ Auto-complete de funções built-in
✅ Detecção básica de erros
✅ Comando para executar arquivos
✅ Suporte a f-strings
✅ Indentação inteligente

## Como Usar

1. Abra um arquivo `.pytomba`
2. A extensão será ativada automaticamente
3. Use `Ctrl+Space` para ver sugestões de auto-complete
4. Use `Ctrl+Shift+P` e digite "Executar Arquivo Pytomba" para executar

## Próximos Passos

Para melhorar a extensão, você pode:
- Adicionar Language Server Protocol (LSP) completo
- Integrar com o interpretador Pytomba para validação em tempo real
- Adicionar formatação automática
- Adicionar snippets de código
