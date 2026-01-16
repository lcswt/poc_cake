#!/usr/bin/env python3
"""
Script de Manutenção Completa do Sistema - POC Fábrica de Bolos ML

Este script integra todas as funcionalidades de manutenção do sistema:
- Limpeza de dados temporários
- Backup automático de modelos
- Validação de integridade do sistema
- Manutenção de logs

Pode ser executado manualmente ou agendado para manutenção automática.

Requisitos: 6.4, 6.5

Uso:
    python scripts/manutencao_completa_sistema.py [--operacoes LISTA] [--agendado] [--relatorio-completo]
"""

import argparse
import sys
import os
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Optional

# Adicionar o diretório raiz ao path para importar módulos
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from utils.logging_utils import (
    configurar_logging_script,
    log_inicio_operacao,
    log_fim_operacao,
    log_erro_com_contexto,
)

# Importar scripts de manutenção
from scripts.limpeza_dados_temporarios import executar_limpeza_dados_temporarios
from scripts.backup_automatico_modelos import executar_backup_automatico_modelos
from scripts.validacao_integridade_sistema import ValidadorIntegridade
from scripts.manutencao_logs import executar_manutencao_completa


def executar_manutencao_completa_sistema(
    operacoes: Optional[List[str]] = None,
    modo_agendado: bool = False,
    configuracao_personalizada: Optional[Dict] = None,
) -> Dict:
    """
    Executa manutenção completa do sistema.

    Args:
        operacoes: Lista de operações específicas para executar
        modo_agendado: Se está sendo executado automaticamente
        configuracao_personalizada: Configurações personalizadas

    Returns:
        Dicionário com resultados de todas as operações
    """
    logger = configurar_logging_script(__name__)

    log_inicio_operacao(
        logger,
        "manutenção completa do sistema",
        operacoes=operacoes or "todas",
        modo_agendado=modo_agendado,
    )

    # Configuração padrão
    config_padrao = {
        "limpeza_dados": {
            "dias_retencao": 7,
            "manter_recentes": 3,
            "dry_run": False,
        },
        "backup_modelos": {
            "usar_compressao": True,
            "verificar_integridade": True,
            "dias_retencao": 30,
            "manter_minimo": 5,
        },
        "validacao_integridade": {
            "validacao_rapida": modo_agendado,  # Validação rápida se agendado
            "modulos_especificos": None,
        },
        "manutencao_logs": {
            "dias_retencao": 30,
            "executar_compressao": True,
            "gerar_relatorio": True,
        },
    }

    # Aplicar configuração personalizada se fornecida
    if configuracao_personalizada:
        for categoria, configs in configuracao_personalizada.items():
            if categoria in config_padrao:
                config_padrao[categoria].update(configs)

    # Operações disponíveis
    operacoes_disponiveis = {
        "limpeza_dados": "Limpeza de dados temporários",
        "backup_modelos": "Backup automático de modelos",
        "validacao_integridade": "Validação de integridade do sistema",
        "manutencao_logs": "Manutenção de logs",
    }

    # Determinar quais operações executar
    if operacoes is None:
        operacoes_executar = list(operacoes_disponiveis.keys())
    else:
        operacoes_executar = [op for op in operacoes if op in operacoes_disponiveis]

    resultados = {
        "inicio": datetime.now(),
        "modo_agendado": modo_agendado,
        "operacoes_solicitadas": operacoes or "todas",
        "operacoes_executadas": [],
        "operacoes_bem_sucedidas": [],
        "operacoes_falharam": [],
        "resultados_detalhados": {},
        "erros_gerais": [],
        "resumo_geral": {},
    }

    try:
        logger.info(f"Executando {len(operacoes_executar)} operações de manutenção")

        # 1. Validação de integridade (executar primeiro para verificar saúde do sistema)
        if "validacao_integridade" in operacoes_executar:
            logger.info("=== Executando validação de integridade ===")
            try:
                validador = ValidadorIntegridade()
                resultado_validacao = validador.executar_validacao_completa(
                    **config_padrao["validacao_integridade"]
                )

                resultados["operacoes_executadas"].append("validacao_integridade")
                resultados["resultados_detalhados"][
                    "validacao_integridade"
                ] = resultado_validacao

                if resultado_validacao.get("status_geral") in [
                    "aprovado",
                    "aprovado_com_avisos",
                ]:
                    resultados["operacoes_bem_sucedidas"].append(
                        "validacao_integridade"
                    )
                    logger.info("Validação de integridade concluída com sucesso")
                else:
                    resultados["operacoes_falharam"].append("validacao_integridade")
                    logger.warning("Validação de integridade encontrou problemas")

            except Exception as e:
                resultados["operacoes_falharam"].append("validacao_integridade")
                resultados["erros_gerais"].append(f"Validação de integridade: {e}")
                log_erro_com_contexto(logger, e, "validação de integridade")

        # 2. Limpeza de dados temporários
        if "limpeza_dados" in operacoes_executar:
            logger.info("=== Executando limpeza de dados temporários ===")
            try:
                resultado_limpeza = executar_limpeza_dados_temporarios(
                    **config_padrao["limpeza_dados"]
                )

                resultados["operacoes_executadas"].append("limpeza_dados")
                resultados["resultados_detalhados"]["limpeza_dados"] = resultado_limpeza

                if not resultado_limpeza.get("erros"):
                    resultados["operacoes_bem_sucedidas"].append("limpeza_dados")
                    logger.info("Limpeza de dados temporários concluída com sucesso")
                else:
                    resultados["operacoes_falharam"].append("limpeza_dados")
                    logger.warning("Limpeza de dados temporários teve erros")

            except Exception as e:
                resultados["operacoes_falharam"].append("limpeza_dados")
                resultados["erros_gerais"].append(f"Limpeza de dados: {e}")
                log_erro_com_contexto(logger, e, "limpeza de dados temporários")

        # 3. Backup automático de modelos
        if "backup_modelos" in operacoes_executar:
            logger.info("=== Executando backup automático de modelos ===")
            try:
                resultado_backup = executar_backup_automatico_modelos(
                    **config_padrao["backup_modelos"]
                )

                resultados["operacoes_executadas"].append("backup_modelos")
                resultados["resultados_detalhados"]["backup_modelos"] = resultado_backup

                if not resultado_backup.get("erros"):
                    resultados["operacoes_bem_sucedidas"].append("backup_modelos")
                    logger.info("Backup automático de modelos concluído com sucesso")
                else:
                    resultados["operacoes_falharam"].append("backup_modelos")
                    logger.warning("Backup automático de modelos teve erros")

            except Exception as e:
                resultados["operacoes_falharam"].append("backup_modelos")
                resultados["erros_gerais"].append(f"Backup de modelos: {e}")
                log_erro_com_contexto(logger, e, "backup automático de modelos")

        # 4. Manutenção de logs
        if "manutencao_logs" in operacoes_executar:
            logger.info("=== Executando manutenção de logs ===")
            try:
                resultado_logs = executar_manutencao_completa(
                    **config_padrao["manutencao_logs"]
                )

                resultados["operacoes_executadas"].append("manutencao_logs")
                resultados["resultados_detalhados"]["manutencao_logs"] = resultado_logs

                if not resultado_logs.get("erros"):
                    resultados["operacoes_bem_sucedidas"].append("manutencao_logs")
                    logger.info("Manutenção de logs concluída com sucesso")
                else:
                    resultados["operacoes_falharam"].append("manutencao_logs")
                    logger.warning("Manutenção de logs teve erros")

            except Exception as e:
                resultados["operacoes_falharam"].append("manutencao_logs")
                resultados["erros_gerais"].append(f"Manutenção de logs: {e}")
                log_erro_com_contexto(logger, e, "manutenção de logs")

        # Gerar resumo geral
        resultados["resumo_geral"] = gerar_resumo_geral(resultados)

        # Finalizar
        resultados["fim"] = datetime.now()
        resultados["duracao_segundos"] = (
            resultados["fim"] - resultados["inicio"]
        ).total_seconds()

        sucesso_geral = len(resultados["operacoes_falharam"]) == 0

        log_fim_operacao(
            logger,
            "manutenção completa do sistema",
            sucesso=sucesso_geral,
            detalhes=f"{len(resultados['operacoes_bem_sucedidas'])}/{len(resultados['operacoes_executadas'])} operações bem-sucedidas",
            duracao_segundos=resultados["duracao_segundos"],
        )

    except Exception as e:
        resultados["erros_gerais"].append(str(e))
        log_erro_com_contexto(logger, e, "manutenção completa do sistema")

    return resultados


