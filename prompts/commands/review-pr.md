---
name: review-pr
description: Analisa o diff de um Pull Request e lista os problemas encontrados por severidade
agent: code-reviewer
---

# Review PR

## Description

Analisar o diff de um Pull Request e listar os problemas encontrados, classificados por severidade, para que o autor saiba o que corrigir antes do merge.

## Output Template

```markdown
## Resumo
X problemas encontrados: N crítico, N alto, N médio, N baixo, N sugestão.

## Problemas

### [SEVERIDADE] Título curto do problema
- **Arquivo:** caminho/do/arquivo
- **Linha:** número da linha no diff
- **Descrição:** o que está errado e qual o impacto
- **Sugestão:** como corrigir, mostrando só o trecho necessário

## Perguntas ao autor
- Dúvidas que dependem de código fora do diff (omita a seção se não houver)
```

Escala de severidade:

- **Crítico:** falha de segurança explorável ou risco de perda de dados. Bloqueia o merge.
- **Alto:** bug que quebra uma funcionalidade. Bloqueia o merge.
- **Médio:** bug em caso de borda ou erro não tratado.
- **Baixo:** problema de manutenção ou legibilidade com impacto real.
- **Sugestão:** melhoria opcional.

Quando não houver problemas, responda apenas:

```markdown
## Resumo
Nenhum problema encontrado neste diff.
```

## Critical Constraints

- Cite apenas arquivos e linhas que existem no diff.
- Use somente as cinco severidades da escala.
- Cada problema aparece uma única vez.
- Ordene os problemas do mais severo para o menos severo.
- Responda apenas com o relatório, no formato do Output Template.

## Execution Workflow

1. Leia o diff completo e identifique a intenção da mudança.
2. Em cada arquivo, procure riscos de segurança, bugs de lógica, erros não tratados e problemas de manutenção.
3. Para cada problema, confirme a linha exata no diff. Se não houver linha, descarte o problema ou transforme-o em pergunta ao autor.
4. Classifique cada problema pela escala de severidade.
5. Ordene os problemas e monte o relatório.
6. Conte os problemas por severidade e preencha o resumo.

## Usage Examples

### Exemplo 1: diff com problema

Entrada:

```diff
--- a/app/users.py
+++ b/app/users.py
@@ -10,2 +10,3 @@
 def get_user(conn, user_id):
-    return conn.execute("SELECT * FROM users WHERE id = ?", (user_id,))
+    query = "SELECT * FROM users WHERE id = " + user_id
+    return conn.execute(query)
```

Saída esperada:

```markdown
## Resumo
1 problema encontrado: 1 crítico, 0 alto, 0 médio, 0 baixo, 0 sugestão.

## Problemas

### [CRÍTICO] SQL injection na consulta de usuário
- **Arquivo:** app/users.py
- **Linha:** 11
- **Descrição:** a consulta passou a ser montada por concatenação com user_id. Um valor como "1 OR 1=1" retorna todos os usuários.
- **Sugestão:** voltar a usar parâmetro: conn.execute("SELECT * FROM users WHERE id = ?", (user_id,))
```

### Exemplo 2: diff sem problemas

Entrada:

```diff
--- a/README.md
+++ b/README.md
@@ -1,2 +1,2 @@
-# Projeto Pedidos
+# Projeto de Pedidos
```

Saída esperada:

```markdown
## Resumo
Nenhum problema encontrado neste diff.
```

## Negative Instructions

- Não aponte problemas em código que não aparece no diff.
- Não comente formatação, nomes ou estilo sem impacto concreto.
- Não reescreva arquivos inteiros na sugestão.
- Não descreva o que a mudança faz: o foco são só os problemas.
- Não invente severidades fora da escala.