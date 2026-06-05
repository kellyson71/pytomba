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
            if (trimmedLine.length === 0 || trimmedLine.startsWith('#')) return;

            const blocosControle = ['defina', 'se', 'senaose', 'senao', 'para', 'enquanto', 'classe'];
            
            blocosControle.forEach(palavra => {
                const regex = new RegExp(`^${palavra}\\b`);
                if (regex.test(trimmedLine) && !trimmedLine.endsWith(':')) {
                    diagnostics.push({
                        code: '',
                        message: `Erro de sintaxe: O bloco "${palavra}" deve terminar com ":"`,
                        range: new vscode.Range(lineNumber, 0, lineNumber, line.length),
                        severity: vscode.DiagnosticSeverity.Error,
                        source: 'pytomba'
                    });
                }
            });
            
            if (trimmedLine.startsWith('imprima ') && (!trimmedLine.includes('(') || !trimmedLine.includes(')'))) {
                diagnostics.push({
                    code: '',
                    message: "A função 'imprima' requer parênteses: imprima()",
                    range: new vscode.Range(lineNumber, 0, lineNumber, line.length),
                    severity: vscode.DiagnosticSeverity.Error,
                    source: 'pytomba'
                });
            }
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
        terminal.sendText(`pytomba "${filePath}"`);
        terminal.show();
    });

    context.subscriptions.push(runFileCommand);

    const provider = vscode.languages.registerCompletionItemProvider('pytomba', {
        provideCompletionItems(document: vscode.TextDocument, position: vscode.Position) {
            const completions: vscode.CompletionItem[] = [];

            const palavrasChave = [
                { label: 'defina', kind: vscode.CompletionItemKind.Keyword, detail: 'Define uma função' },
                { label: 'se', kind: vscode.CompletionItemKind.Keyword, detail: 'Condicional if' },
                { label: 'senaose', kind: vscode.CompletionItemKind.Keyword, detail: 'Condicional elif' },
                { label: 'senao', kind: vscode.CompletionItemKind.Keyword, detail: 'Condicional else' },
                { label: 'para', kind: vscode.CompletionItemKind.Keyword, detail: 'Loop for' },
                { label: 'em', kind: vscode.CompletionItemKind.Keyword, detail: 'In' },
                { label: 'enquanto', kind: vscode.CompletionItemKind.Keyword, detail: 'Loop while' },
                { label: 'retorne', kind: vscode.CompletionItemKind.Keyword, detail: 'Retorna valor' },
                { label: 'pare', kind: vscode.CompletionItemKind.Keyword, detail: 'Break' },
                { label: 'continue', kind: vscode.CompletionItemKind.Keyword, detail: 'Continue' },
                { label: 'tente', kind: vscode.CompletionItemKind.Keyword, detail: 'Try' },
                { label: 'pegue', kind: vscode.CompletionItemKind.Keyword, detail: 'Except' },
                { label: 'finalmente', kind: vscode.CompletionItemKind.Keyword, detail: 'Finally' },
                { label: 'classe', kind: vscode.CompletionItemKind.Keyword, detail: 'Define uma classe' },
                { label: 'importe', kind: vscode.CompletionItemKind.Keyword, detail: 'Import' },
                { label: 'de', kind: vscode.CompletionItemKind.Keyword, detail: 'From' },
                { label: 'como', kind: vscode.CompletionItemKind.Keyword, detail: 'As' }
            ];

            palavrasChave.forEach(item => {
                const completion = new vscode.CompletionItem(item.label, item.kind);
                completion.detail = item.detail;
                completions.push(completion);
            });

            const funcoesBuiltin = [
                { label: 'imprima', detail: 'print() - Imprime no console' },
                { label: 'tamanho', detail: 'len() - Retorna tamanho' },
                { label: 'intervalo', detail: 'range() - Cria intervalo' },
                { label: 'texto', detail: 'str() - Converte para string' },
                { label: 'inteiro', detail: 'int() - Converte para inteiro' },
                { label: 'flutuante', detail: 'float() - Converte para float' },
                { label: 'booleano', detail: 'bool() - Converte para booleano' },
                { label: 'lista', detail: 'list() - Cria lista' },
                { label: 'dicionario', detail: 'dict() - Cria dicionário' },
                { label: 'conjunto', detail: 'set() - Cria conjunto' },
                { label: 'abrir', detail: 'open() - Abre arquivo' },
                { label: 'leia', detail: 'read() - Lê do arquivo' },
                { label: 'escreva', detail: 'write() - Escreve no arquivo' }
            ];

            funcoesBuiltin.forEach(item => {
                const completion = new vscode.CompletionItem(item.label, vscode.CompletionItemKind.Function);
                completion.detail = item.detail;
                completion.insertText = new vscode.SnippetString(`${item.label}($0)`);
                completions.push(completion);
            });

            const valoresEspeciais = [
                { label: 'nulo', detail: 'None' },
                { label: 'verdadeiro', detail: 'True' },
                { label: 'falso', detail: 'False' }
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