def gerar_resumo_geral(resultados: Dict) -> Dict:
    """
    Gera resumo geral consolidado de todas as operações.

    Args:
        resultados: Resultados das operações

    Returns:
        Dicionário com resumo consolidado
    """
    resumo = {
        "arquivos_removidos_total": 0,
        "espaco_liberado_mb_total": 0.0,
        "backups_criados_total": 0,
        "modelos_backup_total": 0,
        "validacoes_aprovadas_total": 0,
        "validacoes_executadas_total": 0,
        "logs_comprimidos_total": 0,
        "status_geral": "desconhecido",
    }

    # Consolidar dados de limpeza
    if "limpeza_dados" in resultados.get("resultados_detalhados", {}):
        limpeza = resultados["resultados_detalhados"]["limpeza_dados"]
        resumo["arquivos_removidos_total"] += limpeza.get("arquivos_removidos", 0)
        resumo["espaco_liberado_mb_total"] += limpeza.get("espaco_liberado_mb", 0.0)

    # Consolidar dados de backup
    if "backup_modelos" in resultados.get("resultados_detalhados", {}):
        backup = resultados["resultados_detalhados"]["backup_modelos"]
        resumo["backups_criados_total"] += backup.get("backups_criados", 0)
        resumo["modelos_backup_total"] += backup.get("modelos_encontrados", 0)

    # Consolidar dados de validação
    if "validacao_integridade" in resultados.get("resultados_detalhados", {}):
        validacao = resultados["resultados_detalhados"]["validacao_integridade"]
        resumo["validacoes_aprovadas_total"] += validacao.get("validacoes_aprovadas", 0)
        resumo["validacoes_executadas_total"] += validacao.get(
            "validacoes_executadas", 0
        )

    # Consolidar dados de logs
    if "manutencao_logs" in resultados.get("resultados_detalhados", {}):
        logs = resultados["resultados_detalhados"]["manutencao_logs"]
        resumo["logs_comprimidos_total"] += logs.get("arquivos_comprimidos", 0)

    # Determinar status geral
    total_operacoes = len(resultados.get("operacoes_executadas", []))
    operacoes_sucesso = len(resultados.get("operacoes_bem_sucedidas", []))
    operacoes_falharam = len(resultados.get("operacoes_falharam", []))

    if operacoes_falharam == 0:
        resumo["status_geral"] = "sucesso_completo"
    elif operacoes_sucesso > operacoes_falharam:
        resumo["status_geral"] = "sucesso_parcial"
    else:
        resumo["status_geral"] = "falhou"

    return resumo


