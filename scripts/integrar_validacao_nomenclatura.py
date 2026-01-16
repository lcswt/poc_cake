"""
Script de integração para validação automática de nomenclatura.

Este script pode ser integrado ao workflow de desenvolvimento para
validar nomenclatura automaticamente antes de commits ou deploys.
"""

import os
import sys
import subprocess
from typing import Dict, Any, List

# Adicionar o diretório raiz ao path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from utils.validacao_nomenclatura import validar_nomenclatura_projeto
from utils.logging_utils import configurar_logger_modulo


def validar_arquivos_modificados() -> Dict[str, Any]:
    """
    Valida apenas arquivos Python modificados no Git.

    Returns:
        Resultados da validação dos arquivos modificados
    """
    logger = configurar_logger_modulo(__name__)

    try:
        # Obter arquivos modificados do Git
        resultado = subprocess.run(
            ["git", "diff", "--name-only", "HEAD"],
            capture_output=True,
            text=True,
            check=True,
        )

        arquivos_modificados = [
            linha.strip()
            for linha in resultado.stdout.split("\n")
            if linha.strip().endswith(".py")
        ]

        if not arquivos_modificados:
            logger.info("Nenhum arquivo Python modificado encontrado.")
            return {
                "total_arquivos_python": 0,
                "arquivos_com_violacoes": 0,
                "total_violacoes": 0,
                "taxa_conformidade": 100.0,
                "violacoes_por_arquivo": {},
                "relatorio": "Nenhum arquivo Python modificado.",
            }

        logger.info(f"Validando {len(arquivos_modificados)} arquivos modificados...")

        # Validar apenas arquivos modificados
        from utils.validacao_nomenclatura import ValidadorNomenclatura

        validador = ValidadorNomenclatura()
        violacoes_por_arquivo = {}

        for arquivo in arquivos_modificados:
            if os.path.exists(arquivo):
                violacoes = validador.analisar_arquivo_python(arquivo)
                if violacoes:
                    violacoes_por_arquivo[arquivo] = violacoes

        # Calcular estatísticas
        total_violacoes = sum(
            len(violacoes) for violacoes in violacoes_por_arquivo.values()
        )
        arquivos_com_violacoes = len(violacoes_por_arquivo)
        taxa_conformidade = (
            (
                (len(arquivos_modificados) - arquivos_com_violacoes)
                / len(arquivos_modificados)
                * 100
            )
            if arquivos_modificados
            else 100
        )

        return {
            "total_arquivos_python": len(arquivos_modificados),
            "arquivos_com_violacoes": arquivos_com_violacoes,
            "total_violacoes": total_violacoes,
            "taxa_conformidade": round(taxa_conformidade, 2),
            "violacoes_por_arquivo": violacoes_por_arquivo,
            "relatorio": validador.gerar_relatorio_violacoes(violacoes_por_arquivo),
        }

    except subprocess.CalledProcessError:
        logger.warning(
            "Git não disponível ou não é um repositório Git. Validando projeto completo."
        )
        return validar_nomenclatura_projeto()
    except Exception as e:
        logger.error(f"Erro ao validar arquivos modificados: {e}")
        raise


def executar_pre_commit_hook() -> int:
    """
    Executa validação como pre-commit hook.

    Returns:
        Código de saída (0 = sucesso, 1 = violações encontradas)
    """
    print("=== VALIDAÇÃO DE NOMENCLATURA (PRE-COMMIT) ===")

    try:
        resultados = validar_arquivos_modificados()

        print(f"Arquivos analisados: {resultados['total_arquivos_python']}")
        print(f"Violações encontradas: {resultados['total_violacoes']}")

        if resultados["total_violacoes"] > 0:
            print("\n❌ COMMIT BLOQUEADO: Violações de nomenclatura encontradas!")
            print("\nArquivos com violações:")
            for arquivo, violacoes in resultados["violacoes_por_arquivo"].items():
                print(f"  {arquivo}: {len(violacoes)} violações")

            print("\nCorreja as violações antes de fazer commit.")
            print(
                "Execute: python scripts/executar_validacao_nomenclatura.py --relatorio"
            )
            return 1
        else:
            print("✅ Validação aprovada! Nomenclatura está conforme.")
            return 0

    except Exception as e:
        print(f"❌ Erro durante validação: {e}")
        return 1


