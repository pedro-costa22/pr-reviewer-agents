"""Puxa um prompt do LangSmith e executa com o Gemini sobre um diff.

Uso:
  python src/run.py review exemplos/diff-sql-injection.txt
  python src/run.py describe exemplos/diff-bug-logica.txt --versao v1
"""

import argparse
import os
from pathlib import Path

from dotenv import load_dotenv
from langchain_core.output_parsers import StrOutputParser
from langchain_google_genai import ChatGoogleGenerativeAI
from langsmith import Client

# Comando no terminal -> nome do prompt no LangSmith
PROMPTS = {
    "review": "pr-review",
    "describe": "pr-describe",
}


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Executa um prompt do LangSmith sobre um diff")
    parser.add_argument("comando", choices=PROMPTS.keys(), help="review ou describe")
    parser.add_argument("arquivo", type=Path, help="Arquivo .txt com o diff")
    parser.add_argument(
        "--versao",
        default=None,
        help="Tag da versão (v1, v2, production...). Sem ela, usa o commit mais recente.",
    )
    return parser.parse_args()


def main() -> None:
    load_dotenv()
    args = parse_args()

    model_name = os.getenv("GEMINI_LLM_MODEL")
    if not model_name:
        raise SystemExit("Defina GEMINI_LLM_MODEL no arquivo .env")

    if not args.arquivo.exists():
        raise SystemExit(f"Arquivo não encontrado: {args.arquivo}")

    diff = args.arquivo.read_text(encoding="utf-8")

    # Monta o identificador: "pr-review" ou "pr-review:v1"
    prompt_name = PROMPTS[args.comando]
    identifier = f"{prompt_name}:{args.versao}" if args.versao else prompt_name

    client = Client()
    prompt = client.pull_prompt(identifier)
    llm = ChatGoogleGenerativeAI(model=model_name, temperature=0)

    chain = prompt | llm | StrOutputParser()
    resultado = chain.invoke({"diff": diff})

    print(f"Prompt: {identifier} | Modelo: {model_name}\n")
    print(resultado)


if __name__ == "__main__":
    main()