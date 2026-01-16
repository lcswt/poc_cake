#!/usr/bin/env python3
"""
Script de Limpeza de Dados Temporários - POC Fábrica de Bolos ML

Este script executa limpeza automática de dados temporários do sistema:
- Remove arquivos de análise com timestamp antigos
- Limpa visualizações temporárias
- Remove arquivos de cache e temporários
- Mantém apenas os dados mais recentes de cada tipo

Requisitos: 6.4, 6.5

Uso:
    python scripts/limpeza_dados_temporarios.py [--dias-retencao DIAS] [--dry-run] [--verbose]
"""

import argparse
import sys
import os
import re
from datetime import datetime, timedelta
from pathlib import Path
from typing import List, Dict, Tuple

# Adicionar o diretório raiz ao path para importar módulos
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from utils.logging_utils import (
    configurar_logging_script,
    log_inicio_operacao,
    log_fim_operacao,
    log_erro_com_contexto,
)


def identificar_arquivos_temporarios(
    diretorio: Path, dias_retencao: int = 7
) -> Dict[str, List[Path]]:
    """
    Identifica arquivos temporários para limpeza baseado em padrões de nome.

    Args:
        diretorio: Diretório para analisar
        dias_retencao: Dias para manter arquivos temporários

    Returns:
        Dicionário com categorias de arquivos temporários
    """
    arquivos_temporarios = {
        "analises_timestamped": [],
        "visualizacoes_temporarias": [],
        "previsoes_antigas": [],
        "relatorios_antigos": [],
        "cache_files": [],
    }

    if not diretorio.exists():
        return arquivos_temporarios

    # Padrões para identificar arquivos temporários
    padroes = {
        "analises_timestamped": [
            r"analise_.*_\d{8}_\d{6}\.json$",
            r"analise_.*_\d{8}_\d{6}\.csv$",
        ],
        "visualizacoes_temporarias": [
            r"visualizacao_.*_\d{8}_\d{6}\.png$",
            r"grafico_.*_\d{8}_\d{6}\.jpg$",
            r"plot_.*_\d{8}_\d{6}\.pdf$",
        ],
        "previsoes_antigas": [
            r"previsoes_.*_\d{8}_\d{6}\.csv$",
            r"previsoes_.*_\d{8}_\d{6}_metadados\.json$",
        ],
        "relatorios_antigos": [
            r"relatorio_.*_\d{8}_\d{6}\.json$",
            r"relatorio_.*_\d{8}_\d{6}\.txt$",
        ],
        "cache_files": [
            r".*\.tmp$",
            r".*\.cache$",
            r".*~$",
            r"\.DS_Store$",
            r"Thumbs\.db$",
        ],
    }

    # Data limite para retenção
    data_limite = datetime.now() - timedelta(days=dias_retencao)

    # Percorrer arquivos no diretório
    for arquivo in diretorio.rglob("*"):
        if not arquivo.is_file():
            continue

        nome_arquivo = arquivo.name

        # Verificar cada categoria de padrão
        for categoria, lista_padroes in padroes.items():
            for padrao in lista_padroes:
                if re.match(padrao, nome_arquivo):
                    # Para arquivos com timestamp, verificar data
                    if categoria != "cache_files":
                        timestamp_match = re.search(r"(\d{8}_\d{6})", nome_arquivo)
                        if timestamp_match:
                            try:
                                timestamp_str = timestamp_match.group(1)
                                data_arquivo = datetime.strptime(
                                    timestamp_str, "%Y%m%d_%H%M%S"
                                )
                                if data_arquivo < data_limite:
                                    arquivos_temporarios[categoria].append(arquivo)
                            except ValueError:
                                # Se não conseguir parsear timestamp, considerar para limpeza
                                arquivos_temporarios[categoria].append(arquivo)
                        else:
                            # Arquivo sem timestamp, usar data de modificação
                            data_modificacao = datetime.fromtimestamp(
                                arquivo.stat().st_mtime
                            )
                            if data_modificacao < data_limite:
                                arquivos_temporarios[categoria].append(arquivo)
                    else:
                        # Arquivos de cache sempre são candidatos à limpeza
                        arquivos_temporarios[categoria].append(arquivo)
                    break

    return arquivos_temporarios


def manter_arquivos_mais_recentes(
    arquivos: List[Path], manter_quantidade: int = 3
) -> Tuple[List[Path], List[Path]]:
    """
    Separa arquivos para manter os mais recentes e remover os antigos.

    Args:
        arquivos: Lista de arquivos para analisar
        manter_quantidade: Quantidade de arquivos mais recentes para manter

    Returns:
        Tupla com (arquivos_para_manter, arquivos_para_remover)
    """
    if len(arquivos) <= manter_quantidade:
        return arquivos, []

    # Ordenar por data de modificação (mais recente primeiro)
    arquivos_ordenados = sorted(arquivos, key=lambda x: x.stat().st_mtime, reverse=True)

    arquivos_para_manter = arquivos_ordenados[:manter_quantidade]
    arquivos_para_remover = arquivos_ordenados[manter_quantidade:]

    return arquivos_para_manter, arquivos_para_remover


