"""
Módulo de enriquecimento de dados para o sistema de fábrica de bolos.

Este módulo implementa funcionalidades para:
- Criar features temporais (mês, dia_semana, dia_ano)
- Adicionar indicadores de feriados e fins de semana
- Implementar cálculo de receita total por registro
"""

import pandas as pd
import numpy as np
from datetime import datetime, date
from typing import Dict, List, Tuple, Optional
import logging
import sys
import os

# Adicionar o diretório raiz ao path para importar utils
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from utils.feriados_brasileiros import FeriadosBrasileiros

# Configurar logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class EnriquecedorDados:
    """
    Classe responsável pelo enriquecimento de dados da fábrica de bolos.

    Adiciona features temporais, indicadores de feriados e cálculos de receita.
    """

    def __init__(self):
        """Inicializa o enriquecedor de dados."""
        self.feriados_brasileiros = FeriadosBrasileiros()
        logger.info("EnriquecedorDados inicializado")

    def criar_features_temporais(
        self, df: pd.DataFrame, coluna_data: str = "data"
    ) -> pd.DataFrame:
        """
        Cria features temporais a partir da coluna de data.

        Args:
            df: DataFrame com dados
            coluna_data: Nome da coluna de data

        Returns:
            DataFrame com features temporais adicionadas
        """
        logger.info("Criando features temporais...")

        df_enriquecido = df.copy()

        # Garantir que a coluna de data está no formato datetime
        if not pd.api.types.is_datetime64_any_dtype(df_enriquecido[coluna_data]):
            df_enriquecido[coluna_data] = pd.to_datetime(df_enriquecido[coluna_data])

        # Extrair features temporais
        df_enriquecido["mes"] = df_enriquecido[coluna_data].dt.month
        df_enriquecido["dia_semana"] = df_enriquecido[
            coluna_data
        ].dt.dayofweek  # 0 = segunda, 6 = domingo
        df_enriquecido["dia_ano"] = df_enriquecido[coluna_data].dt.dayofyear
        df_enriquecido["ano"] = df_enriquecido[coluna_data].dt.year
        df_enriquecido["trimestre"] = df_enriquecido[coluna_data].dt.quarter
        df_enriquecido["semana_ano"] = df_enriquecido[coluna_data].dt.isocalendar().week

        logger.info(
            f"Features temporais criadas: mes, dia_semana, dia_ano, ano, trimestre, semana_ano"
        )

        return df_enriquecido

    def adicionar_indicadores_feriados_fins_semana(
        self, df: pd.DataFrame, coluna_data: str = "data"
    ) -> pd.DataFrame:
        """
        Adiciona indicadores de feriados brasileiros e fins de semana.

        Args:
            df: DataFrame com dados
            coluna_data: Nome da coluna de data

        Returns:
            DataFrame com indicadores adicionados
        """
        logger.info("Adicionando indicadores de feriados e fins de semana...")

        df_enriquecido = df.copy()

        # Garantir que a coluna de data está no formato datetime
        if not pd.api.types.is_datetime64_any_dtype(df_enriquecido[coluna_data]):
            df_enriquecido[coluna_data] = pd.to_datetime(df_enriquecido[coluna_data])

        # Converter para date objects para usar com FeriadosBrasileiros
        datas_date = df_enriquecido[coluna_data].dt.date

        # Adicionar indicadores
        df_enriquecido["eh_feriado"] = datas_date.apply(
            self.feriados_brasileiros.eh_feriado
        )
        df_enriquecido["eh_fim_semana"] = datas_date.apply(
            self.feriados_brasileiros.eh_fim_de_semana
        )
        df_enriquecido["eh_dezembro"] = datas_date.apply(
            self.feriados_brasileiros.eh_dezembro
        )

        # Adicionar nome do feriado quando aplicável
        def obter_nome_feriado(data_obj):
            """
            Obtém o nome do feriado para uma data específica.

            Args:
                data_obj: Data para verificar se é feriado

            Returns:
                Nome do feriado se a data for feriado, None caso contrário
            """
            if self.feriados_brasileiros.eh_feriado(data_obj):
                feriados_ano = self.feriados_brasileiros.obter_todos_feriados(
                    data_obj.year
                )
                return feriados_ano.get(data_obj)
            return None

        df_enriquecido["nome_feriado"] = datas_date.apply(obter_nome_feriado)

        # Tratar valores None na coluna nome_feriado para evitar problemas de interpretação
        # Usar "Não é feriado" em vez de string vazia para evitar interpretação como NaN
        df_enriquecido["nome_feriado"] = df_enriquecido["nome_feriado"].fillna(
            "Não é feriado"
        )

        # Estatísticas dos indicadores
        total_feriados = df_enriquecido["eh_feriado"].sum()
        total_fins_semana = df_enriquecido["eh_fim_semana"].sum()
        total_dezembro = df_enriquecido["eh_dezembro"].sum()

        logger.info(f"Indicadores adicionados:")
        logger.info(f"  - Feriados: {total_feriados} registros")
        logger.info(f"  - Fins de semana: {total_fins_semana} registros")
        logger.info(f"  - Dezembro: {total_dezembro} registros")

        return df_enriquecido

    def calcular_receita_total(
        self,
        df: pd.DataFrame,
        coluna_quantidade: str = "quantidade_vendida",
        coluna_preco: str = "preco_unitario",
    ) -> pd.DataFrame:
        """
        Calcula a receita total por registro (quantidade × preço unitário).

        Args:
            df: DataFrame com dados de vendas
            coluna_quantidade: Nome da coluna de quantidade vendida
            coluna_preco: Nome da coluna de preço unitário

        Returns:
            DataFrame com receita total calculada
        """
        logger.info("Calculando receita total por registro...")

        df_enriquecido = df.copy()

        # Validar se as colunas existem
        if coluna_quantidade not in df_enriquecido.columns:
            raise ValueError(
                f"Coluna '{coluna_quantidade}' não encontrada no DataFrame"
            )

        if coluna_preco not in df_enriquecido.columns:
            raise ValueError(f"Coluna '{coluna_preco}' não encontrada no DataFrame")

        # Calcular receita total
        df_enriquecido["receita_total"] = (
            df_enriquecido[coluna_quantidade] * df_enriquecido[coluna_preco]
        )

        # Estatísticas da receita
        receita_media = df_enriquecido["receita_total"].mean()
        receita_total_geral = df_enriquecido["receita_total"].sum()

        logger.info(f"Receita total calculada:")
        logger.info(f"  - Receita média por registro: R$ {receita_media:.2f}")
        logger.info(f"  - Receita total geral: R$ {receita_total_geral:.2f}")

        return df_enriquecido

    def enriquecer_dados_vendas(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Aplica enriquecimento completo nos dados de vendas.

        Args:
            df: DataFrame de vendas limpo

        Returns:
            DataFrame enriquecido com todas as features
        """
        logger.info("Iniciando enriquecimento completo dos dados de vendas")

        df_enriquecido = df.copy()

        # 1. Criar features temporais
        df_enriquecido = self.criar_features_temporais(df_enriquecido)

        # 2. Adicionar indicadores de feriados e fins de semana
        df_enriquecido = self.adicionar_indicadores_feriados_fins_semana(df_enriquecido)

        # 3. Calcular receita total
        df_enriquecido = self.calcular_receita_total(df_enriquecido)

        logger.info(
            f"Enriquecimento concluído. Dataset final: {len(df_enriquecido)} registros"
        )
        logger.info(
            f"Colunas adicionadas: {set(df_enriquecido.columns) - set(df.columns)}"
        )

        return df_enriquecido

    def enriquecer_dados_custos(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Aplica enriquecimento nos dados de custos (apenas features temporais e indicadores).

        Args:
            df: DataFrame de custos limpo

        Returns:
            DataFrame enriquecido com features temporais e indicadores
        """
        logger.info("Iniciando enriquecimento dos dados de custos")

        df_enriquecido = df.copy()

        # 1. Criar features temporais
        df_enriquecido = self.criar_features_temporais(df_enriquecido)

        # 2. Adicionar indicadores de feriados e fins de semana
        df_enriquecido = self.adicionar_indicadores_feriados_fins_semana(df_enriquecido)

        # 3. Calcular custo total diário
        colunas_custo = [
            "custo_ingredientes",
            "custo_mao_obra",
            "custo_energia",
            "custo_logistica",
        ]
        colunas_existentes = [
            col for col in colunas_custo if col in df_enriquecido.columns
        ]

        if colunas_existentes:
            df_enriquecido["custo_total"] = df_enriquecido[colunas_existentes].sum(
                axis=1
            )

            custo_medio = df_enriquecido["custo_total"].mean()
            custo_total_geral = df_enriquecido["custo_total"].sum()

            logger.info(f"Custo total calculado:")
            logger.info(f"  - Custo médio diário: R$ {custo_medio:.2f}")
            logger.info(f"  - Custo total geral: R$ {custo_total_geral:.2f}")

        logger.info(
            f"Enriquecimento de custos concluído. Dataset final: {len(df_enriquecido)} registros"
        )
        logger.info(
            f"Colunas adicionadas: {set(df_enriquecido.columns) - set(df.columns)}"
        )

        return df_enriquecido

    def gerar_relatorio_enriquecimento(
        self, df_original: pd.DataFrame, df_enriquecido: pd.DataFrame, tipo_dataset: str
    ) -> Dict:
        """
        Gera relatório do processo de enriquecimento.

        Args:
            df_original: DataFrame original
            df_enriquecido: DataFrame após enriquecimento
            tipo_dataset: 'vendas' ou 'custos'

        Returns:
            Dicionário com métricas do enriquecimento
        """
        relatorio = {
            "tipo_dataset": tipo_dataset,
            "registros_originais": len(df_original),
            "registros_finais": len(df_enriquecido),
            "colunas_originais": len(df_original.columns),
            "colunas_finais": len(df_enriquecido.columns),
            "colunas_adicionadas": list(
                set(df_enriquecido.columns) - set(df_original.columns)
            ),
            "features_temporais": [
                "mes",
                "dia_semana",
                "dia_ano",
                "ano",
                "trimestre",
                "semana_ano",
            ],
            "indicadores": [
                "eh_feriado",
                "eh_fim_semana",
                "eh_dezembro",
                "nome_feriado",
            ],
        }

        if tipo_dataset == "vendas" and "receita_total" in df_enriquecido.columns:
            relatorio["receita_media"] = df_enriquecido["receita_total"].mean()
            relatorio["receita_total"] = df_enriquecido["receita_total"].sum()

        if tipo_dataset == "custos" and "custo_total" in df_enriquecido.columns:
            relatorio["custo_medio"] = df_enriquecido["custo_total"].mean()
            relatorio["custo_total"] = df_enriquecido["custo_total"].sum()

        logger.info(f"Relatório de enriquecimento - {tipo_dataset}:")
        logger.info(
            f"  - Colunas: {relatorio['colunas_originais']} → {relatorio['colunas_finais']}"
        )
        logger.info(f"  - Colunas adicionadas: {len(relatorio['colunas_adicionadas'])}")

        return relatorio


def processar_enriquecimento_bronze_para_silver():
    """
    Função principal para processar enriquecimento de dados Bronze para Silver.
    """
    logger.info("Iniciando processamento de enriquecimento Bronze → Silver")

    try:
        # Inicializar enriquecedor
        enriquecedor = EnriquecedorDados()

        # Carregar dados limpos da camada Silver
        logger.info("Carregando dados limpos da camada Silver...")
        df_vendas_limpo = pd.read_csv("dados/silver/vendas_limpas.csv")
        df_custos_limpo = pd.read_csv("dados/silver/custos_limpos.csv")

        logger.info(
            f"Dados carregados - Vendas: {len(df_vendas_limpo)} registros, Custos: {len(df_custos_limpo)} registros"
        )

        # Enriquecer datasets
        df_vendas_enriquecido = enriquecedor.enriquecer_dados_vendas(df_vendas_limpo)
        df_custos_enriquecido = enriquecedor.enriquecer_dados_custos(df_custos_limpo)

        # Gerar relatórios
        relatorio_vendas = enriquecedor.gerar_relatorio_enriquecimento(
            df_vendas_limpo, df_vendas_enriquecido, "vendas"
        )
        relatorio_custos = enriquecedor.gerar_relatorio_enriquecimento(
            df_custos_limpo, df_custos_enriquecido, "custos"
        )

        # Salvar dados enriquecidos na camada Silver (sobrescrever os limpos)
        logger.info("Salvando dados enriquecidos na camada Silver...")
        df_vendas_enriquecido.to_csv(
            "dados/silver/vendas_enriquecidas.csv", index=False
        )
        df_custos_enriquecido.to_csv(
            "dados/silver/custos_enriquecidos.csv", index=False
        )

        logger.info("Processamento de enriquecimento concluído com sucesso!")

        return {
            "vendas_enriquecidas": df_vendas_enriquecido,
            "custos_enriquecidos": df_custos_enriquecido,
            "relatorio_vendas": relatorio_vendas,
            "relatorio_custos": relatorio_custos,
        }

    except Exception as e:
        logger.error(f"Erro durante processamento de enriquecimento: {str(e)}")
        raise


if __name__ == "__main__":
    # Executar processamento se script for chamado diretamente
    resultado = processar_enriquecimento_bronze_para_silver()
    print("Processamento de enriquecimento concluído!")
