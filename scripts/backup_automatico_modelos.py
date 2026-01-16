#!/usr/bin/env python3
"""
Script de Backup Automático de Modelos - POC Fábrica de Bolos ML

Este script executa backup automático dos modelos de machine learning:
- Cria backups comprimidos dos modelos treinados
- Mantém versionamento de modelos
- Calcula checksums para verificação de integridade
- Remove backups antigos baseado em política de retenção

Requisitos: 6.4, 6.5

Uso:
    python scripts/backup_automatico_modelos.py [--destino PASTA] [--compressao] [--verificar]
"""

import argparse
import sys
import os
import shutil
import hashlib
import json
import zipfile
from datetime import datetime, timedelta
from pathlib import Path
from typing import Dict, List, Optional, Tuple

# Adicionar o diretório raiz ao path para importar módulos
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from utils.logging_utils import (
    configurar_logging_script,
    log_inicio_operacao,
    log_fim_operacao,
    log_erro_com_contexto,
)


def calcular_checksum_arquivo(caminho_arquivo: Path) -> str:
    """
    Calcula checksum SHA256 de um arquivo.

    Args:
        caminho_arquivo: Caminho para o arquivo

    Returns:
        Checksum SHA256 em hexadecimal
    """
    sha256_hash = hashlib.sha256()

    with open(caminho_arquivo, "rb") as f:
        # Ler arquivo em chunks para economizar memória
        for chunk in iter(lambda: f.read(4096), b""):
            sha256_hash.update(chunk)

    return sha256_hash.hexdigest()


def obter_metadados_modelo(caminho_modelo: Path) -> Dict:
    """
    Obtém metadados de um modelo para backup.

    Args:
        caminho_modelo: Caminho para o arquivo do modelo

    Returns:
        Dicionário com metadados do modelo
    """
    stat = caminho_modelo.stat()

    metadados = {
        "nome_arquivo": caminho_modelo.name,
        "tamanho_bytes": stat.st_size,
        "tamanho_mb": stat.st_size / (1024 * 1024),
        "data_criacao": datetime.fromtimestamp(stat.st_ctime).isoformat(),
        "data_modificacao": datetime.fromtimestamp(stat.st_mtime).isoformat(),
        "checksum_sha256": calcular_checksum_arquivo(caminho_modelo),
        "extensao": caminho_modelo.suffix,
    }

    # Tentar extrair informações do nome do arquivo
    nome_base = caminho_modelo.stem
    if "_" in nome_base:
        partes = nome_base.split("_")
        if len(partes) >= 2:
            metadados["tipo_modelo"] = partes[0]
            metadados["aplicacao"] = partes[1] if len(partes) > 1 else "desconhecida"

            # Tentar extrair timestamp do nome
            for parte in partes:
                if len(parte) == 15 and parte.isdigit():  # formato YYYYMMDD_HHMMSS
                    try:
                        timestamp_str = f"{parte[:8]}_{parte[8:]}"
                        data_treinamento = datetime.strptime(
                            timestamp_str, "%Y%m%d_%H%M%S"
                        )
                        metadados["data_treinamento"] = data_treinamento.isoformat()
                    except ValueError:
                        pass

    return metadados


def descobrir_modelos_para_backup(diretorio_modelos: Path) -> List[Path]:
    """
    Descobre todos os modelos disponíveis para backup.

    Args:
        diretorio_modelos: Diretório onde estão os modelos

    Returns:
        Lista de caminhos para arquivos de modelo
    """
    if not diretorio_modelos.exists():
        return []

    # Extensões de arquivo de modelo suportadas
    extensoes_modelo = {".pkl", ".joblib", ".h5", ".pb", ".onnx", ".pt", ".pth"}

    modelos = []
    for arquivo in diretorio_modelos.rglob("*"):
        if arquivo.is_file() and arquivo.suffix.lower() in extensoes_modelo:
            # Excluir arquivos que já são backups
            if "backup" not in arquivo.name.lower():
                modelos.append(arquivo)

    return sorted(modelos, key=lambda x: x.stat().st_mtime, reverse=True)


