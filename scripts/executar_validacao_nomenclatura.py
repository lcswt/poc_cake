"""
Script principal para executar validação de nomenclatura do projeto.

Este script executa a validação completa de nomenclatura em português brasileiro
e gera relatórios detalhados das violações encontradas.
"""

import os
import sys
import argparse
from datetime import datetime

# Adicionar o diretório raiz ao path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from utils.validacao_nomenclatura import validar_nomenclatura_projeto
from utils.logging_utils import configurar_logger_modulo


def main():
    """Função principal do script de validação."""
    # Configurar argumentos da linha de comando
    parser = argparse.ArgumentParser(
        description="Validador de Nomenclatura - POC Fábrica de Bolos ML"
    )
    parser.add_argument(
        "--diretorio",
        "-d",
        default=".",
        help="Diretório raiz do projeto (padrão: diretório atual)",
    )
    parser.add_argument(
        "--relatorio",
        "-r",
        action="store_true",
        help="Salvar relatório detalhado em arquivo",
    )
    parser.add_argument(
        "--verbose",
        "-v",
        action="store_true",
        help="Exibir informações detalhadas durante execução",
    )

    args = parser.parse_args()

    # Configurar logging
    logger = configurar_logger_modulo(__name__)

    if args.verbose:
        logger.info("Iniciando validação de nomenclatura...")
        logger.info(f"Diretório: {os.path.abspath(args.diretorio)}")

    try:
        # Executar validação
        resultados = validar_nomenclatura_projeto(
            diretorio_raiz=args.diretorio, salvar_relatorio=args.relatorio
        )

        # Exibir resumo
        print("=== RESULTADO DA VALIDAÇÃO DE NOMENCLATURA ===")
        print(f"Diretório analisado: {os.path.abspath(args.diretorio)}")
        print(f"Data/Hora: {datetime.now().strftime('%d/%m/%Y %H:%M:%S')}")
        print()

        print("=== ESTATÍSTICAS ===")
        print(f"Arquivos Python analisados: {resultados['total_arquivos_python']}")
        print(f"Arquivos com violações: {resultados['arquivos_com_violacoes']}")
        print(f"Total de violações: {resultados['total_violacoes']}")
        print(f"Taxa de conformidade: {resultados['taxa_conformidade']:.2f}%")
        print()

        # Exibir violações por arquivo (resumo)
        if resultados["arquivos_com_violacoes"] > 0:
            print("=== ARQUIVOS COM VIOLAÇÕES ===")
            for arquivo, violacoes in sorted(
                resultados["violacoes_por_arquivo"].items()
            ):
                print(f"{arquivo}: {len(violacoes)} violações")
            print()

            if args.relatorio:
                print(f"Relatório detalhado salvo em: logs/relatorio_nomenclatura.txt")
            else:
                print("Use --relatorio para gerar relatório detalhado.")
        else:
            print(
                "✅ PARABÉNS! Todos os arquivos seguem as convenções de nomenclatura."
            )

        # Determinar código de saída
        if resultados["total_violacoes"] > 0:
            print("\n⚠️  Violações de nomenclatura encontradas.")
            return 1
        else:
            print("\n✅ Validação concluída com sucesso!")
            return 0

    except Exception as e:
        logger.error(f"Erro durante validação: {e}")
        print(f"❌ Erro durante validação: {e}")
        return 1


if __name__ == "__main__":
    exit(main())