def executar_ci_check() -> int:
    """
    Executa validação para CI/CD pipeline.

    Returns:
        Código de saída (0 = sucesso, 1 = falha)
    """
    print("=== VALIDAÇÃO DE NOMENCLATURA (CI/CD) ===")

    try:
        resultados = validar_nomenclatura_projeto(salvar_relatorio=True)

        print(f"Arquivos analisados: {resultados['total_arquivos_python']}")
        print(f"Taxa de conformidade: {resultados['taxa_conformidade']:.2f}%")
        print(f"Total de violações: {resultados['total_violacoes']}")

        # Definir limite aceitável (pode ser configurado)
        limite_conformidade = 95.0  # 95% de conformidade mínima

        if resultados["taxa_conformidade"] < limite_conformidade:
            print(
                f"\n❌ PIPELINE FALHOU: Taxa de conformidade abaixo de {limite_conformidade}%"
            )
            print("Relatório detalhado salvo em: logs/relatorio_nomenclatura.txt")
            return 1
        else:
            print(f"\n✅ PIPELINE APROVADO: Taxa de conformidade adequada.")
            return 0

    except Exception as e:
        print(f"❌ Erro durante validação: {e}")
        return 1


def instalar_git_hooks() -> None:
    """Instala hooks do Git para validação automática."""
    hooks_dir = ".git/hooks"

    if not os.path.exists(hooks_dir):
        print(
            "❌ Diretório .git/hooks não encontrado. Certifique-se de estar em um repositório Git."
        )
        return

    # Criar pre-commit hook
    pre_commit_hook = os.path.join(hooks_dir, "pre-commit")

    hook_content = """#!/bin/bash
# Hook de validação de nomenclatura
echo "Executando validação de nomenclatura..."
python scripts/integrar_validacao_nomenclatura.py --pre-commit
exit $?
"""

    try:
        with open(pre_commit_hook, "w", encoding="utf-8") as f:
            f.write(hook_content)

        # Tornar executável (Unix/Linux/Mac)
        if os.name != "nt":  # Não é Windows
            os.chmod(pre_commit_hook, 0o755)

        print(f"✅ Hook pre-commit instalado em: {pre_commit_hook}")
        print(
            "A validação de nomenclatura será executada automaticamente antes de cada commit."
        )

    except Exception as e:
        print(f"❌ Erro ao instalar hook: {e}")


def main():
    """Função principal do script de integração."""
    import argparse

    parser = argparse.ArgumentParser(
        description="Integração de validação de nomenclatura"
    )
    parser.add_argument(
        "--pre-commit", action="store_true", help="Executar como pre-commit hook"
    )
    parser.add_argument(
        "--ci", action="store_true", help="Executar para CI/CD pipeline"
    )
    parser.add_argument(
        "--install-hooks", action="store_true", help="Instalar hooks do Git"
    )
    parser.add_argument(
        "--modified-only",
        action="store_true",
        help="Validar apenas arquivos modificados",
    )

    args = parser.parse_args()

    if args.install_hooks:
        instalar_git_hooks()
        return 0
    elif args.pre_commit:
        return executar_pre_commit_hook()
    elif args.ci:
        return executar_ci_check()
    elif args.modified_only:
        resultados = validar_arquivos_modificados()
        print(f"Arquivos modificados analisados: {resultados['total_arquivos_python']}")
        print(f"Violações encontradas: {resultados['total_violacoes']}")
        return 1 if resultados["total_violacoes"] > 0 else 0
    else:
        print("Use --help para ver as opções disponíveis.")
        return 1


if __name__ == "__main__":
    exit(main())