def criar_backup_modelo(
    caminho_modelo: Path,
    diretorio_backup: Path,
    usar_compressao: bool = True,
) -> Tuple[Path, Dict]:
    """
    Cria backup de um modelo específico.

    Args:
        caminho_modelo: Caminho para o modelo original
        diretorio_backup: Diretório onde salvar o backup
        usar_compressao: Se deve comprimir o backup

    Returns:
        Tupla com (caminho_backup, metadados_backup)
    """
    logger = configurar_logging_script(__name__)

    # Gerar nome do backup com timestamp
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    nome_base = caminho_modelo.stem

    if usar_compressao:
        nome_backup = f"{nome_base}_backup_{timestamp}.zip"
        caminho_backup = diretorio_backup / nome_backup
    else:
        nome_backup = f"{nome_base}_backup_{timestamp}{caminho_modelo.suffix}"
        caminho_backup = diretorio_backup / nome_backup

    # Obter metadados do modelo original
    metadados_modelo = obter_metadados_modelo(caminho_modelo)

    # Criar metadados do backup
    metadados_backup = {
        "modelo_original": {
            "caminho": str(caminho_modelo),
            "metadados": metadados_modelo,
        },
        "backup": {
            "caminho": str(caminho_backup),
            "timestamp": timestamp,
            "data_backup": datetime.now().isoformat(),
            "comprimido": usar_compressao,
        },
    }

    try:
        # Criar diretório de backup se não existir
        diretorio_backup.mkdir(parents=True, exist_ok=True)

        if usar_compressao:
            # Criar backup comprimido
            with zipfile.ZipFile(caminho_backup, "w", zipfile.ZIP_DEFLATED) as zipf:
                zipf.write(caminho_modelo, caminho_modelo.name)

                # Incluir arquivos relacionados se existirem
                arquivos_relacionados = []

                # Procurar por arquivos de metadados relacionados
                for sufixo in ["_metadados.json", "_config.json", "_info.txt"]:
                    arquivo_relacionado = caminho_modelo.parent / (
                        caminho_modelo.stem + sufixo
                    )
                    if arquivo_relacionado.exists():
                        zipf.write(arquivo_relacionado, arquivo_relacionado.name)
                        arquivos_relacionados.append(arquivo_relacionado.name)

                metadados_backup["backup"][
                    "arquivos_relacionados"
                ] = arquivos_relacionados
        else:
            # Backup simples (cópia)
            shutil.copy2(caminho_modelo, caminho_backup)

        # Calcular checksum do backup
        metadados_backup["backup"]["checksum_sha256"] = calcular_checksum_arquivo(
            caminho_backup
        )
        metadados_backup["backup"]["tamanho_bytes"] = caminho_backup.stat().st_size
        metadados_backup["backup"]["tamanho_mb"] = caminho_backup.stat().st_size / (
            1024 * 1024
        )

        logger.info(f"Backup criado: {caminho_backup}")

    except Exception as e:
        log_erro_com_contexto(
            logger, e, "criação de backup", modelo=str(caminho_modelo)
        )
        raise

    return caminho_backup, metadados_backup


def salvar_metadados_backup(metadados: Dict, caminho_metadados: Path) -> None:
    """
    Salva metadados do backup em arquivo JSON.

    Args:
        metadados: Metadados para salvar
        caminho_metadados: Caminho onde salvar os metadados
    """
    try:
        with open(caminho_metadados, "w", encoding="utf-8") as f:
            json.dump(metadados, f, indent=2, ensure_ascii=False)
    except Exception as e:
        logger = configurar_logging_script(__name__)
        log_erro_com_contexto(
            logger, e, "salvamento de metadados", arquivo=str(caminho_metadados)
        )
        raise


def verificar_integridade_backup(caminho_backup: Path, metadados: Dict) -> bool:
    """
    Verifica integridade de um backup usando checksum.

    Args:
        caminho_backup: Caminho para o arquivo de backup
        metadados: Metadados do backup com checksum esperado

    Returns:
        True se a integridade estiver OK, False caso contrário
    """
    try:
        if not caminho_backup.exists():
            return False

        checksum_esperado = metadados.get("backup", {}).get("checksum_sha256")
        if not checksum_esperado:
            return False

        checksum_atual = calcular_checksum_arquivo(caminho_backup)
        return checksum_atual == checksum_esperado

    except Exception:
        return False