def gerar_relatorio_manutencao_completa(resultados: Dict) -> str:
    """
    Gera relatório consolidado de todas as operações de manutenção.

    Args:
        resultados: Resultados das operações

    Returns:
        Relatório formatado como string
    """
    relatorio = []
    relatorio.append("=" * 80)
    relatorio.append("RELATÓRIO DE MANUTENÇÃO COMPLETA DO SISTEMA")
    relatorio.append("=" * 80)

    # Informações gerais
    relatorio.append(f"Data/Hora: {resultados['inicio'].strftime('%Y-%m-%d %H:%M:%S')}")
    if "duracao_segundos" in resultados:
        relatorio.append(
            f"Duração total: {resultados['duracao_segundos']:.2f} segundos"
        )

    relatorio.append(f"Modo: {'Agendado' if resultados['modo_agendado'] else 'Manual'}")

    # Status geral
    resumo = resultados.get("resumo_geral", {})
    status_geral = resumo.get("status_geral", "desconhecido")

    status_emoji = {
        "sucesso_completo": "✅",
        "sucesso_parcial": "⚠️",
        "falhou": "❌",
        "desconhecido": "❓",
    }

    relatorio.append(
        f"\nSTATUS GERAL: {status_emoji.get(status_geral, '❓')} {status_geral.upper()}"
    )

    # Resumo das operações
    relatorio.append("\nRESUMO DAS OPERAÇÕES:")
    relatorio.append(
        f"  Operações executadas: {len(resultados['operacoes_executadas'])}"
    )
    relatorio.append(f"  Bem-sucedidas: {len(resultados['operacoes_bem_sucedidas'])}")
    relatorio.append(f"  Falharam: {len(resultados['operacoes_falharam'])}")

    # Resumo consolidado
    if resumo:
        relatorio.append("\nRESUMO CONSOLIDADO:")
        relatorio.append(
            f"  Arquivos removidos: {resumo.get('arquivos_removidos_total', 0)}"
        )
        relatorio.append(
            f"  Espaço liberado: {resumo.get('espaco_liberado_mb_total', 0.0):.2f} MB"
        )
        relatorio.append(f"  Backups criados: {resumo.get('backups_criados_total', 0)}")
        relatorio.append(
            f"  Modelos com backup: {resumo.get('modelos_backup_total', 0)}"
        )
        relatorio.append(
            f"  Validações aprovadas: {resumo.get('validacoes_aprovadas_total', 0)}/{resumo.get('validacoes_executadas_total', 0)}"
        )
        relatorio.append(
            f"  Logs comprimidos: {resumo.get('logs_comprimidos_total', 0)}"
        )

    # Detalhes por operação
    relatorio.append("\nDETALHES POR OPERAÇÃO:")
    relatorio.append("=" * 50)

    for operacao in resultados["operacoes_executadas"]:
        sucesso = operacao in resultados["operacoes_bem_sucedidas"]
        emoji = "✅" if sucesso else "❌"
        nome_operacao = operacao.replace("_", " ").title()

        relatorio.append(f"\n{emoji} {nome_operacao}")
        relatorio.append("-" * 30)

        # Detalhes específicos da operação
        if operacao in resultados.get("resultados_detalhados", {}):
            detalhes = resultados["resultados_detalhados"][operacao]

            if operacao == "limpeza_dados":
                relatorio.append(
                    f"  Arquivos removidos: {detalhes.get('arquivos_removidos', 0)}"
                )
                relatorio.append(
                    f"  Espaço liberado: {detalhes.get('espaco_liberado_mb', 0.0):.2f} MB"
                )
                if detalhes.get("erros"):
                    relatorio.append(f"  Erros: {len(detalhes['erros'])}")

            elif operacao == "backup_modelos":
                relatorio.append(
                    f"  Modelos encontrados: {detalhes.get('modelos_encontrados', 0)}"
                )
                relatorio.append(
                    f"  Backups criados: {detalhes.get('backups_criados', 0)}"
                )
                relatorio.append(
                    f"  Espaço usado: {detalhes.get('espaco_backup_mb', 0.0):.2f} MB"
                )
                if detalhes.get("erros"):
                    relatorio.append(f"  Erros: {len(detalhes['erros'])}")

            elif operacao == "validacao_integridade":
                relatorio.append(
                    f"  Validações executadas: {detalhes.get('validacoes_executadas', 0)}"
                )
                relatorio.append(
                    f"  Aprovadas: {detalhes.get('validacoes_aprovadas', 0)}"
                )
                relatorio.append(
                    f"  Falharam: {detalhes.get('validacoes_falharam', 0)}"
                )
                relatorio.append(
                    f"  Status: {detalhes.get('status_geral', 'desconhecido')}"
                )

            elif operacao == "manutencao_logs":
                relatorio.append(
                    f"  Arquivos comprimidos: {detalhes.get('arquivos_comprimidos', 0)}"
                )
                relatorio.append(
                    f"  Arquivos removidos: {detalhes.get('arquivos_removidos', 0)}"
                )
                if detalhes.get("erros"):
                    relatorio.append(f"  Erros: {len(detalhes['erros'])}")

    # Erros gerais
    if resultados.get("erros_gerais"):
        relatorio.append("\nERROS GERAIS:")
        for erro in resultados["erros_gerais"]:
            relatorio.append(f"  - {erro}")

    # Recomendações
    relatorio.append("\nRECOMENDAÇÕES:")
    if status_geral == "sucesso_completo":
        relatorio.append(
            "  ✅ Todas as operações de manutenção foram concluídas com sucesso"
        )
        relatorio.append("  📅 Sistema está em bom estado de funcionamento")
    elif status_geral == "sucesso_parcial":
        relatorio.append("  ⚠️  Algumas operações tiveram problemas")
        relatorio.append("  🔍 Revisar detalhes das operações que falharam")
    else:
        relatorio.append("  ❌ Várias operações falharam")
        relatorio.append("  🚨 Intervenção manual necessária")

    relatorio.append("\n" + "=" * 80)

    return "\n".join(relatorio)