def executar_limpeza_dados_temporarios(
    diretorios: List[str] = None,
    dias_retencao: int = 7,
    manter_recentes: int = 3,
    dry_run: bool = False,
) -> Dict:
    """
    Executa limpeza completa de dados temporários.

    Args:
        diretorios: Lista de diretórios para limpar (None usa padrões)
        dias_retencao: Dias para manter arquivos temporários
        manter_recentes: Quantidade de arquivos recentes para manter por tipo
        dry_run: Se True, apenas simula a limpeza sem remover arquivos

    Returns:
        Dicionário com resultados da limpeza
    """
    logger = configurar_logging_script(__name__)

    log_inicio_operacao(
        logger,
        "limpeza de dados temporários",
        dias_retencao=dias_retencao,
        manter_recentes=manter_recentes,
        dry_run=dry_run,
    )

    # Diretórios padrão para limpeza
    if diretorios is None:
        diretorios = ["dados/gold", "dados/silver", "logs", "modelos"]

    resultados = {
        "inicio": datetime.now(),
        "diretorios_analisados": [],
        "arquivos_analisados": 0,
        "arquivos_removidos": 0,
        "espaco_liberado_mb": 0.0,
        "erros": [],
        "detalhes_por_categoria": {},
    }

    total_arquivos_removidos = 0
    total_espaco_liberado = 0.0

    try:
        for diretorio_str in diretorios:
            diretorio = Path(diretorio_str)
            logger.info(f"Analisando diretório: {diretorio}")

            if not diretorio.exists():
                logger.warning(f"Diretório não encontrado: {diretorio}")
                continue

            resultados["diretorios_analisados"].append(str(diretorio))

            # Identificar arquivos temporários
            arquivos_temporarios = identificar_arquivos_temporarios(
                diretorio, dias_retencao
            )

            # Processar cada categoria
            for categoria, arquivos in arquivos_temporarios.items():
                if not arquivos:
                    continue

                logger.info(
                    f"Processando categoria '{categoria}': {len(arquivos)} arquivos encontrados"
                )

                # Para algumas categorias, manter os mais recentes
                if categoria in [
                    "analises_timestamped",
                    "previsoes_antigas",
                    "relatorios_antigos",
                ]:
                    arquivos_manter, arquivos_remover = manter_arquivos_mais_recentes(
                        arquivos, manter_recentes
                    )
                    logger.info(
                        f"Mantendo {len(arquivos_manter)} arquivos mais recentes"
                    )
                else:
                    arquivos_remover = arquivos

                # Remover arquivos
                categoria_removidos = 0
                categoria_espaco = 0.0

                for arquivo in arquivos_remover:
                    try:
                        # Calcular tamanho antes de remover
                        tamanho_mb = arquivo.stat().st_size / (1024 * 1024)

                        if not dry_run:
                            arquivo.unlink()
                            logger.debug(f"Removido: {arquivo}")
                        else:
                            logger.debug(f"[DRY RUN] Removeria: {arquivo}")

                        categoria_removidos += 1
                        categoria_espaco += tamanho_mb

                    except Exception as e:
                        erro_msg = f"Erro ao remover {arquivo}: {e}"
                        resultados["erros"].append(erro_msg)
                        log_erro_com_contexto(
                            logger, e, "remoção de arquivo", arquivo=str(arquivo)
                        )

                # Registrar resultados da categoria
                resultados["detalhes_por_categoria"][categoria] = {
                    "arquivos_encontrados": len(arquivos),
                    "arquivos_removidos": categoria_removidos,
                    "espaco_liberado_mb": categoria_espaco,
                }

                total_arquivos_removidos += categoria_removidos
                total_espaco_liberado += categoria_espaco

                logger.info(
                    f"Categoria '{categoria}': {categoria_removidos} arquivos removidos, "
                    f"{categoria_espaco:.2f} MB liberados"
                )

        # Finalizar resultados
        resultados["arquivos_removidos"] = total_arquivos_removidos
        resultados["espaco_liberado_mb"] = total_espaco_liberado
        resultados["fim"] = datetime.now()
        resultados["duracao_segundos"] = (
            resultados["fim"] - resultados["inicio"]
        ).total_seconds()

        log_fim_operacao(
            logger,
            "limpeza de dados temporários",
            sucesso=len(resultados["erros"]) == 0,
            detalhes=f"{total_arquivos_removidos} arquivos removidos, "
            f"{total_espaco_liberado:.2f} MB liberados",
            duracao_segundos=resultados["duracao_segundos"],
        )

    except Exception as e:
        resultados["erros"].append(str(e))
        log_erro_com_contexto(logger, e, "limpeza de dados temporários")

    return resultados


