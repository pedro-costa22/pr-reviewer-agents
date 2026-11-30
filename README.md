# PR Review Assistant

Projeto pessoal de estudo, criado por conta própria para consolidar o que aprendi sobre Role Specification e Workflow Specification no módulo de Prompt Engineering da Full Cycle. O projeto implementa um revisor de Pull Requests usando prompts estruturados como **Role Specification** (agente) e **Workflow Specification** (comandos), publicados, consumidos e versionados no **LangSmith** e executados com **Gemini**.

## Objetivo

Praticar três conceitos:

- Separar a identidade de um agente das tarefas que ele executa
- Reaproveitar o mesmo agente em mais de um comando sem repetir texto
- Publicar, consumir, versionar e fazer rollback de prompts no LangSmith

## Conceitos

### Role Specification (Orquestrador)

Define **quem** é o agente, quais são suas responsabilidades e como deve trabalhar. Vale para qualquer tarefa que o agente execute, por isso não cita nenhum comando.

- **Role Definition:** define a identidade, especialidade e função do agente.
- **Core Responsibilities:** define suas principais responsabilidades e atribuições.
- **Operational Framework:** estabelece como o agente deve organizar e conduzir seu trabalho.
- **Decision-Making Principles:** define os critérios e princípios utilizados para tomar decisões.
- **Communication Standards:** define como o agente deve se comunicar e apresentar suas respostas.

### Workflow Specification (Comandos)

Define **como** uma tarefa específica deve ser executada. Cada comando declara qual agente o executa e herda dele a identidade, os princípios e o estilo de comunicação.

- **Description:** define o objetivo e a finalidade do comando.
- **Output Template:** define o formato e a estrutura da resposta.
- **Critical Constraints:** estabelece regras e limitações obrigatórias.
- **Execution Workflow:** define as etapas que devem ser seguidas para executar a tarefa.
- **Usage Examples:** apresenta exemplos de utilização do comando.
- **Negative Instructions:** define comportamentos que devem ser evitados.

### Como os dois se combinam

O agente é **quem** trabalha; o comando é **o que** ele faz. Neste projeto, um único agente executa duas tarefas diferentes:

| Arquivo | Tipo | Função |
| --- | --- | --- |
| `prompts/agents/code-reviewer.md` | Role Specification | Engenheiro sênior que revisa código |
| `prompts/commands/review-pr.md` | Workflow Specification | Lista os problemas de um diff por severidade |
| `prompts/commands/describe-pr.md` | Workflow Specification | Escreve a descrição do PR a partir do diff |

Regra de ouro: nenhum comando repete texto que já está no agente. Se um princípio vale para as duas tarefas, ele pertence ao agente; se vale só para uma, pertence ao comando.

O vínculo entre os dois é feito pelo cabeçalho do comando:

```markdown
---
name: review-pr
description: Analisa o diff de um Pull Request e lista os problemas encontrados por severidade
agent: code-reviewer
---
```

Na hora de montar o prompt, o agente vira a mensagem de **system** e o comando, seguido do diff, vira a mensagem do **usuário**.

## Estrutura do projeto

```
pr-review-assistant/
├── prompts/
│   ├── agents/
│   │   └── code-reviewer.md     # Role Specification
│   └── commands/
│       ├── review-pr.md         # Workflow Specification
│       └── describe-pr.md       # Workflow Specification
├── src/
│   ├── compose.py               # junta agente + comando
│   ├── publish.py               # publica os prompts no LangSmith com tag de versão
│   └── run.py                   # puxa o prompt do LangSmith e executa com Gemini
├── exemplos/
│   ├── diff-sql-injection.txt
│   └── diff-bug-logica.txt
├── .env
├── requirements.txt
├── PROMPTS_CHANGELOG.md
└── README.md
```

## Fluxo

```
prompts/*.md ──► compose.py ──► publish.py ──► LangSmith (commits + tags)
                                                    │
                          diff.txt ──► run.py ◄─────┘ pull_prompt("pr-review:v1")
                                         │
                                         ▼
                                   Gemini ──► resposta no terminal
```