def main():
    """Função principal do script de manutenção completa."""
    parser = argparse.ArgumentParser(
        description="Manutenção completa do sistema POC Fábrica de Bolos ML"
    )

    parser.add_argument(
        "--operacoes",
        nargs="+",
        choices=[
            "limpeza_dados",
            "backup_modelos",
            "validacao_integridade",
            "manutencao_logs",
        ],
        help="Operações específicas para executar (padrão: todas)",
    )

    parser.add_argument(
        "--agendado",
        action="store_true",
        help="Modo agendado (validações mais rápidas, menos verbose)",
    )

    parser.add_argument(
        "--relatorio-completo",
        action="store_true",
        help="Gerar relatório completo detalhado",
    )

    parser.add_argument(
        "--salvar-relatorio",
        action="store_true",
        help="Salvar relatório em arquivo",
    )

    args = parser.parse_args()

    print("=== Manutenção Completa do Sistema - POC Fábrica de Bolos ML ===")
    print(f"Iniciando manutenção em {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")

    if args.agendado:
        print("Modo: Execução agendada")
    else:
        print("Modo: Execução manual")

    # Executar manutenção completa
    resultados = executar_manutencao_completa_sistema(
        operacoes=args.operacoes,
        modo_agendado=args.agendado,
    )

    # Exibir resultados
    status_geral = resultados.get("resumo_geral", {}).get(
        "status_geral", "desconhecido"
    )
    print(f"\nManutenção concluída - Status: {status_geral.upper()}")
    print(f"  Operações executadas: {len(resultados['operacoes_executadas'])}")
    print(f"  Bem-sucedidas: {len(resultados['operacoes_bem_sucedidas'])}")
    print(f"  Falharam: {len(resultados['operacoes_falharam'])}")

    # Gerar e exibir relatório
    if args.relatorio_completo or not args.agendado:
        relatorio = gerar_relatorio_manutencao_completa(resultados)

        if args.salvar_relatorio:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            nome_arquivo = f"relatorio_manutencao_completa_{timestamp}.txt"
            caminho_arquivo = Path("logs") / nome_arquivo

            try:
                with open(caminho_arquivo, "w", encoding="utf-8") as f:
                    f.write(relatorio)
                print(f"\nRelatório salvo em: {caminho_arquivo}")
            except Exception as e:
                print(f"Erro ao salvar relatório: {e}")
        else:
            print("\n" + relatorio)

    # Código de saída baseado no status
    if status_geral == "sucesso_completo":
        return 0
    elif status_geral == "sucesso_parcial":
        return 1
    else:
        return 2


if __name__ == "__main__":
    exit_code = main()
    sys.exit(exit_code)
