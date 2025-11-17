# Guia de Sintaxe Pytomba

Pytomba é uma linguagem de programação baseada em Python com sintaxe em português brasileiro e toques nordestinos.

## Palavras-chave

### Controle de Fluxo

- `se` - condicional if
- `senao_se` - elif
- `senao` - else
- `para` - for
- `enquanto` - while
- `quebra` ou `para_ai` - break
- `continua` - continue
- `passa` ou `deixa_ai` - pass

### Funções e Classes

- `definir` ou `faz` - def
- `retorna` ou `devolve` - return
- `classe` - class

### Tratamento de Exceções

- `tenta` - try
- `exceto` - except
- `finalmente` - finally
- `levanta` ou `joga` - raise

### Outros

- `importa` - import
- `de` - from
- `como` - as
- `com` - with
- `afirma` ou `garante` - assert
- `global` - global
- `nao_local` - nonlocal
- `del` - del

## Operadores Lógicos

- `e` - and
- `ou` - or
- `nao` - not
- `em` - in
- `eh` ou `e` - is
- `nao_em` - not in
- `nao_eh` - is not

## Valores Especiais

- `Nada` ou `Nenhum` - None
- `Verdadeiro` ou `E` - True
- `Falso` ou `Nao` - False

## Funções Built-in

- `mostra()` ou `escreve()` - print()
- `tamanho()` - len()
- `intervalo()` - range()
- `pega()` ou `entrada()` - input()
- `texto()` - str()
- `inteiro()` - int()
- `decimal()` - float()
- `lista()` - list()
- `dicionario()` - dict()
- `conjunto()` - set()
- `tupla()` - tuple()

## Exemplos

### Função Simples

```pytomba
definir saudacao(nome):
    mostra(f"Oxe, {nome}!")
```

### Condicional

```pytomba
se idade >= 18:
    mostra("Você é maior de idade")
senao:
    mostra("Você é menor de idade")
```

### Loop

```pytomba
para i em intervalo(10):
    mostra(i)
```

### Tratamento de Exceções

```pytomba
tenta:
    resultado = a / b
exceto ZeroDivisionError:
    mostra("Não pode dividir por zero!")
```

### Classe

```pytomba
classe Pessoa:
    definir __init__(self, nome):
        self.nome = nome
```