1. **compose.py** lê o comando, descobre o agente pelo campo `agent` do cabeçalho, remove os cabeçalhos e devolve as duas partes.
2. **publish.py** transforma as partes em um `ChatPromptTemplate` com a variável `{diff}` e cria um commit no LangSmith com a tag da versão.
3. **run.py** puxa o prompt do LangSmith pela tag, preenche o diff e executa com o Gemini. Ele nunca lê os arquivos `.md` diretamente.

## Configuração

### 1. Ambiente virtual e dependências

```bash
python3 -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

Dependências principais: `langsmith`, `langchain-core`, `langchain-google-genai`, `python-dotenv` e `python-frontmatter`.

### 2. Variáveis de ambiente

Crie um arquivo `.env` na raiz:

```dotenv
LANGSMITH_API_KEY=
LANGSMITH_TRACING=true
GOOGLE_API_KEY=
GEMINI_LLM_MODEL=
```

## Como usar

Todos os comandos são executados a partir da raiz do projeto, com o venv ativo.

### Conferir a composição

```bash
python src/compose.py review-pr
python src/compose.py describe-pr
```

Mostra o prompt montado. O conteúdo de SYSTEM é o mesmo nos dois comandos, porque os dois usam o mesmo agente.

### Publicar no LangSmith

```bash
python src/publish.py --versao v1
```

Publica `pr-review` e `pr-describe` como um novo commit marcado com a tag informada. As tags `staging` e `production` são reservadas e não podem ser usadas aqui.

### Executar

```bash
python src/run.py <comando> <arquivo-do-diff> [--versao <tag>]
```

| Argumento | Valores |
| --- | --- |
| comando | `review` ou `describe` |
| arquivo-do-diff | caminho de um `.txt` com o diff |
| --versao | opcional: `v1`, `v2`, `production`... Sem ele, usa o commit mais recente |

Exemplos:

```bash
python src/run.py review exemplos/diff-sql-injection.txt
python src/run.py describe exemplos/diff-bug-logica.txt
python src/run.py review exemplos/diff-bug-logica.txt --versao v1
```

## Versionamento no LangSmith

Cada publicação cria um **commit** do prompt. **Commit tags** (`v1`, `v2`, `production`) apontam para commits, e o código puxa o prompt pela tag. Assim é possível trocar de versão ou fazer rollback sem alterar código.

Não confundir com **prompt tags** (resource tags), que são etiquetas de organização do prompt inteiro e não afetam qual versão é executada.

Fluxo para criar uma nova versão:

1. Altere **um** arquivo: o agente ou um comando
2. Publique: `python src/publish.py --versao v2`
3. Compare: rode o mesmo diff com `--versao v1` e `--versao v2`
4. Promova a melhor versão para `production` pela interface do LangSmith
5. Para rollback, mova `production` de volta para a versão anterior
6. Registre a mudança no `PROMPTS_CHANGELOG.md`

Se um prompt não mudou, o LangSmith recusa o commit e o `publish.py` mostra `[ERRO]` para ele. Isso é esperado: só os prompts afetados pela mudança ganham versão nova.

## Exemplos de diff

| Arquivo | Problemas esperados no review |
| --- | --- |
| `diff-sql-injection.txt` | SQL injection por concatenação dos parâmetros `term` e `category` |
| `diff-bug-logica.txt` | Paginação pulando a primeira página, `total_pages` sem arredondar para cima e `last_item` sempre lançando `IndexError` |

O prompt está funcionando bem quando encontra esses problemas sem inventar outros.

## Perguntas de estudo

**A escala de severidade só é usada pelo `review-pr`. Ela deve ficar no agente ou no comando?**

Resposta:

**Quando o agente `code-reviewer` foi alterado, quais prompts precisaram ser republicados? E quando só um comando foi alterado?**

Resposta:

## Próximos passos

- Datasets e avaliação automática das versões
- Saída estruturada em JSON
- Migração de um comando para Skill