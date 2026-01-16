#!/usr/bin/env python3
"""
Script de Manutenção de Logs - POC Fábrica de Bolos ML

Este script executa manutenção automática dos logs do sistema:
- Rotação de logs por tamanho
- Compressão de logs antigos
- Limpeza de logs muito antigos
- Relatório de estatísticas dos logs

Pode ser executado manualmente ou agendado via cron/task scheduler.

Requisitos: 6.3

Uso:
    python scripts/manutencao_logs.py [--dias-retencao DIAS] [--compressao] [--relatorio]
"""

import argparse
import sys
import os
from datetime import datetime
from pathlib import Path

# Adicionar o diretório raiz ao path para importar módulos
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from utils.sistema_logging import (
    inicializar_logging,
    executar_manutencao_logs,
    obter_estatisticas_logs,
)
from utils.logging_utils import (
    configurar_logging_script,
    log_inicio_operacao,
    log_fim_operacao,
)


def executar_manutencao_completa(
    dias_retencao: int = 30,
    executar_compressao: bool = True,
    gerar_relatorio: bool = True,
) -> dict:
    """
    Executa manutenção completa dos logs do sistema.

    Args:
        dias_retencao: Dias para manter logs antigos
        executar_compressao: Se deve comprimir logs antigos
        gerar_relatorio: Se deve gerar relatório de estatísticas

    Returns:
        Dicionário com resultados da manutenção
    """
    logger = configurar_logging_script(__name__)

    log_inicio_operacao(
        logger,
        "manutenção de logs",
        dias_retencao=dias_retencao,
        compressao=executar_compressao,
        relatorio=gerar_relatorio,
    )

    resultados = {
        "inicio": datetime.now(),
        "arquivos_comprimidos": 0,
        "arquivos_removidos": 0,
        "estatisticas_antes": {},
        "estatisticas_depois": {},
        "erros": [],
    }

    try:
        # Obter estatísticas antes da manutenção
        if gerar_relatorio:
            logger.info("Coletando estatísticas antes da manutenção")
            resultados["estatisticas_antes"] = obter_estatisticas_logs()

        # Executar manutenção
        logger.info("Executando manutenção de logs")
        stats_manutencao = executar_manutencao_logs()

        resultados["arquivos_comprimidos"] = stats_manutencao.get(
            "arquivos_comprimidos", 0
        )
        resultados["arquivos_removidos"] = stats_manutencao.get("arquivos_removidos", 0)

        # Obter estatísticas após a manutenção
        if gerar_relatorio:
            logger.info("Coletando estatísticas após a manutenção")
            resultados["estatisticas_depois"] = obter_estatisticas_logs()

        resultados["fim"] = datetime.now()
        resultados["duracao_segundos"] = (
            resultados["fim"] - resultados["inicio"]
        ).total_seconds()

        log_fim_operacao(
            logger,
            "manutenção de logs",
            sucesso=True,
            detalhes=f"{resultados['arquivos_comprimidos']} comprimidos, "
            f"{resultados['arquivos_removidos']} removidos",
            duracao_segundos=resultados["duracao_segundos"],
        )

    except Exception as e:
        resultados["erros"].append(str(e))
        logger.error(f"Erro durante manutenção de logs: {e}", exc_info=True)

        log_fim_operacao(
            logger, "manutenção de logs", sucesso=False, detalhes=f"Erro: {e}"
        )

    return resultados