def limpar_backups_antigos(
    diretorio_backup: Path,
    dias_retencao: int = 30,
    manter_minimo: int = 5,
) -> Tuple[int, float]:
    """
    Remove backups antigos baseado em política de retenção.

    Args:
        diretorio_backup: Diretório com backups
        dias_retencao: Dias para manter backups
        manter_minimo: Número mínimo de backups para manter sempre

    Returns:
        Tupla com (arquivos_removidos, espaco_liberado_mb)
    """
    logger = configurar_logging_script(__name__)

    if not diretorio_backup.exists():
        return 0, 0.0

    # Encontrar arquivos de backup
    arquivos_backup = []
    for arquivo in diretorio_backup.iterdir():
        if arquivo.is_file() and "backup" in arquivo.name:
            arquivos_backup.append(arquivo)

    # Ordenar por data de modificação (mais recente primeiro)
    arquivos_backup.sort(key=lambda x: x.stat().st_mtime, reverse=True)

    # Determinar quais arquivos remover
    data_limite = datetime.now() - timedelta(days=dias_retencao)
    arquivos_para_remover = []

    for i, arquivo in enumerate(arquivos_backup):
        # Sempre manter o mínimo de backups
        if i < manter_minimo:
            continue

        # Remover se for mais antigo que o limite
        data_modificacao = datetime.fromtimestamp(arquivo.stat().st_mtime)
        if data_modificacao < data_limite:
            arquivos_para_remover.append(arquivo)

    # Remover arquivos
    arquivos_removidos = 0
    espaco_liberado = 0.0

    for arquivo in arquivos_para_remover:
        try:
            tamanho_mb = arquivo.stat().st_size / (1024 * 1024)
            arquivo.unlink()

            # Remover metadados associados se existirem
            arquivo_metadados = arquivo.parent / f"{arquivo.stem}_metadados.json"
            if arquivo_metadados.exists():
                arquivo_metadados.unlink()

            arquivos_removidos += 1
            espaco_liberado += tamanho_mb

            logger.info(f"Backup antigo removido: {arquivo}")

        except Exception as e:
            log_erro_com_contexto(
                logger, e, "remoção de backup antigo", arquivo=str(arquivo)
            )

    return arquivos_removidos, espaco_liberado


