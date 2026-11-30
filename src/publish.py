"""Publica os comandos (já compostos com o agente) no LangSmith, com a versão como tag do commit.

Uso: python src/publish.py --versao v1
"""

import argparse
import os

from dotenv import load_dotenv
from langchain_core.prompts import ChatPromptTemplate
from langsmith import Client

from compose import compose

# Comando local -> nome do prompt no LangSmith
PROMPTS = {
    "review-pr": "pr-review",
    "describe-pr": "pr-describe",
}

# Tags controladas pelo fluxo de promoção da interface do LangSmith
RESERVED_TAGS = {"staging", "production"}


def escape_braces(text: str) -> str:
    """Escapa chaves para o template não tratá-las como variáveis."""
    return text.replace("{", "{{").replace("}", "}}")


def build_template(parts: dict) -> ChatPromptTemplate:
    """Agente vira a mensagem de system; comando + diff viram a mensagem do usuário."""
    system = escape_braces(parts["system"])
    human = escape_braces(parts["instructions"]) + "\n\n## Diff\n\n{diff}"

    return ChatPromptTemplate.from_messages([
        ("system", system),
        ("human", human),
    ])


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Publica os prompts no LangSmith")
    parser.add_argument("--versao", required=True, help="Tag da versão, por exemplo v1")
    args = parser.parse_args()

    if args.versao in RESERVED_TAGS:
        parser.error(f"'{args.versao}' é reservada; use a promoção na interface do LangSmith")

    return args


def main() -> None:
    load_dotenv()
    args = parse_args()

    if not os.getenv("LANGSMITH_API_KEY"):
        raise SystemExit("Defina LANGSMITH_API_KEY no arquivo .env")

    client = Client()

    for command_name, prompt_name in PROMPTS.items():
        parts = compose(command_name)
        template = build_template(parts)

        try:
            # Na primeira publicação, cria o prompt com a descrição do cabeçalho
            if client.get_prompt(prompt_name) is None:
                client.create_prompt(prompt_name, description=parts["description"])

            # Cria um commit novo já marcado com a versão
            url = client.create_commit(prompt_name, object=template, tags=[args.versao])
            print(f"[OK] {prompt_name} publicado como {args.versao}: {url}")
        except Exception as error:
            # Ex.: nada mudou desde o último commit, ou a tag já existe
            print(f"[ERRO] {prompt_name}: {error}")


if __name__ == "__main__":
    main()