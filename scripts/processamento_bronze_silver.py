"""
Script de processamento Bronze → Silver para o sistema de fábrica de bolos.

Este script integra limpeza e enriquecimento de dados, implementa validação
de qualidade dos dados processados e garante preservação de integridade dos dados.

Requisitos atendidos: 2.2, 2.5
"""

import pandas as pd
import numpy as np
import os
import sys
from datetime import datetime
from typing import Dict, List, Tuple, Optional, Any
import logging

# Adicionar o diretório raiz ao path para importar módulos
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from scripts.limpeza_dados import LimpadorDados
from scripts.enriquecimento_dados import EnriquecedorDados
from utils.logging_utils import (
    configurar_logging_script,
    log_inicio_operacao,
    log_fim_operacao,
    log_erro_com_contexto,
)

# Configurar logging usando o novo sistema
logger = configurar_logging_script(__name__, console_output=True)


class ProcessadorBronzeSilver:
    """
    Classe responsável pelo processamento integrado Bronze → Silver.

    Integra limpeza e enriquecimento de dados, implementa validação de qualidade
    e garante preservação de integridade dos dados.
    """

    def __init__(self):
        """Inicializa o processador Bronze → Silver."""
        self.limpador = LimpadorDados()
        self.enriquecedor = EnriquecedorDados()

        # Caminhos dos arquivos
        self.caminhos = {
            "bronze": {
                "vendas": "dados/bronze/vendas_diarias.csv",
                "custos": "dados/bronze/custos_producao.csv",
            },
            "silver": {
                "vendas_limpas": "dados/silver/vendas_limpas.csv",
                "custos_limpos": "dados/silver/custos_limpos.csv",
                "vendas_enriquecidas": "dados/silver/vendas_enriquecidas.csv",
                "custos_enriquecidos": "dados/silver/custos_enriquecidos.csv",
            },
        }

        logger.info("ProcessadorBronzeSilver inicializado")

    def validar_arquivos_entrada(self) -> bool:
        """
        Valida se os arquivos de entrada da camada Bronze existem.

        Returns:
            True se todos os arquivos existem, False caso contrário
        """
        logger.info("Validando arquivos de entrada da camada Bronze...")

        arquivos_faltando = []

        for tipo, caminho in self.caminhos["bronze"].items():
            if not os.path.exists(caminho):
                arquivos_faltando.append(caminho)
                logger.error(f"Arquivo não encontrado: {caminho}")

        if arquivos_faltando:
            logger.error(f"Arquivos faltando na camada Bronze: {arquivos_faltando}")
            return False

        logger.info("Todos os arquivos de entrada foram encontrados")
        return True

    def carregar_dados_bronze(self) -> Tuple[pd.DataFrame, pd.DataFrame]:
        """
        Carrega dados da camada Bronze.

        Returns:
            Tupla (df_vendas, df_custos)
        """
        logger.info("Carregando dados da camada Bronze...")

        try:
            df_vendas = pd.read_csv(self.caminhos["bronze"]["vendas"])
            df_custos = pd.read_csv(self.caminhos["bronze"]["custos"])

            logger.info(
                f"Dados carregados - Vendas: {len(df_vendas)} registros, Custos: {len(df_custos)} registros"
            )

            return df_vendas, df_custos

        except Exception as e:
            logger.error(f"Erro ao carregar dados da camada Bronze: {str(e)}")
            raise

    def validar_integridade_dados(
        self, df: pd.DataFrame, nome_dataset: str
    ) -> Dict[str, Any]:
        """
        Valida a integridade dos dados carregados.

        Args:
            df: DataFrame a ser validado
            nome_dataset: Nome do dataset para logging

        Returns:
            Dicionário com métricas de integridade
        """
        logger.info(f"Validando integridade dos dados: {nome_dataset}")

        integridade = {
            "nome_dataset": nome_dataset,
            "total_registros": len(df),
            "total_colunas": len(df.columns),
            "colunas": list(df.columns),
            "tipos_dados": df.dtypes.to_dict(),
            "valores_ausentes": df.isnull().sum().to_dict(),
            "total_valores_ausentes": df.isnull().sum().sum(),
            "registros_duplicados": df.duplicated().sum(),
            "periodo_dados": None,
            "validacao_passou": True,
            "erros": [],
        }

        # Validar período de dados se houver coluna de data
        if "data" in df.columns:
            try:
                df_temp = df.copy()
                df_temp["data"] = pd.to_datetime(df_temp["data"])
                integridade["periodo_dados"] = {
                    "data_inicio": df_temp["data"].min().strftime("%Y-%m-%d"),
                    "data_fim": df_temp["data"].max().strftime("%Y-%m-%d"),
                    "dias_unicos": df_temp["data"].nunique(),
                }
            except Exception as e:
                integridade["erros"].append(f"Erro ao processar datas: {str(e)}")
                integridade["validacao_passou"] = False

        # Validar se há dados suficientes
        if len(df) == 0:
            integridade["erros"].append("Dataset vazio")
            integridade["validacao_passou"] = False

        # Log dos resultados
        if integridade["validacao_passou"]:
            logger.info(f"Integridade validada para {nome_dataset}")
            logger.info(f"  - Registros: {integridade['total_registros']}")
            logger.info(f"  - Colunas: {integridade['total_colunas']}")
            logger.info(
                f"  - Valores ausentes: {integridade['total_valores_ausentes']}"
            )
            logger.info(f"  - Duplicados: {integridade['registros_duplicados']}")
        else:
            logger.error(
                f"Problemas de integridade encontrados em {nome_dataset}: {integridade['erros']}"
            )

        return integridade

    def processar_limpeza(
        self, df_vendas: pd.DataFrame, df_custos: pd.DataFrame
    ) -> Tuple[pd.DataFrame, pd.DataFrame, Dict, Dict]:
        """
        Aplica limpeza nos dados Bronze.

        Args:
            df_vendas: DataFrame de vendas
            df_custos: DataFrame de custos

        Returns:
            Tupla (df_vendas_limpo, df_custos_limpo, relatorio_vendas, relatorio_custos)
        """
        logger.info("Iniciando processo de limpeza dos dados...")

        # Limpar dados de vendas
        logger.info("Limpando dados de vendas...")
        df_vendas_limpo = self.limpador.limpar_dataset_vendas(df_vendas)
        relatorio_vendas = self.limpador.gerar_relatorio_qualidade(
            df_vendas, df_vendas_limpo, "vendas"
        )

        # Limpar dados de custos
        logger.info("Limpando dados de custos...")
        df_custos_limpo = self.limpador.limpar_dataset_custos(df_custos)
        relatorio_custos = self.limpador.gerar_relatorio_qualidade(
            df_custos, df_custos_limpo, "custos"
        )

        logger.info("Processo de limpeza concluído")

        return df_vendas_limpo, df_custos_limpo, relatorio_vendas, relatorio_custos

    def processar_enriquecimento(
        self, df_vendas_limpo: pd.DataFrame, df_custos_limpo: pd.DataFrame
    ) -> Tuple[pd.DataFrame, pd.DataFrame, Dict, Dict]:
        """
        Aplica enriquecimento nos dados limpos.

        Args:
            df_vendas_limpo: DataFrame de vendas limpo
            df_custos_limpo: DataFrame de custos limpo

        Returns:
            Tupla (df_vendas_enriquecido, df_custos_enriquecido, relatorio_vendas, relatorio_custos)
        """
        logger.info("Iniciando processo de enriquecimento dos dados...")

        # Enriquecer dados de vendas
        logger.info("Enriquecendo dados de vendas...")
        df_vendas_enriquecido = self.enriquecedor.enriquecer_dados_vendas(
            df_vendas_limpo
        )
        relatorio_vendas = self.enriquecedor.gerar_relatorio_enriquecimento(
            df_vendas_limpo, df_vendas_enriquecido, "vendas"
        )

        # Enriquecer dados de custos
        logger.info("Enriquecendo dados de custos...")
        df_custos_enriquecido = self.enriquecedor.enriquecer_dados_custos(
            df_custos_limpo
        )
        relatorio_custos = self.enriquecedor.gerar_relatorio_enriquecimento(
            df_custos_limpo, df_custos_enriquecido, "custos"
        )

        logger.info("Processo de enriquecimento concluído")

        return (
            df_vendas_enriquecido,
            df_custos_enriquecido,
            relatorio_vendas,
            relatorio_custos,
        )

    def validar_qualidade_dados_processados(
        self, df_vendas_enriquecido: pd.DataFrame, df_custos_enriquecido: pd.DataFrame
    ) -> Dict[str, Any]:
        """
        Implementa validação de qualidade dos dados processados.

        Args:
            df_vendas_enriquecido: DataFrame de vendas enriquecido
            df_custos_enriquecido: DataFrame de custos enriquecido

        Returns:
            Dicionário com resultados da validação de qualidade
        """
        logger.info("Validando qualidade dos dados processados...")

        validacao = {
            "timestamp": datetime.now().isoformat(),
            "vendas": {},
            "custos": {},
            "validacao_geral": True,
            "erros_criticos": [],
            "avisos": [],
        }

        # Validar dados de vendas
        logger.info("Validando qualidade dos dados de vendas...")

        # Verificar colunas obrigatórias de vendas
        colunas_obrigatorias_vendas = [
            "data",
            "tipo_bolo",
            "quantidade_vendida",
            "preco_unitario",
            "receita_total",
            "mes",
            "dia_semana",
            "eh_feriado",
            "eh_fim_semana",
        ]

        colunas_faltando_vendas = [
            col
            for col in colunas_obrigatorias_vendas
            if col not in df_vendas_enriquecido.columns
        ]
        if colunas_faltando_vendas:
            validacao["erros_criticos"].append(
                f"Colunas faltando em vendas: {colunas_faltando_vendas}"
            )
            validacao["validacao_geral"] = False

        # Verificar integridade dos dados de vendas
        validacao["vendas"] = {
            "total_registros": len(df_vendas_enriquecido),
            "valores_ausentes": df_vendas_enriquecido.isnull().sum().sum(),
            "receita_total_valida": (
                (df_vendas_enriquecido["receita_total"] >= 0).all()
                if "receita_total" in df_vendas_enriquecido.columns
                else False
            ),
            "datas_validas": True,
            "tipos_bolo_validos": True,
        }

        # Validar datas
        try:
            df_vendas_enriquecido["data"] = pd.to_datetime(
                df_vendas_enriquecido["data"]
            )
            if df_vendas_enriquecido["data"].isnull().any():
                validacao["vendas"]["datas_validas"] = False
                validacao["avisos"].append("Datas inválidas encontradas em vendas")
        except:
            validacao["vendas"]["datas_validas"] = False
            validacao["erros_criticos"].append("Erro ao processar datas em vendas")
            validacao["validacao_geral"] = False

        # Validar tipos de bolo
        if "tipo_bolo" in df_vendas_enriquecido.columns:
            tipos_validos = [
                "chocolate",
                "baunilha",
                "morango",
                "cenoura",
                "coco",
                "limao",
            ]
            tipos_invalidos = set(df_vendas_enriquecido["tipo_bolo"].unique()) - set(
                tipos_validos
            )
            if tipos_invalidos:
                validacao["vendas"]["tipos_bolo_validos"] = False
                validacao["avisos"].append(
                    f"Tipos de bolo inválidos em vendas: {tipos_invalidos}"
                )

        # Validar dados de custos
        logger.info("Validando qualidade dos dados de custos...")

        # Verificar colunas obrigatórias de custos
        colunas_obrigatorias_custos = [
            "data",
            "custo_ingredientes",
            "custo_mao_obra",
            "custo_energia",
            "custo_logistica",
            "custo_total",
            "mes",
            "dia_semana",
            "eh_feriado",
            "eh_fim_semana",
        ]

        colunas_faltando_custos = [
            col
            for col in colunas_obrigatorias_custos
            if col not in df_custos_enriquecido.columns
        ]
        if colunas_faltando_custos:
            validacao["erros_criticos"].append(
                f"Colunas faltando em custos: {colunas_faltando_custos}"
            )
            validacao["validacao_geral"] = False

        # Verificar integridade dos dados de custos
        validacao["custos"] = {
            "total_registros": len(df_custos_enriquecido),
            "valores_ausentes": df_custos_enriquecido.isnull().sum().sum(),
            "custos_positivos": True,
            "custo_total_valido": True,
            "datas_validas": True,
        }

        # Validar custos positivos
        colunas_custo = [
            "custo_ingredientes",
            "custo_mao_obra",
            "custo_energia",
            "custo_logistica",
        ]
        for coluna in colunas_custo:
            if coluna in df_custos_enriquecido.columns:
                if (df_custos_enriquecido[coluna] < 0).any():
                    validacao["custos"]["custos_positivos"] = False
                    validacao["avisos"].append(
                        f"Custos negativos encontrados em {coluna}"
                    )

        # Validar custo total
        if "custo_total" in df_custos_enriquecido.columns:
            # Verificar se custo_total é a soma das partes
            colunas_existentes = [
                col for col in colunas_custo if col in df_custos_enriquecido.columns
            ]
            if colunas_existentes:
                soma_calculada = df_custos_enriquecido[colunas_existentes].sum(axis=1)
                diferenca = abs(df_custos_enriquecido["custo_total"] - soma_calculada)
                if (diferenca > 0.01).any():  # Tolerância de 1 centavo
                    validacao["custos"]["custo_total_valido"] = False
                    validacao["avisos"].append(
                        "Inconsistências no cálculo de custo_total"
                    )

        # Validar datas em custos
        try:
            df_custos_enriquecido["data"] = pd.to_datetime(
                df_custos_enriquecido["data"]
            )
            if df_custos_enriquecido["data"].isnull().any():
                validacao["custos"]["datas_validas"] = False
                validacao["avisos"].append("Datas inválidas encontradas em custos")
        except:
            validacao["custos"]["datas_validas"] = False
            validacao["erros_criticos"].append("Erro ao processar datas em custos")
            validacao["validacao_geral"] = False

        # Log dos resultados
        if validacao["validacao_geral"]:
            logger.info("Validação de qualidade passou com sucesso")
            if validacao["avisos"]:
                logger.warning(f"Avisos encontrados: {validacao['avisos']}")
        else:
            logger.error(
                f"Validação de qualidade falhou. Erros críticos: {validacao['erros_criticos']}"
            )

        return validacao

    def salvar_dados_silver(
        self,
        df_vendas_limpo: pd.DataFrame,
        df_custos_limpo: pd.DataFrame,
        df_vendas_enriquecido: pd.DataFrame,
        df_custos_enriquecido: pd.DataFrame,
    ) -> bool:
        """
        Salva os dados processados na camada Silver.

        Args:
            df_vendas_limpo: DataFrame de vendas limpo
            df_custos_limpo: DataFrame de custos limpo
            df_vendas_enriquecido: DataFrame de vendas enriquecido
            df_custos_enriquecido: DataFrame de custos enriquecido

        Returns:
            True se salvou com sucesso, False caso contrário
        """
        logger.info("Salvando dados processados na camada Silver...")

        try:
            # Criar diretório se não existir
            os.makedirs("dados/silver", exist_ok=True)

            # Salvar dados limpos
            df_vendas_limpo.to_csv(
                self.caminhos["silver"]["vendas_limpas"], index=False
            )
            df_custos_limpo.to_csv(
                self.caminhos["silver"]["custos_limpos"], index=False
            )

            # Salvar dados enriquecidos
            df_vendas_enriquecido.to_csv(
                self.caminhos["silver"]["vendas_enriquecidas"], index=False
            )
            df_custos_enriquecido.to_csv(
                self.caminhos["silver"]["custos_enriquecidos"], index=False
            )

            logger.info("Dados salvos com sucesso na camada Silver")
            logger.info(f"  - Vendas limpas: {len(df_vendas_limpo)} registros")
            logger.info(f"  - Custos limpos: {len(df_custos_limpo)} registros")
            logger.info(
                f"  - Vendas enriquecidas: {len(df_vendas_enriquecido)} registros"
            )
            logger.info(
                f"  - Custos enriquecidos: {len(df_custos_enriquecido)} registros"
            )

            return True

        except Exception as e:
            logger.error(f"Erro ao salvar dados na camada Silver: {str(e)}")
            return False

    def gerar_relatorio_processamento(
        self,
        integridade_bronze: Dict,
        validacao_silver: Dict,
        relatorios_limpeza: Dict,
        relatorios_enriquecimento: Dict,
    ) -> Dict[str, Any]:
        """
        Gera relatório completo do processamento Bronze → Silver.

        Args:
            integridade_bronze: Relatório de integridade dos dados Bronze
            validacao_silver: Relatório de validação dos dados Silver
            relatorios_limpeza: Relatórios de limpeza
            relatorios_enriquecimento: Relatórios de enriquecimento

        Returns:
            Dicionário com relatório completo
        """
        relatorio = {
            "timestamp": datetime.now().isoformat(),
            "processamento_sucesso": validacao_silver["validacao_geral"],
            "integridade_bronze": integridade_bronze,
            "validacao_silver": validacao_silver,
            "limpeza": relatorios_limpeza,
            "enriquecimento": relatorios_enriquecimento,
            "resumo": {
                "registros_processados": {
                    "vendas": validacao_silver["vendas"]["total_registros"],
                    "custos": validacao_silver["custos"]["total_registros"],
                },
                "qualidade_dados": validacao_silver["validacao_geral"],
                "erros_criticos": len(validacao_silver["erros_criticos"]),
                "avisos": len(validacao_silver["avisos"]),
            },
        }

        logger.info("Relatório de processamento gerado")
        logger.info(
            f"  - Processamento bem-sucedido: {relatorio['processamento_sucesso']}"
        )
        logger.info(
            f"  - Registros processados - Vendas: {relatorio['resumo']['registros_processados']['vendas']}, Custos: {relatorio['resumo']['registros_processados']['custos']}"
        )
        logger.info(f"  - Erros críticos: {relatorio['resumo']['erros_criticos']}")
        logger.info(f"  - Avisos: {relatorio['resumo']['avisos']}")

        return relatorio

    def executar_processamento_completo(self) -> Dict[str, Any]:
        """
        Executa o processamento completo Bronze → Silver.

        Returns:
            Dicionário com resultados do processamento
        """
        logger.info("=== INICIANDO PROCESSAMENTO BRONZE → SILVER ===")

        try:
            # 1. Validar arquivos de entrada
            if not self.validar_arquivos_entrada():
                raise FileNotFoundError("Arquivos de entrada não encontrados")

            # 2. Carregar dados Bronze
            df_vendas_bronze, df_custos_bronze = self.carregar_dados_bronze()

            # 3. Validar integridade dos dados Bronze
            integridade_vendas = self.validar_integridade_dados(
                df_vendas_bronze, "vendas_bronze"
            )
            integridade_custos = self.validar_integridade_dados(
                df_custos_bronze, "custos_bronze"
            )

            integridade_bronze = {
                "vendas": integridade_vendas,
                "custos": integridade_custos,
            }

            # 4. Processar limpeza
            (
                df_vendas_limpo,
                df_custos_limpo,
                relatorio_limpeza_vendas,
                relatorio_limpeza_custos,
            ) = self.processar_limpeza(df_vendas_bronze, df_custos_bronze)

            relatorios_limpeza = {
                "vendas": relatorio_limpeza_vendas,
                "custos": relatorio_limpeza_custos,
            }

            # 5. Processar enriquecimento
            (
                df_vendas_enriquecido,
                df_custos_enriquecido,
                relatorio_enriq_vendas,
                relatorio_enriq_custos,
            ) = self.processar_enriquecimento(df_vendas_limpo, df_custos_limpo)

            relatorios_enriquecimento = {
                "vendas": relatorio_enriq_vendas,
                "custos": relatorio_enriq_custos,
            }

            # 6. Validar qualidade dos dados processados
            validacao_silver = self.validar_qualidade_dados_processados(
                df_vendas_enriquecido, df_custos_enriquecido
            )

            # 7. Salvar dados na camada Silver
            sucesso_salvamento = self.salvar_dados_silver(
                df_vendas_limpo,
                df_custos_limpo,
                df_vendas_enriquecido,
                df_custos_enriquecido,
            )

            if not sucesso_salvamento:
                raise Exception("Falha ao salvar dados na camada Silver")

            # 8. Gerar relatório final
            relatorio_final = self.gerar_relatorio_processamento(
                integridade_bronze,
                validacao_silver,
                relatorios_limpeza,
                relatorios_enriquecimento,
            )

            logger.info("=== PROCESSAMENTO BRONZE → SILVER CONCLUÍDO COM SUCESSO ===")

            return {
                "sucesso": True,
                "relatorio": relatorio_final,
                "dados_processados": {
                    "vendas_enriquecidas": df_vendas_enriquecido,
                    "custos_enriquecidos": df_custos_enriquecido,
                },
            }

        except Exception as e:
            logger.error(f"Erro durante processamento Bronze → Silver: {str(e)}")
            return {"sucesso": False, "erro": str(e), "relatorio": None}


def main():
    """
    Função principal para executar o processamento Bronze → Silver.
    """
    # Criar diretório de logs se não existir
    os.makedirs("logs", exist_ok=True)

    # Inicializar processador
    processador = ProcessadorBronzeSilver()

    # Executar processamento
    resultado = processador.executar_processamento_completo()

    if resultado["sucesso"]:
        print("✅ Processamento Bronze → Silver concluído com sucesso!")
        print(f"📊 Registros processados:")
        print(
            f"   - Vendas: {resultado['relatorio']['resumo']['registros_processados']['vendas']}"
        )
        print(
            f"   - Custos: {resultado['relatorio']['resumo']['registros_processados']['custos']}"
        )

        if resultado["relatorio"]["resumo"]["avisos"] > 0:
            print(f"⚠️  Avisos: {resultado['relatorio']['resumo']['avisos']}")

    else:
        print("❌ Processamento Bronze → Silver falhou!")
        print(f"Erro: {resultado['erro']}")
        return 1

    return 0


if __name__ == "__main__":
    exit(main())