def executar_backup_automatico_modelos(
    diretorio_modelos: str = "modelos",
    diretorio_backup: str = None,
    usar_compressao: bool = True,
    verificar_integridade: bool = True,
    dias_retencao: int = 30,
    manter_minimo: int = 5,
) -> Dict:
    """
    Executa backup automático completo dos modelos.

    Args:
        diretorio_modelos: Diretório onde estão os modelos
        diretorio_backup: Diretório para salvar backups (None usa subpasta)
        usar_compressao: Se deve comprimir os backups
        verificar_integridade: Se deve verificar integridade após backup
        dias_retencao: Dias para manter backups antigos
        manter_minimo: Número mínimo de backups para manter

    Returns:
        Dicionário com resultados do backup
    """
    logger = configurar_logging_script(__name__)

    log_inicio_operacao(
        logger,
        "backup automático de modelos",
        diretorio_modelos=diretorio_modelos,
        compressao=usar_compressao,
        verificar_integridade=verificar_integridade,
    )

    # Configurar diretórios
    dir_modelos = Path(diretorio_modelos)
    if diretorio_backup is None:
        dir_backup = dir_modelos / "backups"
    else:
        dir_backup = Path(diretorio_backup)

    resultados = {
        "inicio": datetime.now(),
        "diretorio_modelos": str(dir_modelos),
        "diretorio_backup": str(dir_backup),
        "modelos_encontrados": 0,
        "backups_criados": 0,
        "backups_verificados": 0,
        "backups_removidos": 0,
        "espaco_backup_mb": 0.0,
        "espaco_liberado_mb": 0.0,
        "erros": [],
        "detalhes_backups": [],
    }

    try:
        # Descobrir modelos para backup
        modelos = descobrir_modelos_para_backup(dir_modelos)
        resultados["modelos_encontrados"] = len(modelos)

        logger.info(f"Encontrados {len(modelos)} modelos para backup")

        # Criar backups
        for modelo in modelos:
            try:
                logger.info(f"Criando backup do modelo: {modelo}")

                caminho_backup, metadados_backup = criar_backup_modelo(
                    modelo, dir_backup, usar_compressao
                )

                # Salvar metadados
                nome_metadados = f"{caminho_backup.stem}_metadados.json"
                caminho_metadados = dir_backup / nome_metadados
                salvar_metadados_backup(metadados_backup, caminho_metadados)

                # Verificar integridade se solicitado
                integridade_ok = True
                if verificar_integridade:
                    integridade_ok = verificar_integridade_backup(
                        caminho_backup, metadados_backup
                    )
                    if integridade_ok:
                        resultados["backups_verificados"] += 1
                        logger.info(f"Integridade verificada: {caminho_backup}")
                    else:
                        erro_msg = (
                            f"Falha na verificação de integridade: {caminho_backup}"
                        )
                        resultados["erros"].append(erro_msg)
                        logger.error(erro_msg)

                # Registrar detalhes do backup
                detalhes = {
                    "modelo_original": str(modelo),
                    "backup_criado": str(caminho_backup),
                    "tamanho_mb": metadados_backup["backup"]["tamanho_mb"],
                    "comprimido": usar_compressao,
                    "integridade_verificada": integridade_ok,
                }
                resultados["detalhes_backups"].append(detalhes)

                resultados["backups_criados"] += 1
                resultados["espaco_backup_mb"] += metadados_backup["backup"][
                    "tamanho_mb"
                ]

            except Exception as e:
                erro_msg = f"Erro ao criar backup de {modelo}: {e}"
                resultados["erros"].append(erro_msg)
                log_erro_com_contexto(logger, e, "backup de modelo", modelo=str(modelo))

        # Limpar backups antigos
        logger.info("Limpando backups antigos")
        backups_removidos, espaco_liberado = limpar_backups_antigos(
            dir_backup, dias_retencao, manter_minimo
        )

        resultados["backups_removidos"] = backups_removidos
        resultados["espaco_liberado_mb"] = espaco_liberado

        # Finalizar
        resultados["fim"] = datetime.now()
        resultados["duracao_segundos"] = (
            resultados["fim"] - resultados["inicio"]
        ).total_seconds()

        log_fim_operacao(
            logger,
            "backup automático de modelos",
            sucesso=len(resultados["erros"]) == 0,
            detalhes=f"{resultados['backups_criados']} backups criados, "
            f"{resultados['backups_removidos']} antigos removidos",
            duracao_segundos=resultados["duracao_segundos"],
        )

    except Exception as e:
        resultados["erros"].append(str(e))
        log_erro_com_contexto(logger, e, "backup automático de modelos")

    return resultados


def gerar_relatorio_backup(resultados: Dict) -> str:
    """
    Gera relatório detalhado do backup de modelos.

    Args:
        resultados: Resultados do backup

    Returns:
        Relatório formatado como string
    """
    relatorio = []
    relatorio.append("=" * 60)
    relatorio.append("RELATÓRIO DE BACKUP AUTOMÁTICO DE MODELOS")
    relatorio.append("=" * 60)

    # Informações gerais
    relatorio.append(f"Data/Hora: {resultados['inicio'].strftime('%Y-%m-%d %H:%M:%S')}")
    if "duracao_segundos" in resultados:
        relatorio.append(f"Duração: {resultados['duracao_segundos']:.2f} segundos")

    relatorio.append(f"Diretório de modelos: {resultados['diretorio_modelos']}")
    relatorio.append(f"Diretório de backup: {resultados['diretorio_backup']}")

    # Resultados do backup
    relatorio.append("\nRESULTADOS DO BACKUP:")
    relatorio.append(f"  Modelos encontrados: {resultados['modelos_encontrados']}")
    relatorio.append(f"  Backups criados: {resultados['backups_criados']}")
    relatorio.append(f"  Backups verificados: {resultados['backups_verificados']}")
    relatorio.append(
        f"  Espaço usado para backup: {resultados['espaco_backup_mb']:.2f} MB"
    )

    # Limpeza de backups antigos
    relatorio.append("\nLIMPEZA DE BACKUPS ANTIGOS:")
    relatorio.append(f"  Backups antigos removidos: {resultados['backups_removidos']}")
    relatorio.append(f"  Espaço liberado: {resultados['espaco_liberado_mb']:.2f} MB")

    # Detalhes dos backups criados
    if resultados.get("detalhes_backups"):
        relatorio.append("\nDETALHES DOS BACKUPS CRIADOS:")
        relatorio.append(
            "Modelo Original                           Tamanho (MB)  Verificado"
        )
        relatorio.append("-" * 70)

        for detalhe in resultados["detalhes_backups"]:
            modelo_nome = Path(detalhe["modelo_original"]).name[:35]
            verificado = "✓" if detalhe["integridade_verificada"] else "✗"
            relatorio.append(
                f"{modelo_nome:<35} {detalhe['tamanho_mb']:>11.2f}  {verificado:>9}"
            )

    # Erros
    if resultados["erros"]:
        relatorio.append("\nERROS ENCONTRADOS:")
        for erro in resultados["erros"]:
            relatorio.append(f"  - {erro}")

    relatorio.append("\n" + "=" * 60)

    return "\n".join(relatorio)


