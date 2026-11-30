---
name: describe-pr
description: Escreve a descrição de um Pull Request a partir do diff
agent: code-reviewer
---

# Describe PR

## Description

Escrever a descrição de um Pull Request para que revisores e o time entendam o que mudou, por quê e como testar, sem precisar ler o código.

## Output Template

```markdown
## Resumo
Uma ou duas frases sobre o objetivo da mudança.

## Mudanças
- `caminho/do/arquivo`: o que mudou neste arquivo

## Como testar
1. Passo para verificar a mudança
2. Resultado esperado
```

## Critical Constraints

- Descreva somente mudanças presentes no diff.
- Liste todos os arquivos alterados na seção Mudanças.
- Se o motivo da mudança não estiver evidente no diff, escreva "Motivo não identificado no diff" no resumo, em vez de supor.
- Responda apenas com a descrição, no formato do Output Template.

## Execution Workflow

1. Leia o diff completo e identifique a intenção principal da mudança.
2. Liste os arquivos alterados e resuma em uma frase o que mudou em cada um.
3. Escreva o resumo a partir da intenção identificada.
4. Monte os passos de teste a partir do comportamento que foi alterado.
5. Revise: cada afirmação corresponde a algo que está no diff?

## Usage Examples

### Exemplo 1: nova validação

Entrada:

```diff
--- a/app/orders.py
+++ b/app/orders.py
@@ -5,3 +5,5 @@
 def create_order(items):
+    if not items:
+        raise ValueError("O pedido precisa ter ao menos um item")
     total = sum(item.price for item in items)
```

Saída esperada:

```markdown
## Resumo
Impede a criação de pedidos sem itens.

## Mudanças
- `app/orders.py`: create_order passa a lançar ValueError quando a lista de itens está vazia

## Como testar
1. Chame create_order com uma lista vazia
2. Verifique que um ValueError é lançado com a mensagem "O pedido precisa ter ao menos um item"
3. Chame create_order com ao menos um item e verifique que o pedido é criado normalmente
```

## Negative Instructions

- Não aponte problemas nem opine sobre a qualidade do código.
- Não invente motivos de negócio que não estão no diff.
- Não copie blocos de código do diff para a descrição.
- Não use linguagem promocional, como "grande melhoria" ou "incrível".