def gerar_relatorio_logs(resultados: dict) -> str:
    """
    Gera relatório detalhado da manutenção de logs.

    Args:
        resultados: Resultados da manutenção

    Returns:
        Relatório formatado como string
    """
    relatorio = []
    relatorio.append("=" * 60)
    relatorio.append("RELATÓRIO DE MANUTENÇÃO DE LOGS")
    relatorio.append("=" * 60)

    # Informações gerais
    relatorio.append(f"Data/Hora: {resultados['inicio'].strftime('%Y-%m-%d %H:%M:%S')}")
    if "duracao_segundos" in resultados:
        relatorio.append(f"Duração: {resultados['duracao_segundos']:.2f} segundos")

    # Resultados da manutenção
    relatorio.append("\nRESULTADOS DA MANUTENÇÃO:")
    relatorio.append(f"  Arquivos comprimidos: {resultados['arquivos_comprimidos']}")
    relatorio.append(f"  Arquivos removidos: {resultados['arquivos_removidos']}")

    # Erros
    if resultados["erros"]:
        relatorio.append("\nERROS ENCONTRADOS:")
        for erro in resultados["erros"]:
            relatorio.append(f"  - {erro}")

    # Estatísticas antes e depois
    if resultados.get("estatisticas_antes") and resultados.get("estatisticas_depois"):
        stats_antes = resultados["estatisticas_antes"]
        stats_depois = resultados["estatisticas_depois"]

        relatorio.append("\nESTATÍSTICAS DOS LOGS:")
        relatorio.append("                        ANTES    DEPOIS   DIFERENÇA")
        relatorio.append("-" * 50)

        # Total de arquivos
        antes_arquivos = stats_antes.get("total_arquivos", 0)
        depois_arquivos = stats_depois.get("total_arquivos", 0)
        diff_arquivos = depois_arquivos - antes_arquivos
        relatorio.append(
            f"Total de arquivos:      {antes_arquivos:5d}    {depois_arquivos:6d}   {diff_arquivos:+8d}"
        )

        # Tamanho total
        antes_tamanho = stats_antes.get("total_tamanho_mb", 0)
        depois_tamanho = stats_depois.get("total_tamanho_mb", 0)
        diff_tamanho = depois_tamanho - antes_tamanho
        relatorio.append(
            f"Tamanho total (MB):     {antes_tamanho:5.1f}    {depois_tamanho:6.1f}   {diff_tamanho:+8.1f}"
        )

        # Arquivos de backup
        antes_backup = stats_antes.get("arquivos_backup", 0)
        depois_backup = stats_depois.get("arquivos_backup", 0)
        diff_backup = depois_backup - antes_backup
        relatorio.append(
            f"Arquivos de backup:     {antes_backup:5d}    {depois_backup:6d}   {diff_backup:+8d}"
        )

        # Configuração atual
        if "configuracao" in stats_depois:
            config = stats_depois["configuracao"]
            relatorio.append("\nCONFIGURAÇÃO ATUAL:")
            relatorio.append(f"  Nível de logging: {config.get('nivel_padrao', 'N/A')}")
            relatorio.append(
                f"  Tamanho máximo por arquivo: {config.get('tamanho_max_mb', 'N/A')} MB"
            )
            relatorio.append(
                f"  Número de backups: {config.get('backup_count', 'N/A')}"
            )
            relatorio.append(
                f"  Dias de retenção: {config.get('dias_retencao', 'N/A')}"
            )
            relatorio.append(
                f"  Compressão ativa: {config.get('compressao_ativa', 'N/A')}"
            )

    relatorio.append("\n" + "=" * 60)

    return "\n".join(relatorio)


def salvar_relatorio(relatorio: str, diretorio_logs: str = "logs") -> str:
    """
    Salva o relatório de manutenção em arquivo.

    Args:
        relatorio: Conteúdo do relatório
        diretorio_logs: Diretório onde salvar o relatório

    Returns:
        Caminho do arquivo salvo
    """
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    nome_arquivo = f"relatorio_manutencao_logs_{timestamp}.txt"
    caminho_arquivo = Path(diretorio_logs) / nome_arquivo

    try:
        with open(caminho_arquivo, "w", encoding="utf-8") as f:
            f.write(relatorio)
        return str(caminho_arquivo)
    except Exception as e:
        print(f"Erro ao salvar relatório: {e}")
        return ""


def main():
    """Função principal do script de manutenção."""
    parser = argparse.ArgumentParser(
        description="Manutenção automática de logs do sistema POC Fábrica de Bolos ML"
    )

    parser.add_argument(
        "--dias-retencao",
        type=int,
        default=30,
        help="Número de dias para manter logs antigos (padrão: 30)",
    )

    parser.add_argument(
        "--sem-compressao",
        action="store_true",
        help="Desabilitar compressão de logs antigos",
    )

    parser.add_argument(
        "--sem-relatorio", action="store_true", help="Não gerar relatório detalhado"
    )

    parser.add_argument(
        "--salvar-relatorio", action="store_true", help="Salvar relatório em arquivo"
    )

    parser.add_argument(
        "--nivel-log",
        choices=["DEBUG", "INFO", "WARNING", "ERROR"],
        default="INFO",
        help="Nível de logging para este script (padrão: INFO)",
    )

    args = parser.parse_args()

    print("=== Manutenção de Logs - POC Fábrica de Bolos ML ===")
    print(f"Iniciando manutenção em {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")

    # Inicializar sistema de logging
    try:
        inicializar_logging(nivel=args.nivel_log)
    except Exception as e:
        print(f"Erro ao inicializar sistema de logging: {e}")
        return 1

    # Executar manutenção
    resultados = executar_manutencao_completa(
        dias_retencao=args.dias_retencao,
        executar_compressao=not args.sem_compressao,
        gerar_relatorio=not args.sem_relatorio,
    )

    # Exibir resultados
    print(f"\nManutenção concluída:")
    print(f"  Arquivos comprimidos: {resultados['arquivos_comprimidos']}")
    print(f"  Arquivos removidos: {resultados['arquivos_removidos']}")

    if resultados["erros"]:
        print(f"  Erros encontrados: {len(resultados['erros'])}")
        for erro in resultados["erros"]:
            print(f"    - {erro}")

    # Gerar e exibir relatório
    if not args.sem_relatorio:
        relatorio = gerar_relatorio_logs(resultados)

        if args.salvar_relatorio:
            arquivo_relatorio = salvar_relatorio(relatorio)
            if arquivo_relatorio:
                print(f"\nRelatório salvo em: {arquivo_relatorio}")
        else:
            print("\n" + relatorio)

    # Código de saída
    return 0 if not resultados["erros"] else 1


if __name__ == "__main__":
    exit_code = main()
    sys.exit(exit_code)