def main():
    """Função principal do script de backup."""
    parser = argparse.ArgumentParser(
        description="Backup automático de modelos do sistema POC Fábrica de Bolos ML"
    )

    parser.add_argument(
        "--modelos",
        default="modelos",
        help="Diretório onde estão os modelos (padrão: modelos)",
    )

    parser.add_argument(
        "--destino",
        help="Diretório de destino para backups (padrão: modelos/backups)",
    )

    parser.add_argument(
        "--sem-compressao",
        action="store_true",
        help="Desabilitar compressão dos backups",
    )

    parser.add_argument(
        "--sem-verificacao",
        action="store_true",
        help="Pular verificação de integridade",
    )

    parser.add_argument(
        "--dias-retencao",
        type=int,
        default=30,
        help="Dias para manter backups antigos (padrão: 30)",
    )

    parser.add_argument(
        "--manter-minimo",
        type=int,
        default=5,
        help="Número mínimo de backups para manter (padrão: 5)",
    )

    parser.add_argument(
        "--salvar-relatorio", action="store_true", help="Salvar relatório em arquivo"
    )

    args = parser.parse_args()

    print("=== Backup Automático de Modelos - POC Fábrica de Bolos ML ===")
    print(f"Iniciando backup em {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")

    # Executar backup
    resultados = executar_backup_automatico_modelos(
        diretorio_modelos=args.modelos,
        diretorio_backup=args.destino,
        usar_compressao=not args.sem_compressao,
        verificar_integridade=not args.sem_verificacao,
        dias_retencao=args.dias_retencao,
        manter_minimo=args.manter_minimo,
    )

    # Exibir resultados
    print(f"\nBackup concluído:")
    print(f"  Modelos encontrados: {resultados['modelos_encontrados']}")
    print(f"  Backups criados: {resultados['backups_criados']}")
    print(f"  Espaço usado: {resultados['espaco_backup_mb']:.2f} MB")
    print(f"  Backups antigos removidos: {resultados['backups_removidos']}")

    if resultados["erros"]:
        print(f"  Erros encontrados: {len(resultados['erros'])}")
        for erro in resultados["erros"]:
            print(f"    - {erro}")

    # Gerar e exibir relatório
    relatorio = gerar_relatorio_backup(resultados)

    if args.salvar_relatorio:
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        nome_arquivo = f"relatorio_backup_modelos_{timestamp}.txt"
        caminho_arquivo = Path("logs") / nome_arquivo

        try:
            with open(caminho_arquivo, "w", encoding="utf-8") as f:
                f.write(relatorio)
            print(f"\nRelatório salvo em: {caminho_arquivo}")
        except Exception as e:
            print(f"Erro ao salvar relatório: {e}")
    else:
        print("\n" + relatorio)

    # Código de saída
    return 0 if not resultados["erros"] else 1


if __name__ == "__main__":
    exit_code = main()
    sys.exit(exit_code)
