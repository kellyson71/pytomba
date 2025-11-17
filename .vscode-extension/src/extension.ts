import * as vscode from 'vscode';
import * as path from 'path';
import { exec } from 'child_process';

export function activate(context: vscode.ExtensionContext) {
    console.log('Extensão Pytomba ativada!');
    
    const diagnosticCollection = vscode.languages.createDiagnosticCollection('pytomba');
    context.subscriptions.push(diagnosticCollection);
    
    vscode.window.showInformationMessage('Extensão Pytomba carregada com sucesso!');

    const validateDocument = (document: vscode.TextDocument) => {
        if (document.languageId !== 'pytomba') {
            return;
        }

        const diagnostics: vscode.Diagnostic[] = [];
        const text = document.getText();
        const lines = text.split('\n');

        lines.forEach((line, index) => {
            const lineNumber = index;
            const trimmedLine = line.trim();

            if (trimmedLine.startsWith('definir ') || trimmedLine.startsWith('faz ')) {
                if (!trimmedLine.includes(':')) {
                    diagnostics.push({
                        code: '',
                        message: 'Função deve terminar com ":"',
                        range: new vscode.Range(lineNumber, 0, lineNumber, line.length),
                        severity: vscode.DiagnosticSeverity.Error,
                        source: 'pytomba'
                    });
                }
            }

            if (trimmedLine.startsWith('se ') || trimmedLine.startsWith('para ') || trimmedLine.startsWith('enquanto ')) {
                if (!trimmedLine.includes(':')) {
                    diagnostics.push({
                        code: '',
                        message: 'Statement deve terminar com ":"',
                        range: new vscode.Range(lineNumber, 0, lineNumber, line.length),
                        severity: vscode.DiagnosticSeverity.Error,
                        source: 'pytomba'
                    });
                }
            }

            const palavrasChave = ['definir', 'faz', 'se', 'para', 'enquanto', 'classe'];
            palavrasChave.forEach(palavra => {
                const regex = new RegExp(`\\b${palavra}\\s+[^:]+$`);
                if (regex.test(trimmedLine) && !trimmedLine.endsWith(':')) {
                    diagnostics.push({
                        code: '',
                        message: `Esperado ":" após ${palavra}`,
                        range: new vscode.Range(lineNumber, 0, lineNumber, line.length),
                        severity: vscode.DiagnosticSeverity.Error,
                        source: 'pytomba'
                    });
                }
            });
        });

        diagnosticCollection.set(document.uri, diagnostics);
    };

    vscode.workspace.onDidOpenTextDocument(validateDocument);
    vscode.workspace.onDidChangeTextDocument(e => validateDocument(e.document));
    vscode.workspace.textDocuments.forEach(validateDocument);

    const runFileCommand = vscode.commands.registerCommand('pytomba.runFile', () => {
        const editor = vscode.window.activeTextEditor;
        if (!editor) {
            vscode.window.showErrorMessage('Nenhum arquivo aberto');
            return;
        }

        const filePath = editor.document.fileName;
        if (!filePath.endsWith('.pytomba')) {
            vscode.window.showErrorMessage('Arquivo deve ter extensão .pytomba');
            return;
        }

        const terminal = vscode.window.createTerminal('Pytomba');
        terminal.sendText(`python -m pytomba "${filePath}"`);
        terminal.show();
    });

    context.subscriptions.push(runFileCommand);

    const provider = vscode.languages.registerCompletionItemProvider('pytomba', {
        provideCompletionItems(document: vscode.TextDocument, position: vscode.Position) {
            const completions: vscode.CompletionItem[] = [];

            const palavrasChave = [
                { label: 'definir', kind: vscode.CompletionItemKind.Keyword, detail: 'Define uma função' },
                { label: 'faz', kind: vscode.CompletionItemKind.Keyword, detail: 'Define uma função' },
                { label: 'se', kind: vscode.CompletionItemKind.Keyword, detail: 'Condicional if' },
                { label: 'senao_se', kind: vscode.CompletionItemKind.Keyword, detail: 'Condicional elif' },
                { label: 'senao', kind: vscode.CompletionItemKind.Keyword, detail: 'Condicional else' },
                { label: 'para', kind: vscode.CompletionItemKind.Keyword, detail: 'Loop for' },
                { label: 'enquanto', kind: vscode.CompletionItemKind.Keyword, detail: 'Loop while' },
                { label: 'retorna', kind: vscode.CompletionItemKind.Keyword, detail: 'Retorna valor' },
                { label: 'devolve', kind: vscode.CompletionItemKind.Keyword, detail: 'Retorna valor' },
                { label: 'quebra', kind: vscode.CompletionItemKind.Keyword, detail: 'Break' },
                { label: 'continua', kind: vscode.CompletionItemKind.Keyword, detail: 'Continue' },
                { label: 'tenta', kind: vscode.CompletionItemKind.Keyword, detail: 'Try' },
                { label: 'exceto', kind: vscode.CompletionItemKind.Keyword, detail: 'Except' },
                { label: 'finalmente', kind: vscode.CompletionItemKind.Keyword, detail: 'Finally' },
                { label: 'classe', kind: vscode.CompletionItemKind.Keyword, detail: 'Define uma classe' },
                { label: 'importa', kind: vscode.CompletionItemKind.Keyword, detail: 'Import' },
                { label: 'de', kind: vscode.CompletionItemKind.Keyword, detail: 'From' },
                { label: 'como', kind: vscode.CompletionItemKind.Keyword, detail: 'As' }
            ];

            palavrasChave.forEach(item => {
                const completion = new vscode.CompletionItem(item.label, item.kind);
                completion.detail = item.detail;
                completions.push(completion);
            });

            const funcoesBuiltin = [
                { label: 'mostra', detail: 'print() - Imprime no console' },
                { label: 'escreve', detail: 'print() - Imprime no console' },
                { label: 'tamanho', detail: 'len() - Retorna tamanho' },
                { label: 'intervalo', detail: 'range() - Cria intervalo' },
                { label: 'pega', detail: 'input() - Lê entrada' },
                { label: 'entrada', detail: 'input() - Lê entrada' },
                { label: 'texto', detail: 'str() - Converte para string' },
                { label: 'inteiro', detail: 'int() - Converte para inteiro' },
                { label: 'decimal', detail: 'float() - Converte para float' },
                { label: 'lista', detail: 'list() - Cria lista' },
                { label: 'dicionario', detail: 'dict() - Cria dicionário' },
                { label: 'conjunto', detail: 'set() - Cria conjunto' },
                { label: 'tupla', detail: 'tuple() - Cria tupla' }
            ];

            funcoesBuiltin.forEach(item => {
                const completion = new vscode.CompletionItem(item.label, vscode.CompletionItemKind.Function);
                completion.detail = item.detail;
                completion.insertText = new vscode.SnippetString(`${item.label}($0)`);
                completions.push(completion);
            });

            const valoresEspeciais = [
                { label: 'Nada', detail: 'None' },
                { label: 'Nenhum', detail: 'None' },
                { label: 'Verdadeiro', detail: 'True' },
                { label: 'E', detail: 'True' },
                { label: 'Falso', detail: 'False' },
                { label: 'Nao', detail: 'False' }
            ];

            valoresEspeciais.forEach(item => {
                const completion = new vscode.CompletionItem(item.label, vscode.CompletionItemKind.Constant);
                completion.detail = item.detail;
                completions.push(completion);
            });

            return completions;
        }
    });

    context.subscriptions.push(provider);
}

export function deactivate() {}

