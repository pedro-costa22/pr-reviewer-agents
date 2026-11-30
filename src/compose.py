"""Monta um prompt juntando um agente (Role Specification) e um comando (Workflow Specification)."""

import sys
from pathlib import Path

import frontmatter

# Pasta prompts/ na raiz do projeto, independente de onde o script é executado
PROMPTS_DIR = Path(__file__).resolve().parent.parent / "prompts"


def load_markdown(path: Path) -> frontmatter.Post:
    """Lê um arquivo .md separando o cabeçalho (metadata) do conteúdo."""
    if not path.exists():
        raise FileNotFoundError(f"Arquivo não encontrado: {path}")
    return frontmatter.load(path)


def compose(command_name: str) -> dict:
    """Carrega o comando, descobre o agente pelo cabeçalho e devolve as partes do prompt."""
    command = load_markdown(PROMPTS_DIR / "commands" / f"{command_name}.md")

    agent_name = command.get("agent")
    if not agent_name:
        raise ValueError(f"O comando '{command_name}' não declara 'agent' no cabeçalho")

    agent = load_markdown(PROMPTS_DIR / "agents" / f"{agent_name}.md")

    return {
        "name": command.get("name", command_name),
        "description": command.get("description", ""),
        "agent": agent_name,
        "system": agent.content.strip(),        # Role Specification, sem o cabeçalho
        "instructions": command.content.strip(),  # Workflow Specification, sem o cabeçalho
    }


if __name__ == "__main__":
    # Teste rápido: python src/compose.py review-pr
    nome = sys.argv[1] if len(sys.argv) > 1 else "review-pr"
    prompt = compose(nome)

    print(f"Comando: {prompt['name']} (agente: {prompt['agent']})")
    print(f"Descrição: {prompt['description']}\n")
    print("===== SYSTEM =====")
    print(prompt["system"])
    print("\n===== INSTRUCTIONS =====")
    print(prompt["instructions"])