def gerar_relatorio_limpeza(resultados: Dict) -> str:
    """
    Gera relatório detalhado da limpeza de dados temporários.

    Args:
        resultados: Resultados da limpeza

    Returns:
        Relatório formatado como string
    """
    relatorio = []
    relatorio.append("=" * 60)
    relatorio.append("RELATÓRIO DE LIMPEZA DE DADOS TEMPORÁRIOS")
    relatorio.append("=" * 60)

    # Informações gerais
    relatorio.append(f"Data/Hora: {resultados['inicio'].strftime('%Y-%m-%d %H:%M:%S')}")
    if "duracao_segundos" in resultados:
        relatorio.append(f"Duração: {resultados['duracao_segundos']:.2f} segundos")

    # Resultados gerais
    relatorio.append("\nRESUMO GERAL:")
    relatorio.append(
        f"  Diretórios analisados: {len(resultados['diretorios_analisados'])}"
    )
    relatorio.append(f"  Arquivos removidos: {resultados['arquivos_removidos']}")
    relatorio.append(f"  Espaço liberado: {resultados['espaco_liberado_mb']:.2f} MB")

    # Detalhes por categoria
    if resultados.get("detalhes_por_categoria"):
        relatorio.append("\nDETALHES POR CATEGORIA:")
        relatorio.append(
            "Categoria                    Encontrados  Removidos  Espaço (MB)"
        )
        relatorio.append("-" * 65)

        for categoria, detalhes in resultados["detalhes_por_categoria"].items():
            nome_categoria = categoria.replace("_", " ").title()[:25]
            relatorio.append(
                f"{nome_categoria:<25} {detalhes['arquivos_encontrados']:>10d}  "
                f"{detalhes['arquivos_removidos']:>9d}  {detalhes['espaco_liberado_mb']:>9.2f}"
            )

    # Diretórios analisados
    if resultados["diretorios_analisados"]:
        relatorio.append("\nDIRETÓRIOS ANALISADOS:")
        for diretorio in resultados["diretorios_analisados"]:
            relatorio.append(f"  - {diretorio}")

    # Erros
    if resultados["erros"]:
        relatorio.append("\nERROS ENCONTRADOS:")
        for erro in resultados["erros"]:
            relatorio.append(f"  - {erro}")

    relatorio.append("\n" + "=" * 60)

    return "\n".join(relatorio)


def main():
    """Função principal do script de limpeza."""
    parser = argparse.ArgumentParser(
        description="Limpeza automática de dados temporários do sistema POC Fábrica de Bolos ML"
    )

    parser.add_argument(
        "--dias-retencao",
        type=int,
        default=7,
        help="Número de dias para manter arquivos temporários (padrão: 7)",
    )

    parser.add_argument(
        "--manter-recentes",
        type=int,
        default=3,
        help="Quantidade de arquivos mais recentes para manter por tipo (padrão: 3)",
    )

    parser.add_argument(
        "--diretorios",
        nargs="+",
        help="Diretórios específicos para limpar (padrão: dados/gold, dados/silver, logs, modelos)",
    )

    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Simular limpeza sem remover arquivos",
    )

    parser.add_argument(
        "--verbose", action="store_true", help="Exibir informações detalhadas"
    )

    parser.add_argument(
        "--salvar-relatorio", action="store_true", help="Salvar relatório em arquivo"
    )

    args = parser.parse_args()

    print("=== Limpeza de Dados Temporários - POC Fábrica de Bolos ML ===")
    print(f"Iniciando limpeza em {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")

    if args.dry_run:
        print("MODO SIMULAÇÃO - Nenhum arquivo será removido")

    # Executar limpeza
    resultados = executar_limpeza_dados_temporarios(
        diretorios=args.diretorios,
        dias_retencao=args.dias_retencao,
        manter_recentes=args.manter_recentes,
        dry_run=args.dry_run,
    )

    # Exibir resultados
    print(f"\nLimpeza concluída:")
    print(f"  Arquivos removidos: {resultados['arquivos_removidos']}")
    print(f"  Espaço liberado: {resultados['espaco_liberado_mb']:.2f} MB")

    if resultados["erros"]:
        print(f"  Erros encontrados: {len(resultados['erros'])}")
        if args.verbose:
            for erro in resultados["erros"]:
                print(f"    - {erro}")

    # Gerar e exibir relatório
    relatorio = gerar_relatorio_limpeza(resultados)

    if args.salvar_relatorio:
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        nome_arquivo = f"relatorio_limpeza_temporarios_{timestamp}.txt"
        caminho_arquivo = Path("logs") / nome_arquivo

        try:
            with open(caminho_arquivo, "w", encoding="utf-8") as f:
                f.write(relatorio)
            print(f"\nRelatório salvo em: {caminho_arquivo}")
        except Exception as e:
            print(f"Erro ao salvar relatório: {e}")
    elif args.verbose:
        print("\n" + relatorio)

    # Código de saída
    return 0 if not resultados["erros"] else 1


if __name__ == "__main__":
    exit_code = main()
    sys.exit(exit_code)
