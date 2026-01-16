"""
Módulo de cálculo de custos totais para o sistema de fábrica de bolos.

Este módulo implementa funcionalidades para:
- Implementar soma de todas as categorias de custo
- Criar validação de completude das categorias
- Implementar cálculo de margem de lucro

Requisitos atendidos: 4.1
"""

import pandas as pd
import numpy as np
from datetime import datetime, date
from typing import Dict, List, Tuple, Optional, Any
import logging
import os
import sys

# Configurar logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class CalculadorCustos:
    """
    Classe responsável pelo cálculo de custos totais da fábrica de bolos.

    Implementa soma de categorias de custo, validação de completude e cálculo de margem.
    """

    def __init__(self):
        """Inicializa o calculador de custos."""
        self.categorias_custo = [
            "custo_ingredientes",
            "custo_mao_obra",
            "custo_energia",
            "custo_logistica",
        ]
        logger.info("CalculadorCustos inicializado")

    def validar_completude_categorias(self, df: pd.DataFrame) -> Dict[str, Any]:
        """
        Valida se todas as categorias de custo estão presentes e completas.

        Args:
            df: DataFrame com dados de custos

        Returns:
            Dict com resultado da validação
        """
        logger.info("Validando completude das categorias de custo...")

        resultado = {
            "valido": True,
            "categorias_faltantes": [],
            "categorias_com_nulos": [],
            "categorias_com_negativos": [],
            "total_registros": len(df),
            "registros_completos": 0,
        }

        # Verificar se todas as categorias estão presentes
        for categoria in self.categorias_custo:
            if categoria not in df.columns:
                resultado["categorias_faltantes"].append(categoria)
                resultado["valido"] = False

        if resultado["categorias_faltantes"]:
            logger.warning(f"Categorias faltantes: {resultado['categorias_faltantes']}")
            return resultado

        # Verificar valores nulos
        for categoria in self.categorias_custo:
            if df[categoria].isnull().any():
                resultado["categorias_com_nulos"].append(categoria)
                resultado["valido"] = False

        # Verificar valores negativos
        for categoria in self.categorias_custo:
            if (df[categoria] < 0).any():
                resultado["categorias_com_negativos"].append(categoria)
                resultado["valido"] = False

        # Contar registros completos (sem nulos em nenhuma categoria)
        mask_completo = True
        for categoria in self.categorias_custo:
            mask_completo = mask_completo & df[categoria].notna()

        resultado["registros_completos"] = mask_completo.sum()

        if resultado["categorias_com_nulos"]:
            logger.warning(
                f"Categorias com valores nulos: {resultado['categorias_com_nulos']}"
            )

        if resultado["categorias_com_negativos"]:
            logger.warning(
                f"Categorias com valores negativos: {resultado['categorias_com_negativos']}"
            )

        logger.info(
            f"Validação concluída. Registros completos: {resultado['registros_completos']}/{resultado['total_registros']}"
        )

        return resultado

    def calcular_custo_total(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Calcula o custo total somando todas as categorias de custo.

        Args:
            df: DataFrame com dados de custos por categoria

        Returns:
            DataFrame com coluna custo_total adicionada
        """
        logger.info("Calculando custos totais...")

        # Validar completude antes do cálculo
        validacao = self.validar_completude_categorias(df)
        if not validacao["valido"]:
            raise ValueError(f"Dados incompletos para cálculo de custos: {validacao}")

        # Criar cópia do DataFrame
        df_resultado = df.copy()

        # Calcular custo total
        df_resultado["custo_total"] = 0
        for categoria in self.categorias_custo:
            df_resultado["custo_total"] += df_resultado[categoria]

        logger.info(f"Custo total calculado para {len(df_resultado)} registros")
        logger.info(f"Custo total médio: R$ {df_resultado['custo_total'].mean():.2f}")
        logger.info(f"Custo total mínimo: R$ {df_resultado['custo_total'].min():.2f}")
        logger.info(f"Custo total máximo: R$ {df_resultado['custo_total'].max():.2f}")

        return df_resultado

    def calcular_margem_lucro(
        self,
        df_vendas: pd.DataFrame,
        df_custos: pd.DataFrame,
        coluna_receita: str = "receita_total",
        coluna_data: str = "data",
    ) -> pd.DataFrame:
        """
        Calcula a margem de lucro combinando dados de vendas e custos.

        Args:
            df_vendas: DataFrame com dados de vendas (deve conter receita_total)
            df_custos: DataFrame com dados de custos
            coluna_receita: Nome da coluna de receita
            coluna_data: Nome da coluna de data para merge

        Returns:
            DataFrame com margem de lucro calculada
        """
        logger.info("Calculando margem de lucro...")

        # Validar se as colunas necessárias existem
        if coluna_receita not in df_vendas.columns:
            raise ValueError(
                f"Coluna {coluna_receita} não encontrada nos dados de vendas"
            )

        if coluna_data not in df_vendas.columns or coluna_data not in df_custos.columns:
            raise ValueError(f"Coluna {coluna_data} não encontrada nos dados")

        # Calcular custo total se não existir
        if "custo_total" not in df_custos.columns:
            df_custos = self.calcular_custo_total(df_custos)

        # Fazer merge dos dados por data
        df_resultado = pd.merge(
            df_vendas[[coluna_data, coluna_receita]],
            df_custos[[coluna_data, "custo_total"] + self.categorias_custo],
            on=coluna_data,
            how="inner",
        )

        # Calcular margem de lucro
        df_resultado["margem"] = (
            df_resultado[coluna_receita] - df_resultado["custo_total"]
        )

        # Calcular margem percentual, tratando divisão por zero
        mask_receita_zero = df_resultado[coluna_receita] == 0
        df_resultado["margem_percentual"] = np.where(
            mask_receita_zero,
            0.0,  # Se receita é zero, margem percentual é 0
            (df_resultado["margem"] / df_resultado[coluna_receita] * 100),
        )

        logger.info(f"Margem de lucro calculada para {len(df_resultado)} registros")
        logger.info(f"Margem média: R$ {df_resultado['margem'].mean():.2f}")
        logger.info(
            f"Margem percentual média: {df_resultado['margem_percentual'].mean():.2f}%"
        )

        return df_resultado

    def obter_estatisticas_custos(self, df: pd.DataFrame) -> Dict[str, Any]:
        """
        Calcula estatísticas detalhadas dos custos por categoria.

        Args:
            df: DataFrame com dados de custos

        Returns:
            Dict com estatísticas por categoria
        """
        logger.info("Calculando estatísticas de custos...")

        # Validar completude
        validacao = self.validar_completude_categorias(df)
        if not validacao["valido"]:
            logger.warning("Dados incompletos detectados nas estatísticas")

        estatisticas = {"validacao": validacao, "por_categoria": {}, "custo_total": {}}

        # Estatísticas por categoria
        for categoria in self.categorias_custo:
            if categoria in df.columns:
                estatisticas["por_categoria"][categoria] = {
                    "media": float(df[categoria].mean()),
                    "mediana": float(df[categoria].median()),
                    "desvio_padrao": float(df[categoria].std()),
                    "minimo": float(df[categoria].min()),
                    "maximo": float(df[categoria].max()),
                    "soma_total": float(df[categoria].sum()),
                    "percentil_25": float(df[categoria].quantile(0.25)),
                    "percentil_75": float(df[categoria].quantile(0.75)),
                }

        # Calcular custo total se não existir
        if "custo_total" not in df.columns:
            df = self.calcular_custo_total(df)

        # Estatísticas do custo total
        estatisticas["custo_total"] = {
            "media": float(df["custo_total"].mean()),
            "mediana": float(df["custo_total"].median()),
            "desvio_padrao": float(df["custo_total"].std()),
            "minimo": float(df["custo_total"].min()),
            "maximo": float(df["custo_total"].max()),
            "soma_total": float(df["custo_total"].sum()),
            "percentil_25": float(df["custo_total"].quantile(0.25)),
            "percentil_75": float(df["custo_total"].quantile(0.75)),
        }

        # Calcular participação de cada categoria no custo total
        estatisticas["participacao_percentual"] = {}
        custo_total_medio = df["custo_total"].mean()

        for categoria in self.categorias_custo:
            if categoria in df.columns:
                participacao = (df[categoria].mean() / custo_total_medio) * 100
                estatisticas["participacao_percentual"][categoria] = float(participacao)

        logger.info("Estatísticas de custos calculadas")

        return estatisticas

    def agregar_custos_mensais(
        self, df_custos: pd.DataFrame, coluna_data: str = "data"
    ) -> pd.DataFrame:
        """
        Agrega custos por mês, calculando totais e médias mensais.

        Args:
            df_custos: DataFrame com dados de custos
            coluna_data: Nome da coluna de data

        Returns:
            DataFrame com custos agregados por mês
        """
        logger.info("Agregando custos por mês...")

        # Validar se a coluna de data existe
        if coluna_data not in df_custos.columns:
            raise ValueError(f"Coluna {coluna_data} não encontrada nos dados")

        # Criar cópia e garantir formato datetime
        df = df_custos.copy()
        df[coluna_data] = pd.to_datetime(df[coluna_data])

        # Calcular custo total se não existir
        if "custo_total" not in df.columns:
            df = self.calcular_custo_total(df)

        # Criar coluna de mês (primeiro dia do mês)
        df["mes_inicio"] = df[coluna_data].dt.to_period("M").dt.start_time

        # Agregar por mês
        custos_mensais = (
            df.groupby("mes_inicio")
            .agg(
                {
                    "custo_total": ["sum", "mean", "count"],
                    "custo_ingredientes": ["sum", "mean"],
                    "custo_mao_obra": ["sum", "mean"],
                    "custo_energia": ["sum", "mean"],
                    "custo_logistica": ["sum", "mean"],
                    coluna_data: ["min", "max"],  # Para validação temporal
                }
            )
            .reset_index()
        )

        # Achatar nomes das colunas
        custos_mensais.columns = [
            "_".join(col).strip() if col[1] else col[0]
            for col in custos_mensais.columns.values
        ]

        # Renomear colunas para clareza
        custos_mensais.rename(
            columns={
                "mes_inicio": "data",
                "custo_total_sum": "custo_total_mensal",
                "custo_total_mean": "custo_medio_diario",
                "custo_total_count": "dias_no_mes",
                "custo_ingredientes_sum": "custo_ingredientes_mensal",
                "custo_ingredientes_mean": "custo_ingredientes_medio_diario",
                "custo_mao_obra_sum": "custo_mao_obra_mensal",
                "custo_mao_obra_mean": "custo_mao_obra_medio_diario",
                "custo_energia_sum": "custo_energia_mensal",
                "custo_energia_mean": "custo_energia_medio_diario",
                "custo_logistica_sum": "custo_logistica_mensal",
                "custo_logistica_mean": "custo_logistica_medio_diario",
                f"{coluna_data}_min": "primeiro_dia_mes",
                f"{coluna_data}_max": "ultimo_dia_mes",
            },
            inplace=True,
        )

        # Adicionar informações do mês
        custos_mensais["mes"] = custos_mensais["data"].dt.month
        custos_mensais["ano"] = custos_mensais["data"].dt.year
        custos_mensais["trimestre"] = custos_mensais["data"].dt.quarter

        # Calcular participação percentual de cada categoria no custo total mensal
        for categoria in self.categorias_custo:
            coluna_mensal = f"{categoria}_mensal"
            coluna_participacao = f"{categoria}_participacao_percentual"
            custos_mensais[coluna_participacao] = (
                custos_mensais[coluna_mensal] / custos_mensais["custo_total_mensal"]
            ) * 100

        logger.info(f"Agregação mensal concluída: {len(custos_mensais)} meses")
        logger.info(
            f"Período: {custos_mensais['data'].min()} a {custos_mensais['data'].max()}"
        )
        logger.info(
            f"Custo total médio mensal: R$ {custos_mensais['custo_total_mensal'].mean():.2f}"
        )

        return custos_mensais

    def validar_agregacao_temporal(
        self,
        df_original: pd.DataFrame,
        df_agregado: pd.DataFrame,
        nivel: str = "mensal",
    ) -> Dict[str, Any]:
        """
        Valida se a agregação temporal preserva os totais originais.

        Args:
            df_original: DataFrame original com dados diários
            df_agregado: DataFrame agregado
            nivel: Nível de agregação ('mensal', 'semanal', etc.)

        Returns:
            Dict com resultado da validação
        """
        logger.info(f"Validando agregação temporal ({nivel})...")

        validacao = {
            "nivel": nivel,
            "validacao_passou": True,
            "erros": [],
            "avisos": [],
            "estatisticas": {},
        }

        try:
            # Calcular totais originais
            if "custo_total" not in df_original.columns:
                df_original = self.calcular_custo_total(df_original)

            totais_originais = {}
            for categoria in self.categorias_custo + ["custo_total"]:
                if categoria in df_original.columns:
                    totais_originais[categoria] = df_original[categoria].sum()

            # Calcular totais agregados
            totais_agregados = {}
            for categoria in self.categorias_custo:
                coluna_agregada = f"{categoria}_{nivel}"
                if coluna_agregada in df_agregado.columns:
                    totais_agregados[categoria] = df_agregado[coluna_agregada].sum()

            # Verificar custo total
            if f"custo_total_{nivel}" in df_agregado.columns:
                totais_agregados["custo_total"] = df_agregado[
                    f"custo_total_{nivel}"
                ].sum()

            # Comparar totais
            tolerancia = 0.01  # 1 centavo de tolerância
            for categoria in totais_originais:
                if categoria in totais_agregados:
                    original = totais_originais[categoria]
                    agregado = totais_agregados[categoria]
                    diferenca = abs(original - agregado)

                    if diferenca > tolerancia:
                        validacao["erros"].append(
                            f"Diferença significativa em {categoria}: "
                            f"original={original:.2f}, agregado={agregado:.2f}, "
                            f"diferença={diferenca:.2f}"
                        )
                        validacao["validacao_passou"] = False

                    validacao["estatisticas"][categoria] = {
                        "total_original": float(original),
                        "total_agregado": float(agregado),
                        "diferenca_absoluta": float(diferenca),
                        "diferenca_percentual": float(
                            (diferenca / original * 100) if original != 0 else 0
                        ),
                    }

            # Validar período temporal
            if "data" in df_original.columns and "data" in df_agregado.columns:
                periodo_original = (
                    df_original["data"].min(),
                    df_original["data"].max(),
                )
                periodo_agregado = (
                    df_agregado["data"].min(),
                    df_agregado["data"].max(),
                )

                # Converter para datetime se necessário
                periodo_original = (
                    pd.to_datetime(periodo_original[0]),
                    pd.to_datetime(periodo_original[1]),
                )
                periodo_agregado = (
                    pd.to_datetime(periodo_agregado[0]),
                    pd.to_datetime(periodo_agregado[1]),
                )

                if (
                    periodo_original[0] < periodo_agregado[0]
                    or periodo_original[1] > periodo_agregado[1]
                ):
                    validacao["avisos"].append(
                        f"Período agregado não cobre completamente o período original: "
                        f"original={periodo_original}, agregado={periodo_agregado}"
                    )

                validacao["estatisticas"]["periodo"] = {
                    "original_inicio": periodo_original[0].isoformat(),
                    "original_fim": periodo_original[1].isoformat(),
                    "agregado_inicio": periodo_agregado[0].isoformat(),
                    "agregado_fim": periodo_agregado[1].isoformat(),
                }

            if validacao["validacao_passou"]:
                logger.info("Validação da agregação temporal passou com sucesso")
            else:
                logger.error(f"Validação falhou. Erros: {validacao['erros']}")

            if validacao["avisos"]:
                logger.warning(f"Avisos encontrados: {validacao['avisos']}")

        except Exception as e:
            logger.error(f"Erro durante validação: {str(e)}")
            validacao["erros"].append(f"Erro durante validação: {str(e)}")
            validacao["validacao_passou"] = False

        return validacao

    def calcular_custos_medios_mensais(
        self, df_custos: pd.DataFrame, coluna_data: str = "data"
    ) -> Dict[str, Any]:
        """
        Calcula estatísticas de custos médios mensais.

        Args:
            df_custos: DataFrame com dados de custos
            coluna_data: Nome da coluna de data

        Returns:
            Dict com estatísticas de custos médios mensais
        """
        logger.info("Calculando custos médios mensais...")

        # Agregar custos mensais
        custos_mensais = self.agregar_custos_mensais(df_custos, coluna_data)

        # Calcular estatísticas
        estatisticas = {
            "periodo_analise": {
                "inicio": custos_mensais["data"].min().isoformat(),
                "fim": custos_mensais["data"].max().isoformat(),
                "total_meses": len(custos_mensais),
            },
            "custos_medios_mensais": {},
            "variabilidade": {},
            "sazonalidade": {},
        }

        # Estatísticas por categoria
        for categoria in self.categorias_custo + ["custo_total"]:
            coluna_mensal = f"{categoria}_mensal"
            if coluna_mensal in custos_mensais.columns:
                valores = custos_mensais[coluna_mensal]

                estatisticas["custos_medios_mensais"][categoria] = {
                    "media": float(valores.mean()),
                    "mediana": float(valores.median()),
                    "minimo": float(valores.min()),
                    "maximo": float(valores.max()),
                    "desvio_padrao": float(valores.std()),
                    "coeficiente_variacao": (
                        float(valores.std() / valores.mean())
                        if valores.mean() != 0
                        else 0
                    ),
                }

                # Análise de variabilidade
                q1 = valores.quantile(0.25)
                q3 = valores.quantile(0.75)
                iqr = q3 - q1

                estatisticas["variabilidade"][categoria] = {
                    "quartil_1": float(q1),
                    "quartil_3": float(q3),
                    "amplitude_interquartil": float(iqr),
                    "outliers_baixos": int((valores < (q1 - 1.5 * iqr)).sum()),
                    "outliers_altos": int((valores > (q3 + 1.5 * iqr)).sum()),
                }

        # Análise de sazonalidade por mês
        for mes in range(1, 13):
            dados_mes = custos_mensais[custos_mensais["mes"] == mes]
            if len(dados_mes) > 0:
                estatisticas["sazonalidade"][f"mes_{mes:02d}"] = {
                    "custo_total_medio": float(dados_mes["custo_total_mensal"].mean()),
                    "ocorrencias": len(dados_mes),
                    "variacao_vs_media_geral": float(
                        (
                            dados_mes["custo_total_mensal"].mean()
                            - custos_mensais["custo_total_mensal"].mean()
                        )
                        / custos_mensais["custo_total_mensal"].mean()
                        * 100
                    ),
                }

        logger.info("Cálculo de custos médios mensais concluído")

        return estatisticas

    def analisar_sazonalidade_custos(
        self, df_custos_mensais: pd.DataFrame, coluna_data: str = "data"
    ) -> Dict[str, Any]:
        """
        Analisa padrões sazonais nos custos mensais.

        Args:
            df_custos_mensais: DataFrame com custos agregados mensalmente
            coluna_data: Nome da coluna de data

        Returns:
            Dict com análise de sazonalidade detalhada
        """
        logger.info("Iniciando análise de sazonalidade nos custos...")

        # Validar se a coluna de data existe
        if coluna_data not in df_custos_mensais.columns:
            raise ValueError(f"Coluna {coluna_data} não encontrada nos dados")

        # Criar cópia e garantir formato datetime
        df = df_custos_mensais.copy()
        df[coluna_data] = pd.to_datetime(df[coluna_data])

        # Verificar se temos dados suficientes
        if len(df) < 12:
            logger.warning("Dados insuficientes para análise sazonal robusta")

        analise = {
            "periodo_analise": {
                "inicio": df[coluna_data].min().isoformat(),
                "fim": df[coluna_data].max().isoformat(),
                "total_meses": len(df),
                "anos_completos": len(df) // 12,
            },
            "padroes_mensais": {},
            "padroes_trimestrais": {},
            "padroes_anuais": {},
            "deteccao_sazonalidade": {},
            "periodos_alto_custo": {},
            "comparacao_historica": {},
        }

        # Análise por mês do ano
        custo_total_geral = df["custo_total_mensal"].mean()

        for mes in range(1, 13):
            dados_mes = df[df["mes"] == mes]
            if len(dados_mes) > 0:
                custo_medio_mes = dados_mes["custo_total_mensal"].mean()
                variacao_percentual = (
                    (custo_medio_mes - custo_total_geral) / custo_total_geral * 100
                )

                analise["padroes_mensais"][f"mes_{mes:02d}"] = {
                    "nome_mes": [
                        "Janeiro",
                        "Fevereiro",
                        "Março",
                        "Abril",
                        "Maio",
                        "Junho",
                        "Julho",
                        "Agosto",
                        "Setembro",
                        "Outubro",
                        "Novembro",
                        "Dezembro",
                    ][mes - 1],
                    "custo_medio": float(custo_medio_mes),
                    "variacao_vs_media_geral": float(variacao_percentual),
                    "desvio_padrao": float(dados_mes["custo_total_mensal"].std()),
                    "coeficiente_variacao": float(
                        dados_mes["custo_total_mensal"].std() / custo_medio_mes
                        if custo_medio_mes != 0
                        else 0
                    ),
                    "ocorrencias": len(dados_mes),
                    "minimo": float(dados_mes["custo_total_mensal"].min()),
                    "maximo": float(dados_mes["custo_total_mensal"].max()),
                    "eh_periodo_alto_custo": variacao_percentual
                    > 10,  # Mais de 10% acima da média
                    "eh_periodo_baixo_custo": variacao_percentual
                    < -10,  # Mais de 10% abaixo da média
                }

        # Análise por trimestre
        for trimestre in range(1, 5):
            dados_trimestre = df[df["trimestre"] == trimestre]
            if len(dados_trimestre) > 0:
                custo_medio_trimestre = dados_trimestre["custo_total_mensal"].mean()
                variacao_percentual = (
                    (custo_medio_trimestre - custo_total_geral)
                    / custo_total_geral
                    * 100
                )

                analise["padroes_trimestrais"][f"trimestre_{trimestre}"] = {
                    "nome_trimestre": [
                        "Q1 (Jan-Mar)",
                        "Q2 (Abr-Jun)",
                        "Q3 (Jul-Set)",
                        "Q4 (Out-Dez)",
                    ][trimestre - 1],
                    "custo_medio": float(custo_medio_trimestre),
                    "variacao_vs_media_geral": float(variacao_percentual),
                    "desvio_padrao": float(dados_trimestre["custo_total_mensal"].std()),
                    "ocorrencias": len(dados_trimestre),
                    "meses_inclusos": dados_trimestre["mes"].unique().tolist(),
                }

        # Análise por ano
        for ano in df["ano"].unique():
            dados_ano = df[df["ano"] == ano]
            if len(dados_ano) > 0:
                custo_total_ano = dados_ano["custo_total_mensal"].sum()
                custo_medio_mensal_ano = dados_ano["custo_total_mensal"].mean()

                analise["padroes_anuais"][str(ano)] = {
                    "custo_total_ano": float(custo_total_ano),
                    "custo_medio_mensal": float(custo_medio_mensal_ano),
                    "meses_com_dados": len(dados_ano),
                    "desvio_padrao_mensal": float(
                        dados_ano["custo_total_mensal"].std()
                    ),
                    "mes_mais_caro": {
                        "mes": int(
                            dados_ano.loc[
                                dados_ano["custo_total_mensal"].idxmax(), "mes"
                            ]
                        ),
                        "custo": float(dados_ano["custo_total_mensal"].max()),
                    },
                    "mes_mais_barato": {
                        "mes": int(
                            dados_ano.loc[
                                dados_ano["custo_total_mensal"].idxmin(), "mes"
                            ]
                        ),
                        "custo": float(dados_ano["custo_total_mensal"].min()),
                    },
                }

        # Detecção de sazonalidade estatística
        if len(df) >= 24:  # Pelo menos 2 anos de dados
            # Calcular coeficiente de variação sazonal
            custos_por_mes = []
            for mes in range(1, 13):
                dados_mes = df[df["mes"] == mes]
                if len(dados_mes) > 0:
                    custos_por_mes.append(dados_mes["custo_total_mensal"].mean())
                else:
                    custos_por_mes.append(custo_total_geral)

            coef_variacao_sazonal = np.std(custos_por_mes) / np.mean(custos_por_mes)

            analise["deteccao_sazonalidade"] = {
                "coeficiente_variacao_sazonal": float(coef_variacao_sazonal),
                "eh_sazonal": coef_variacao_sazonal > 0.1,  # Mais de 10% de variação
                "intensidade_sazonalidade": (
                    "Alta"
                    if coef_variacao_sazonal > 0.2
                    else "Média" if coef_variacao_sazonal > 0.1 else "Baixa"
                ),
                "amplitude_sazonal": {
                    "custo_mes_mais_alto": float(max(custos_por_mes)),
                    "custo_mes_mais_baixo": float(min(custos_por_mes)),
                    "diferenca_absoluta": float(
                        max(custos_por_mes) - min(custos_por_mes)
                    ),
                    "diferenca_percentual": float(
                        (max(custos_por_mes) - min(custos_por_mes))
                        / min(custos_por_mes)
                        * 100
                    ),
                },
            }

        # Identificação de períodos de alto custo
        threshold_alto_custo = custo_total_geral * 1.15  # 15% acima da média
        periodos_alto_custo = df[df["custo_total_mensal"] > threshold_alto_custo]

        if len(periodos_alto_custo) > 0:
            analise["periodos_alto_custo"] = {
                "threshold_utilizado": float(threshold_alto_custo),
                "total_periodos": len(periodos_alto_custo),
                "percentual_do_tempo": float(len(periodos_alto_custo) / len(df) * 100),
                "meses_mais_frequentes": periodos_alto_custo["mes"]
                .value_counts()
                .to_dict(),
                "anos_mais_frequentes": periodos_alto_custo["ano"]
                .value_counts()
                .to_dict(),
                "custo_medio_periodos_altos": float(
                    periodos_alto_custo["custo_total_mensal"].mean()
                ),
                "detalhes_periodos": [
                    {
                        "data": row[coluna_data].isoformat(),
                        "mes": int(row["mes"]),
                        "ano": int(row["ano"]),
                        "custo_total": float(row["custo_total_mensal"]),
                        "excesso_vs_media": float(
                            row["custo_total_mensal"] - custo_total_geral
                        ),
                        "excesso_percentual": float(
                            (row["custo_total_mensal"] - custo_total_geral)
                            / custo_total_geral
                            * 100
                        ),
                    }
                    for _, row in periodos_alto_custo.iterrows()
                ],
            }

        # Comparação com médias históricas
        if len(df) >= 12:
            # Comparar últimos 12 meses com média histórica
            df_ordenado = df.sort_values(coluna_data)
            ultimos_12_meses = df_ordenado.tail(12)
            dados_historicos = df_ordenado.head(-12) if len(df) > 12 else df_ordenado

            if len(dados_historicos) > 0:
                media_historica = dados_historicos["custo_total_mensal"].mean()
                media_recente = ultimos_12_meses["custo_total_mensal"].mean()

                analise["comparacao_historica"] = {
                    "periodo_historico": {
                        "inicio": dados_historicos[coluna_data].min().isoformat(),
                        "fim": dados_historicos[coluna_data].max().isoformat(),
                        "meses": len(dados_historicos),
                        "custo_medio_mensal": float(media_historica),
                    },
                    "periodo_recente": {
                        "inicio": ultimos_12_meses[coluna_data].min().isoformat(),
                        "fim": ultimos_12_meses[coluna_data].max().isoformat(),
                        "meses": len(ultimos_12_meses),
                        "custo_medio_mensal": float(media_recente),
                    },
                    "comparacao": {
                        "diferenca_absoluta": float(media_recente - media_historica),
                        "diferenca_percentual": float(
                            (media_recente - media_historica) / media_historica * 100
                            if media_historica != 0
                            else 0
                        ),
                        "tendencia": (
                            "Crescimento"
                            if media_recente > media_historica * 1.05
                            else (
                                "Declínio"
                                if media_recente < media_historica * 0.95
                                else "Estável"
                            )
                        ),
                    },
                }

        logger.info("Análise de sazonalidade nos custos concluída")
        return analise

    def identificar_periodos_alto_custo(
        self, df_custos_mensais: pd.DataFrame, percentil_threshold: float = 75.0
    ) -> Dict[str, Any]:
        """
        Identifica períodos de alto custo usando análise estatística.

        Args:
            df_custos_mensais: DataFrame com custos agregados mensalmente
            percentil_threshold: Percentil para definir alto custo (padrão: 75%)

        Returns:
            Dict com identificação de períodos de alto custo
        """
        logger.info(
            f"Identificando períodos de alto custo (percentil {percentil_threshold})..."
        )

        df = df_custos_mensais.copy()
        df["data"] = pd.to_datetime(df["data"])

        # Calcular threshold baseado no percentil
        threshold_percentil = df["custo_total_mensal"].quantile(
            percentil_threshold / 100
        )
        media_geral = df["custo_total_mensal"].mean()
        desvio_padrao = df["custo_total_mensal"].std()
        threshold_desvio = media_geral + (
            1.5 * desvio_padrao
        )  # 1.5 desvios padrão acima da média

        # Usar o threshold mais conservador
        threshold_final = max(threshold_percentil, threshold_desvio)

        # Identificar períodos de alto custo
        periodos_alto_custo = df[df["custo_total_mensal"] >= threshold_final]

        resultado = {
            "criterios_identificacao": {
                "percentil_usado": percentil_threshold,
                "threshold_percentil": float(threshold_percentil),
                "threshold_desvio_padrao": float(threshold_desvio),
                "threshold_final": float(threshold_final),
                "media_geral": float(media_geral),
                "desvio_padrao": float(desvio_padrao),
            },
            "estatisticas_gerais": {
                "total_meses_analisados": len(df),
                "meses_alto_custo": len(periodos_alto_custo),
                "percentual_tempo_alto_custo": float(
                    len(periodos_alto_custo) / len(df) * 100
                ),
                "custo_medio_geral": float(media_geral),
                "custo_medio_periodos_altos": float(
                    periodos_alto_custo["custo_total_mensal"].mean()
                    if len(periodos_alto_custo) > 0
                    else 0
                ),
            },
            "padroes_identificados": {},
            "periodos_detalhados": [],
        }

        if len(periodos_alto_custo) > 0:
            # Análise de padrões nos períodos de alto custo
            resultado["padroes_identificados"] = {
                "meses_mais_frequentes": periodos_alto_custo["mes"]
                .value_counts()
                .to_dict(),
                "trimestres_mais_frequentes": periodos_alto_custo["trimestre"]
                .value_counts()
                .to_dict(),
                "anos_afetados": periodos_alto_custo["ano"].value_counts().to_dict(),
                "mes_mais_problematico": {
                    "mes": int(periodos_alto_custo["mes"].mode().iloc[0]),
                    "ocorrencias": int(
                        periodos_alto_custo["mes"].value_counts().iloc[0]
                    ),
                    "nome_mes": [
                        "Janeiro",
                        "Fevereiro",
                        "Março",
                        "Abril",
                        "Maio",
                        "Junho",
                        "Julho",
                        "Agosto",
                        "Setembro",
                        "Outubro",
                        "Novembro",
                        "Dezembro",
                    ][int(periodos_alto_custo["mes"].mode().iloc[0]) - 1],
                },
                "trimestre_mais_problematico": {
                    "trimestre": int(periodos_alto_custo["trimestre"].mode().iloc[0]),
                    "ocorrencias": int(
                        periodos_alto_custo["trimestre"].value_counts().iloc[0]
                    ),
                },
            }

            # Detalhes de cada período de alto custo
            for _, row in periodos_alto_custo.iterrows():
                excesso_absoluto = row["custo_total_mensal"] - media_geral
                excesso_percentual = (excesso_absoluto / media_geral) * 100

                # Análise por categoria de custo
                categorias_analise = {}
                for categoria in self.categorias_custo:
                    coluna_categoria = f"{categoria}_mensal"
                    if coluna_categoria in row:
                        media_categoria = df[coluna_categoria].mean()
                        valor_categoria = row[coluna_categoria]
                        excesso_categoria = valor_categoria - media_categoria

                        categorias_analise[categoria] = {
                            "valor": float(valor_categoria),
                            "media_historica": float(media_categoria),
                            "excesso_absoluto": float(excesso_categoria),
                            "excesso_percentual": float(
                                (excesso_categoria / media_categoria) * 100
                                if media_categoria != 0
                                else 0
                            ),
                            "contribuicao_excesso_total": float(
                                (excesso_categoria / excesso_absoluto) * 100
                                if excesso_absoluto != 0
                                else 0
                            ),
                        }

                resultado["periodos_detalhados"].append(
                    {
                        "data": row["data"].isoformat(),
                        "mes": int(row["mes"]),
                        "ano": int(row["ano"]),
                        "trimestre": int(row["trimestre"]),
                        "custo_total": float(row["custo_total_mensal"]),
                        "excesso_absoluto": float(excesso_absoluto),
                        "excesso_percentual": float(excesso_percentual),
                        "ranking_custo": int(
                            df["custo_total_mensal"].rank(ascending=False).loc[row.name]
                        ),
                        "analise_por_categoria": categorias_analise,
                    }
                )

            # Ordenar períodos por custo (maior primeiro)
            resultado["periodos_detalhados"].sort(
                key=lambda x: x["custo_total"], reverse=True
            )

        logger.info(
            f"Identificação concluída: {len(periodos_alto_custo)} períodos de alto custo encontrados"
        )
        return resultado

    def comparar_com_medias_historicas(
        self, df_custos_mensais: pd.DataFrame, janela_comparacao: int = 12
    ) -> Dict[str, Any]:
        """
        Compara custos recentes com médias históricas.

        Args:
            df_custos_mensais: DataFrame com custos agregados mensalmente
            janela_comparacao: Número de meses para comparação recente (padrão: 12)

        Returns:
            Dict com comparação detalhada
        """
        logger.info(
            f"Comparando custos com médias históricas (janela: {janela_comparacao} meses)..."
        )

        df = df_custos_mensais.copy()
        df["data"] = pd.to_datetime(df["data"])
        df = df.sort_values("data")

        if len(df) < janela_comparacao * 2:
            logger.warning("Dados insuficientes para comparação robusta com histórico")

        # Dividir dados em período histórico e recente
        dados_recentes = df.tail(janela_comparacao)
        dados_historicos = (
            df.head(-janela_comparacao)
            if len(df) > janela_comparacao
            else pd.DataFrame()
        )

        resultado = {
            "parametros_analise": {
                "janela_comparacao_meses": janela_comparacao,
                "total_meses_disponiveis": len(df),
                "meses_periodo_historico": len(dados_historicos),
                "meses_periodo_recente": len(dados_recentes),
            },
            "periodo_historico": {},
            "periodo_recente": {},
            "comparacao_geral": {},
            "comparacao_por_categoria": {},
            "tendencias_identificadas": {},
        }

        if len(dados_historicos) > 0:
            # Análise do período histórico
            resultado["periodo_historico"] = {
                "inicio": dados_historicos["data"].min().isoformat(),
                "fim": dados_historicos["data"].max().isoformat(),
                "custo_total_medio": float(
                    dados_historicos["custo_total_mensal"].mean()
                ),
                "desvio_padrao": float(dados_historicos["custo_total_mensal"].std()),
                "custo_minimo": float(dados_historicos["custo_total_mensal"].min()),
                "custo_maximo": float(dados_historicos["custo_total_mensal"].max()),
                "coeficiente_variacao": float(
                    dados_historicos["custo_total_mensal"].std()
                    / dados_historicos["custo_total_mensal"].mean()
                    if dados_historicos["custo_total_mensal"].mean() != 0
                    else 0
                ),
            }

            # Análise por categoria no período histórico
            for categoria in self.categorias_custo:
                coluna_categoria = f"{categoria}_mensal"
                if coluna_categoria in dados_historicos.columns:
                    resultado["periodo_historico"][f"{categoria}_medio"] = float(
                        dados_historicos[coluna_categoria].mean()
                    )

        # Análise do período recente
        resultado["periodo_recente"] = {
            "inicio": dados_recentes["data"].min().isoformat(),
            "fim": dados_recentes["data"].max().isoformat(),
            "custo_total_medio": float(dados_recentes["custo_total_mensal"].mean()),
            "desvio_padrao": float(dados_recentes["custo_total_mensal"].std()),
            "custo_minimo": float(dados_recentes["custo_total_mensal"].min()),
            "custo_maximo": float(dados_recentes["custo_total_mensal"].max()),
            "coeficiente_variacao": float(
                dados_recentes["custo_total_mensal"].std()
                / dados_recentes["custo_total_mensal"].mean()
                if dados_recentes["custo_total_mensal"].mean() != 0
                else 0
            ),
        }

        # Análise por categoria no período recente
        for categoria in self.categorias_custo:
            coluna_categoria = f"{categoria}_mensal"
            if coluna_categoria in dados_recentes.columns:
                resultado["periodo_recente"][f"{categoria}_medio"] = float(
                    dados_recentes[coluna_categoria].mean()
                )

        # Comparação geral
        if len(dados_historicos) > 0:
            media_historica = dados_historicos["custo_total_mensal"].mean()
            media_recente = dados_recentes["custo_total_mensal"].mean()
            diferenca_absoluta = media_recente - media_historica
            diferenca_percentual = (
                (diferenca_absoluta / media_historica) * 100
                if media_historica != 0
                else 0
            )

            resultado["comparacao_geral"] = {
                "diferenca_absoluta": float(diferenca_absoluta),
                "diferenca_percentual": float(diferenca_percentual),
                "tendencia": (
                    "Crescimento Significativo"
                    if diferenca_percentual > 10
                    else (
                        "Crescimento Moderado"
                        if diferenca_percentual > 5
                        else (
                            "Crescimento Leve"
                            if diferenca_percentual > 0
                            else (
                                "Declínio Leve"
                                if diferenca_percentual > -5
                                else (
                                    "Declínio Moderado"
                                    if diferenca_percentual > -10
                                    else "Declínio Significativo"
                                )
                            )
                        )
                    )
                ),
                "significancia_estatistica": abs(diferenca_percentual)
                > 5,  # Mais de 5% de diferença
                "volatilidade_comparacao": {
                    "historica": float(dados_historicos["custo_total_mensal"].std()),
                    "recente": float(dados_recentes["custo_total_mensal"].std()),
                    "mudanca_volatilidade": float(
                        dados_recentes["custo_total_mensal"].std()
                        - dados_historicos["custo_total_mensal"].std()
                    ),
                },
            }

            # Comparação por categoria
            for categoria in self.categorias_custo:
                coluna_categoria = f"{categoria}_mensal"
                if (
                    coluna_categoria in dados_historicos.columns
                    and coluna_categoria in dados_recentes.columns
                ):
                    media_hist_cat = dados_historicos[coluna_categoria].mean()
                    media_rec_cat = dados_recentes[coluna_categoria].mean()
                    dif_abs_cat = media_rec_cat - media_hist_cat
                    dif_perc_cat = (
                        (dif_abs_cat / media_hist_cat) * 100
                        if media_hist_cat != 0
                        else 0
                    )

                    resultado["comparacao_por_categoria"][categoria] = {
                        "media_historica": float(media_hist_cat),
                        "media_recente": float(media_rec_cat),
                        "diferenca_absoluta": float(dif_abs_cat),
                        "diferenca_percentual": float(dif_perc_cat),
                        "tendencia": (
                            "Crescimento"
                            if dif_perc_cat > 2
                            else "Declínio" if dif_perc_cat < -2 else "Estável"
                        ),
                        "contribuicao_mudanca_total": float(
                            (dif_abs_cat / diferenca_absoluta) * 100
                            if diferenca_absoluta != 0
                            else 0
                        ),
                    }

        # Análise de tendências
        if len(df) >= 6:  # Pelo menos 6 meses para análise de tendência
            # Calcular tendência linear simples
            df_trend = df.copy()
            df_trend["mes_sequencial"] = range(len(df_trend))

            # Correlação entre tempo e custo
            correlacao_temporal = df_trend["mes_sequencial"].corr(
                df_trend["custo_total_mensal"]
            )

            # Calcular taxa de crescimento mensal média
            custos_mensais = df_trend["custo_total_mensal"].values
            taxas_crescimento = []
            for i in range(1, len(custos_mensais)):
                if custos_mensais[i - 1] != 0:
                    taxa = (
                        (custos_mensais[i] - custos_mensais[i - 1])
                        / custos_mensais[i - 1]
                        * 100
                    )
                    taxas_crescimento.append(taxa)

            resultado["tendencias_identificadas"] = {
                "correlacao_temporal": float(correlacao_temporal),
                "direcao_tendencia": (
                    "Crescente"
                    if correlacao_temporal > 0.3
                    else (
                        "Decrescente"
                        if correlacao_temporal < -0.3
                        else "Sem tendência clara"
                    )
                ),
                "intensidade_tendencia": (
                    "Forte"
                    if abs(correlacao_temporal) > 0.7
                    else "Moderada" if abs(correlacao_temporal) > 0.3 else "Fraca"
                ),
                "taxa_crescimento_mensal": {
                    "media": (
                        float(np.mean(taxas_crescimento)) if taxas_crescimento else 0
                    ),
                    "mediana": (
                        float(np.median(taxas_crescimento)) if taxas_crescimento else 0
                    ),
                    "desvio_padrao": (
                        float(np.std(taxas_crescimento)) if taxas_crescimento else 0
                    ),
                    "minima": float(min(taxas_crescimento)) if taxas_crescimento else 0,
                    "maxima": float(max(taxas_crescimento)) if taxas_crescimento else 0,
                },
            }

        logger.info("Comparação com médias históricas concluída")
        return resultado

    def processar_custos_completo(
        self, caminho_dados_custos: str, caminho_dados_vendas: Optional[str] = None
    ) -> Tuple[pd.DataFrame, Dict[str, Any]]:
        """
        Processa dados de custos de forma completa.

        Args:
            caminho_dados_custos: Caminho para arquivo de custos
            caminho_dados_vendas: Caminho opcional para dados de vendas (para margem)

        Returns:
            Tuple com DataFrame processado e estatísticas
        """
        logger.info("Iniciando processamento completo de custos...")

        # Carregar dados de custos
        if not os.path.exists(caminho_dados_custos):
            raise FileNotFoundError(
                f"Arquivo de custos não encontrado: {caminho_dados_custos}"
            )

        df_custos = pd.read_csv(caminho_dados_custos)
        logger.info(f"Dados de custos carregados: {len(df_custos)} registros")

        # Calcular custo total
        df_custos = self.calcular_custo_total(df_custos)

        # Calcular margem se dados de vendas fornecidos
        if caminho_dados_vendas and os.path.exists(caminho_dados_vendas):
            df_vendas = pd.read_csv(caminho_dados_vendas)
            logger.info(f"Dados de vendas carregados: {len(df_vendas)} registros")

            df_resultado = self.calcular_margem_lucro(df_vendas, df_custos)
        else:
            df_resultado = df_custos

        # Calcular estatísticas
        estatisticas = self.obter_estatisticas_custos(df_custos)

        logger.info("Processamento completo de custos finalizado")

        return df_resultado, estatisticas


def processar_custos_silver_gold(
    caminho_custos_silver: str = "dados/silver/custos_enriquecidos.csv",
    caminho_vendas_silver: str = "dados/silver/vendas_enriquecidas.csv",
    salvar_resultado: bool = True,
) -> Tuple[pd.DataFrame, Dict[str, Any]]:
    """
    Função principal para processar custos da camada Silver para Gold.

    Args:
        caminho_custos_silver: Caminho para dados de custos da Silver
        caminho_vendas_silver: Caminho para dados de vendas da Silver
        salvar_resultado: Se deve salvar o resultado

    Returns:
        Tuple com DataFrame processado e estatísticas
    """
    calculador = CalculadorCustos()

    # Processar custos
    df_resultado, estatisticas = calculador.processar_custos_completo(
        caminho_custos_silver, caminho_vendas_silver
    )

    if salvar_resultado:
        # Salvar resultado na camada Gold
        os.makedirs("dados/gold", exist_ok=True)
        caminho_saida = "dados/gold/custos_calculados.csv"
        df_resultado.to_csv(caminho_saida, index=False)
        logger.info(f"Resultado salvo em: {caminho_saida}")

        # Salvar estatísticas
        import json

        caminho_stats = "dados/gold/estatisticas_custos.json"

        # Converter numpy types para tipos Python nativos
        def converter_numpy_types(obj):
            """
            Converte tipos numpy para tipos Python nativos para serialização JSON.

            Args:
                obj: Objeto que pode conter tipos numpy

            Returns:
                Objeto com tipos Python nativos
            """
            if isinstance(obj, np.integer):
                return int(obj)
            elif isinstance(obj, np.floating):
                return float(obj)
            elif isinstance(obj, np.ndarray):
                return obj.tolist()
            elif isinstance(obj, np.bool_):
                return bool(obj)
            elif isinstance(obj, dict):
                return {key: converter_numpy_types(value) for key, value in obj.items()}
            elif isinstance(obj, list):
                return [converter_numpy_types(item) for item in obj]
            return obj

        estatisticas_serializaveis = converter_numpy_types(estatisticas)

        with open(caminho_stats, "w", encoding="utf-8") as f:
            json.dump(estatisticas_serializaveis, f, indent=2, ensure_ascii=False)
        logger.info(f"Estatísticas salvas em: {caminho_stats}")

    return df_resultado, estatisticas


def processar_agregacao_mensal_custos(
    caminho_custos_silver: str = "dados/silver/custos_enriquecidos.csv",
    salvar_resultado: bool = True,
) -> Tuple[pd.DataFrame, Dict[str, Any]]:
    """
    Processa agregação mensal de custos da camada Silver para Gold.

    Args:
        caminho_custos_silver: Caminho para dados de custos da Silver
        salvar_resultado: Se deve salvar o resultado

    Returns:
        Tuple com DataFrame agregado mensalmente e estatísticas
    """
    logger.info("=== INICIANDO AGREGAÇÃO MENSAL DE CUSTOS ===")

    calculador = CalculadorCustos()

    try:
        # Carregar dados de custos
        if not os.path.exists(caminho_custos_silver):
            raise FileNotFoundError(f"Arquivo não encontrado: {caminho_custos_silver}")

        df_custos = pd.read_csv(caminho_custos_silver)
        logger.info(f"Dados de custos carregados: {len(df_custos)} registros")

        # Agregar custos mensais
        custos_mensais = calculador.agregar_custos_mensais(df_custos)

        # Validar agregação temporal
        validacao = calculador.validar_agregacao_temporal(
            df_custos, custos_mensais, "mensal"
        )

        # Calcular estatísticas de custos médios mensais
        estatisticas_mensais = calculador.calcular_custos_medios_mensais(df_custos)

        # Combinar resultados
        resultado_completo = {
            "agregacao_mensal": custos_mensais,
            "validacao_temporal": validacao,
            "estatisticas_mensais": estatisticas_mensais,
        }

        if salvar_resultado:
            # Salvar agregação mensal na camada Gold
            os.makedirs("dados/gold", exist_ok=True)

            caminho_mensal = "dados/gold/custos_mensais_agregados.csv"
            custos_mensais.to_csv(caminho_mensal, index=False)
            logger.info(f"Custos mensais salvos em: {caminho_mensal}")

            # Salvar estatísticas mensais
            import json

            caminho_stats_mensais = "dados/gold/estatisticas_custos_mensais.json"

            # Converter numpy types para tipos Python nativos
            def converter_numpy_types(obj):
                """
                Converte tipos numpy para tipos Python nativos para serialização JSON.

                Args:
                    obj: Objeto que pode conter tipos numpy

                Returns:
                    Objeto com tipos Python nativos
                """
                if isinstance(obj, np.integer):
                    return int(obj)
                elif isinstance(obj, np.floating):
                    return float(obj)
                elif isinstance(obj, np.ndarray):
                    return obj.tolist()
                elif isinstance(obj, np.bool_):
                    return bool(obj)
                elif isinstance(obj, dict):
                    return {
                        key: converter_numpy_types(value) for key, value in obj.items()
                    }
                elif isinstance(obj, list):
                    return [converter_numpy_types(item) for item in obj]
                return obj

            resultado_serializavel = {
                "validacao_temporal": converter_numpy_types(validacao),
                "estatisticas_mensais": converter_numpy_types(estatisticas_mensais),
                "resumo_agregacao": {
                    "total_meses": len(custos_mensais),
                    "periodo_inicio": custos_mensais["data"].min().isoformat(),
                    "periodo_fim": custos_mensais["data"].max().isoformat(),
                    "custo_total_medio_mensal": float(
                        custos_mensais["custo_total_mensal"].mean()
                    ),
                    "custo_medio_diario": float(
                        custos_mensais["custo_medio_diario"].mean()
                    ),
                },
            }

            with open(caminho_stats_mensais, "w", encoding="utf-8") as f:
                json.dump(resultado_serializavel, f, indent=2, ensure_ascii=False)
            logger.info(f"Estatísticas mensais salvas em: {caminho_stats_mensais}")

        logger.info("=== AGREGAÇÃO MENSAL DE CUSTOS CONCLUÍDA ===")

        return custos_mensais, resultado_completo

    except Exception as e:
        logger.error(f"Erro durante agregação mensal de custos: {str(e)}")
        raise


def processar_analise_sazonalidade_custos(
    caminho_custos_mensais: str = "dados/gold/custos_mensais_agregados.csv",
    salvar_resultado: bool = True,
) -> Dict[str, Any]:
    """
    Processa análise completa de sazonalidade nos custos.

    Args:
        caminho_custos_mensais: Caminho para dados de custos mensais agregados
        salvar_resultado: Se deve salvar o resultado

    Returns:
        Dict com análise completa de sazonalidade
    """
    logger.info("=== INICIANDO ANÁLISE DE SAZONALIDADE NOS CUSTOS ===")

    calculador = CalculadorCustos()

    try:
        # Carregar dados de custos mensais
        if not os.path.exists(caminho_custos_mensais):
            raise FileNotFoundError(f"Arquivo não encontrado: {caminho_custos_mensais}")

        df_custos_mensais = pd.read_csv(caminho_custos_mensais)
        logger.info(
            f"Dados de custos mensais carregados: {len(df_custos_mensais)} registros"
        )

        # Executar análise de sazonalidade
        analise_sazonalidade = calculador.analisar_sazonalidade_custos(
            df_custos_mensais
        )

        # Identificar períodos de alto custo
        periodos_alto_custo = calculador.identificar_periodos_alto_custo(
            df_custos_mensais
        )

        # Comparar com médias históricas
        comparacao_historica = calculador.comparar_com_medias_historicas(
            df_custos_mensais
        )

        # Combinar todos os resultados
        resultado_completo = {
            "analise_sazonalidade": analise_sazonalidade,
            "periodos_alto_custo": periodos_alto_custo,
            "comparacao_historica": comparacao_historica,
            "resumo_executivo": {
                "periodo_analisado": {
                    "inicio": analise_sazonalidade["periodo_analise"]["inicio"],
                    "fim": analise_sazonalidade["periodo_analise"]["fim"],
                    "total_meses": analise_sazonalidade["periodo_analise"][
                        "total_meses"
                    ],
                },
                "sazonalidade_detectada": analise_sazonalidade.get(
                    "deteccao_sazonalidade", {}
                ).get("eh_sazonal", False),
                "intensidade_sazonalidade": analise_sazonalidade.get(
                    "deteccao_sazonalidade", {}
                ).get("intensidade_sazonalidade", "N/A"),
                "periodos_alto_custo_identificados": periodos_alto_custo[
                    "estatisticas_gerais"
                ]["meses_alto_custo"],
                "tendencia_geral": comparacao_historica.get(
                    "tendencias_identificadas", {}
                ).get("direcao_tendencia", "N/A"),
            },
        }

        if salvar_resultado:
            # Salvar resultado na camada Gold
            os.makedirs("dados/gold", exist_ok=True)

            # Gerar timestamp para o arquivo
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            caminho_saida = f"dados/gold/analise_sazonalidade_custos_{timestamp}.json"

            # Converter numpy types para tipos Python nativos
            def converter_numpy_types(obj):
                """
                Converte tipos numpy para tipos Python nativos para serialização JSON.

                Args:
                    obj: Objeto que pode conter tipos numpy

                Returns:
                    Objeto com tipos Python nativos
                """
                if isinstance(obj, np.integer):
                    return int(obj)
                elif isinstance(obj, np.floating):
                    return float(obj)
                elif isinstance(obj, np.ndarray):
                    return obj.tolist()
                elif isinstance(obj, np.bool_):
                    return bool(obj)
                elif isinstance(obj, dict):
                    return {
                        key: converter_numpy_types(value) for key, value in obj.items()
                    }
                elif isinstance(obj, list):
                    return [converter_numpy_types(item) for item in obj]
                return obj

            resultado_serializavel = converter_numpy_types(resultado_completo)

            with open(caminho_saida, "w", encoding="utf-8") as f:
                import json

                json.dump(resultado_serializavel, f, indent=2, ensure_ascii=False)
            logger.info(f"Análise de sazonalidade salva em: {caminho_saida}")

        logger.info("=== ANÁLISE DE SAZONALIDADE NOS CUSTOS CONCLUÍDA ===")

        # Imprimir resumo executivo
        print("\n=== RESUMO DA ANÁLISE DE SAZONALIDADE NOS CUSTOS ===")
        print(
            f"Período analisado: {resultado_completo['resumo_executivo']['periodo_analisado']['inicio']} a {resultado_completo['resumo_executivo']['periodo_analisado']['fim']}"
        )
        print(
            f"Total de meses: {resultado_completo['resumo_executivo']['periodo_analisado']['total_meses']}"
        )
        print(
            f"Sazonalidade detectada: {'Sim' if resultado_completo['resumo_executivo']['sazonalidade_detectada'] else 'Não'}"
        )
        print(
            f"Intensidade da sazonalidade: {resultado_completo['resumo_executivo']['intensidade_sazonalidade']}"
        )
        print(
            f"Períodos de alto custo identificados: {resultado_completo['resumo_executivo']['periodos_alto_custo_identificados']}"
        )
        print(
            f"Tendência geral: {resultado_completo['resumo_executivo']['tendencia_geral']}"
        )

        # Mostrar meses com maior custo
        if "padroes_mensais" in analise_sazonalidade:
            print("\n=== MESES COM MAIOR CUSTO MÉDIO ===")
            meses_ordenados = sorted(
                analise_sazonalidade["padroes_mensais"].items(),
                key=lambda x: x[1]["custo_medio"],
                reverse=True,
            )
            for i, (mes_key, dados) in enumerate(meses_ordenados[:3]):
                print(
                    f"{i+1}. {dados['nome_mes']}: R$ {dados['custo_medio']:,.2f} ({dados['variacao_vs_media_geral']:+.1f}%)"
                )

        return resultado_completo

    except Exception as e:
        logger.error(f"Erro durante análise de sazonalidade: {str(e)}")
        raise


if __name__ == "__main__":
    """Execução principal do módulo."""
    try:
        # Processar custos completos
        df_resultado, estatisticas = processar_custos_silver_gold()

        print("\n=== RESUMO DO PROCESSAMENTO DE CUSTOS ===")
        print(f"Registros processados: {len(df_resultado)}")
        print(f"Custo total médio: R$ {estatisticas['custo_total']['media']:.2f}")
        print(f"Margem média: R$ {df_resultado['margem'].mean():.2f}")
        print(
            f"Margem percentual média: {df_resultado['margem_percentual'].mean():.2f}%"
        )

        print("\n=== PARTICIPAÇÃO POR CATEGORIA ===")
        for categoria, participacao in estatisticas["participacao_percentual"].items():
            print(f"{categoria}: {participacao:.1f}%")

        # Processar agregação mensal de custos
        print("\n=== PROCESSANDO AGREGAÇÃO MENSAL DE CUSTOS ===")
        custos_mensais, resultado_mensal = processar_agregacao_mensal_custos()

        print(f"Meses processados: {len(custos_mensais)}")
        print(
            f"Período: {custos_mensais['data'].min()} a {custos_mensais['data'].max()}"
        )
        print(
            f"Custo total médio mensal: R$ {custos_mensais['custo_total_mensal'].mean():.2f}"
        )
        print(
            f"Custo médio diário: R$ {custos_mensais['custo_medio_diario'].mean():.2f}"
        )

        # Mostrar validação temporal
        validacao = resultado_mensal["validacao_temporal"]
        if validacao["validacao_passou"]:
            print("✅ Validação temporal passou com sucesso")
        else:
            print("❌ Validação temporal falhou:")
            for erro in validacao["erros"]:
                print(f"   - {erro}")

        if validacao["avisos"]:
            print("⚠️  Avisos:")
            for aviso in validacao["avisos"]:
                print(f"   - {aviso}")

        # Mostrar estatísticas mensais
        stats_mensais = resultado_mensal["estatisticas_mensais"]
        print(f"\n=== ESTATÍSTICAS MENSAIS ===")
        print(
            f"Total de meses analisados: {stats_mensais['periodo_analise']['total_meses']}"
        )

        custo_total_stats = stats_mensais["custos_medios_mensais"]["custo_total"]
        print(f"Custo mensal médio: R$ {custo_total_stats['media']:.2f}")
        print(f"Custo mensal mínimo: R$ {custo_total_stats['minimo']:.2f}")
        print(f"Custo mensal máximo: R$ {custo_total_stats['maximo']:.2f}")
        print(
            f"Coeficiente de variação: {custo_total_stats['coeficiente_variacao']:.3f}"
        )

        # Processar análise de sazonalidade nos custos
        print("\n=== PROCESSANDO ANÁLISE DE SAZONALIDADE NOS CUSTOS ===")
        resultado_sazonalidade = processar_analise_sazonalidade_custos()

    except Exception as e:
        logger.error(f"Erro no processamento: {e}")
        sys.exit(1)
