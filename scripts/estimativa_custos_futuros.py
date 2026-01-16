"""
Módulo de estimativa de custos futuros para o sistema de fábrica de bolos.

Este módulo implementa funcionalidades para:
- Criar correlação entre demanda prevista e custos
- Implementar projeção de custos baseada em previsões
- Adicionar análise de sensibilidade de custos

Requisitos atendidos: 4.3
"""

import pandas as pd
import numpy as np
from datetime import datetime, timedelta
from dateutil.relativedelta import relativedelta
from typing import Dict, List, Tuple, Optional, Any
import logging
import os
import sys
import json
from scipy import stats
from sklearn.linear_model import LinearRegression
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import r2_score, mean_absolute_error, mean_squared_error

# Configurar logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class EstimadorCustosFuturos:
    """
    Classe responsável pela estimativa de custos futuros baseada em previsões de demanda.

    Implementa correlação demanda-custo, projeção de custos e análise de sensibilidade.
    """

    def __init__(self, caminho_dados_gold="dados/gold"):
        """
        Inicializa o estimador de custos futuros.

        Args:
            caminho_dados_gold: Caminho para a pasta de dados Gold
        """
        self.caminho_dados_gold = caminho_dados_gold
        self.dados_historicos = None
        self.modelos_correlacao = {}
        self.estatisticas_correlacao = {}
        self.categorias_custo = [
            "custo_ingredientes",
            "custo_mao_obra",
            "custo_energia",
            "custo_logistica",
        ]

        logger.info("EstimadorCustosFuturos inicializado")

    def carregar_dados_historicos(self, arquivo_features="ml_features_completo.csv"):
        """
        Carrega os dados históricos para análise de correlação.

        Args:
            arquivo_features: Nome do arquivo de features na camada Gold
        """
        caminho_arquivo = os.path.join(self.caminho_dados_gold, arquivo_features)

        if not os.path.exists(caminho_arquivo):
            raise FileNotFoundError(f"Arquivo não encontrado: {caminho_arquivo}")

        self.dados_historicos = pd.read_csv(caminho_arquivo)
        self.dados_historicos["data"] = pd.to_datetime(self.dados_historicos["data"])
        self.dados_historicos = self.dados_historicos.sort_values("data").reset_index(
            drop=True
        )

        logger.info(
            f"Dados históricos carregados: {len(self.dados_historicos)} registros"
        )
        logger.info(
            f"Período: {self.dados_historicos['data'].min()} a {self.dados_historicos['data'].max()}"
        )

    def analisar_correlacao_demanda_custo(self) -> Dict[str, Any]:
        """
        Analisa a correlação entre demanda e custos por categoria.

        Returns:
            Dict com análise de correlação por categoria
        """
        if self.dados_historicos is None:
            raise ValueError("Dados históricos não foram carregados")

        logger.info("Analisando correlação entre demanda e custos...")

        correlacoes = {
            "correlacao_pearson": {},
            "correlacao_spearman": {},
            "regressao_linear": {},
            "estatisticas_descritivas": {},
            "analise_temporal": {},
        }

        # Verificar se as colunas necessárias existem
        colunas_necessarias = (
            ["demanda_total"] + self.categorias_custo + ["custo_total"]
        )
        colunas_faltantes = [
            col
            for col in colunas_necessarias
            if col not in self.dados_historicos.columns
        ]

        if colunas_faltantes:
            raise ValueError(f"Colunas faltantes nos dados: {colunas_faltantes}")

        # Análise de correlação para cada categoria de custo
        for categoria in self.categorias_custo + ["custo_total"]:
            logger.info(f"Analisando correlação para {categoria}...")

            # Remover valores nulos para análise
            dados_limpos = self.dados_historicos[["demanda_total", categoria]].dropna()

            if len(dados_limpos) < 10:
                logger.warning(f"Dados insuficientes para análise de {categoria}")
                continue

            demanda = dados_limpos["demanda_total"]
            custo = dados_limpos[categoria]

            # Correlação de Pearson
            corr_pearson, p_value_pearson = stats.pearsonr(demanda, custo)
            correlacoes["correlacao_pearson"][categoria] = {
                "coeficiente": float(corr_pearson),
                "p_value": float(p_value_pearson),
                "significativo": p_value_pearson < 0.05,
            }

            # Correlação de Spearman
            corr_spearman, p_value_spearman = stats.spearmanr(demanda, custo)
            correlacoes["correlacao_spearman"][categoria] = {
                "coeficiente": float(corr_spearman),
                "p_value": float(p_value_spearman),
                "significativo": p_value_spearman < 0.05,
            }

            # Regressão linear
            X = demanda.values.reshape(-1, 1)
            y = custo.values

            modelo_regressao = LinearRegression()
            modelo_regressao.fit(X, y)

            y_pred = modelo_regressao.predict(X)
            r2 = r2_score(y, y_pred)
            mae = mean_absolute_error(y, y_pred)
            rmse = np.sqrt(mean_squared_error(y, y_pred))

            correlacoes["regressao_linear"][categoria] = {
                "coeficiente_angular": float(modelo_regressao.coef_[0]),
                "intercepto": float(modelo_regressao.intercept_),
                "r2_score": float(r2),
                "mae": float(mae),
                "rmse": float(rmse),
                "equacao": f"custo = {modelo_regressao.coef_[0]:.4f} * demanda + {modelo_regressao.intercept_:.2f}",
            }

            # Salvar modelo para uso futuro
            self.modelos_correlacao[categoria] = modelo_regressao

            # Estatísticas descritivas
            correlacoes["estatisticas_descritivas"][categoria] = {
                "demanda_media": float(demanda.mean()),
                "demanda_std": float(demanda.std()),
                "custo_medio": float(custo.mean()),
                "custo_std": float(custo.std()),
                "elasticidade": (
                    float(
                        (custo.std() / custo.mean()) / (demanda.std() / demanda.mean())
                    )
                    if demanda.mean() != 0 and custo.mean() != 0
                    else 0
                ),
            }

        # Análise temporal da correlação
        correlacoes["analise_temporal"] = self._analisar_correlacao_temporal()

        # Salvar estatísticas para uso futuro
        self.estatisticas_correlacao = correlacoes

        logger.info("Análise de correlação concluída")

        return correlacoes

    def _analisar_correlacao_temporal(self) -> Dict[str, Any]:
        """
        Analisa como a correlação varia ao longo do tempo.

        Returns:
            Dict com análise temporal da correlação
        """
        logger.info("Analisando variação temporal da correlação...")

        analise_temporal = {
            "correlacao_por_mes": {},
            "correlacao_por_trimestre": {},
            "correlacao_por_ano": {},
            "tendencia_correlacao": {},
        }

        # Análise por mês
        for mes in range(1, 13):
            dados_mes = self.dados_historicos[
                self.dados_historicos["data"].dt.month == mes
            ]

            if len(dados_mes) < 5:
                continue

            correlacoes_mes = {}
            for categoria in self.categorias_custo + ["custo_total"]:
                if categoria in dados_mes.columns:
                    dados_limpos = dados_mes[["demanda_total", categoria]].dropna()
                    if len(dados_limpos) >= 5:
                        corr, _ = stats.pearsonr(
                            dados_limpos["demanda_total"], dados_limpos[categoria]
                        )
                        correlacoes_mes[categoria] = float(corr)

            if correlacoes_mes:
                analise_temporal["correlacao_por_mes"][
                    f"mes_{mes:02d}"
                ] = correlacoes_mes

        # Análise por trimestre
        for trimestre in range(1, 5):
            dados_trimestre = self.dados_historicos[
                self.dados_historicos["data"].dt.quarter == trimestre
            ]

            if len(dados_trimestre) < 10:
                continue

            correlacoes_trimestre = {}
            for categoria in self.categorias_custo + ["custo_total"]:
                if categoria in dados_trimestre.columns:
                    dados_limpos = dados_trimestre[
                        ["demanda_total", categoria]
                    ].dropna()
                    if len(dados_limpos) >= 10:
                        corr, _ = stats.pearsonr(
                            dados_limpos["demanda_total"], dados_limpos[categoria]
                        )
                        correlacoes_trimestre[categoria] = float(corr)

            if correlacoes_trimestre:
                analise_temporal["correlacao_por_trimestre"][
                    f"q{trimestre}"
                ] = correlacoes_trimestre

        # Análise por ano
        for ano in self.dados_historicos["data"].dt.year.unique():
            dados_ano = self.dados_historicos[
                self.dados_historicos["data"].dt.year == ano
            ]

            if len(dados_ano) < 30:
                continue

            correlacoes_ano = {}
            for categoria in self.categorias_custo + ["custo_total"]:
                if categoria in dados_ano.columns:
                    dados_limpos = dados_ano[["demanda_total", categoria]].dropna()
                    if len(dados_limpos) >= 30:
                        corr, _ = stats.pearsonr(
                            dados_limpos["demanda_total"], dados_limpos[categoria]
                        )
                        correlacoes_ano[categoria] = float(corr)

            if correlacoes_ano:
                analise_temporal["correlacao_por_ano"][str(ano)] = correlacoes_ano

        return analise_temporal

    def projetar_custos_futuros(
        self, previsoes_demanda: pd.DataFrame, metodo: str = "regressao_linear"
    ) -> Dict[str, Any]:
        """
        Projeta custos futuros baseado nas previsões de demanda.

        Args:
            previsoes_demanda: DataFrame com previsões de demanda
            metodo: Método de projeção ("regressao_linear", "media_historica", "elasticidade")

        Returns:
            Dict com projeções de custos futuros
        """
        if self.dados_historicos is None:
            raise ValueError("Dados históricos não foram carregados")

        if "previsao_demanda" not in previsoes_demanda.columns:
            raise ValueError("Coluna 'previsao_demanda' não encontrada nas previsões")

        logger.info(f"Projetando custos futuros usando método: {metodo}")

        # Se não temos modelos de correlação, calcular primeiro
        if not self.modelos_correlacao:
            self.analisar_correlacao_demanda_custo()

        projecoes = {
            "metodo_utilizado": metodo,
            "data_projecao": datetime.now().isoformat(),
            "custos_projetados": previsoes_demanda.copy(),
            "estatisticas_projecao": {},
            "validacao_projecao": {},
        }

        # Projetar custos por categoria
        for categoria in self.categorias_custo:
            logger.info(f"Projetando custos para {categoria}...")

            if metodo == "regressao_linear" and categoria in self.modelos_correlacao:
                # Usar modelo de regressão linear
                modelo = self.modelos_correlacao[categoria]
                custos_projetados = modelo.predict(
                    previsoes_demanda["previsao_demanda"].values.reshape(-1, 1)
                )

            elif metodo == "media_historica":
                # Usar proporção histórica média
                proporcao_media = (
                    self.dados_historicos[categoria].mean()
                    / self.dados_historicos["demanda_total"].mean()
                )
                custos_projetados = (
                    previsoes_demanda["previsao_demanda"] * proporcao_media
                )

            elif metodo == "elasticidade":
                # Usar elasticidade calculada
                if categoria in self.estatisticas_correlacao.get(
                    "estatisticas_descritivas", {}
                ):
                    elasticidade = self.estatisticas_correlacao[
                        "estatisticas_descritivas"
                    ][categoria]["elasticidade"]
                    custo_base = self.dados_historicos[categoria].mean()
                    demanda_base = self.dados_historicos["demanda_total"].mean()

                    # Calcular variação percentual da demanda
                    variacao_demanda = (
                        previsoes_demanda["previsao_demanda"] - demanda_base
                    ) / demanda_base

                    # Aplicar elasticidade
                    variacao_custo = variacao_demanda * elasticidade
                    custos_projetados = custo_base * (1 + variacao_custo)
                else:
                    # Fallback para média histórica
                    proporcao_media = (
                        self.dados_historicos[categoria].mean()
                        / self.dados_historicos["demanda_total"].mean()
                    )
                    custos_projetados = (
                        previsoes_demanda["previsao_demanda"] * proporcao_media
                    )

            else:
                # Fallback para média histórica
                proporcao_media = (
                    self.dados_historicos[categoria].mean()
                    / self.dados_historicos["demanda_total"].mean()
                )
                custos_projetados = (
                    previsoes_demanda["previsao_demanda"] * proporcao_media
                )

            # Garantir que custos não sejam negativos
            custos_projetados = np.maximum(custos_projetados, 0)

            # Adicionar ao DataFrame de resultados
            projecoes["custos_projetados"][f"{categoria}_projetado"] = custos_projetados

            # Calcular estatísticas da projeção
            projecoes["estatisticas_projecao"][categoria] = {
                "custo_total_projetado": float(custos_projetados.sum()),
                "custo_medio_mensal": float(custos_projetados.mean()),
                "custo_min_mensal": float(custos_projetados.min()),
                "custo_max_mensal": float(custos_projetados.max()),
                "desvio_padrao": float(custos_projetados.std()),
                "coeficiente_variacao": (
                    float(custos_projetados.std() / custos_projetados.mean())
                    if custos_projetados.mean() != 0
                    else 0
                ),
            }

        # Calcular custo total projetado
        colunas_custo_projetado = [f"{cat}_projetado" for cat in self.categorias_custo]
        projecoes["custos_projetados"]["custo_total_projetado"] = projecoes[
            "custos_projetados"
        ][colunas_custo_projetado].sum(axis=1)

        # Estatísticas do custo total
        custo_total = projecoes["custos_projetados"]["custo_total_projetado"]
        projecoes["estatisticas_projecao"]["custo_total"] = {
            "custo_total_projetado": float(custo_total.sum()),
            "custo_medio_mensal": float(custo_total.mean()),
            "custo_min_mensal": float(custo_total.min()),
            "custo_max_mensal": float(custo_total.max()),
            "desvio_padrao": float(custo_total.std()),
            "coeficiente_variacao": (
                float(custo_total.std() / custo_total.mean())
                if custo_total.mean() != 0
                else 0
            ),
        }

        # Validar projeções
        projecoes["validacao_projecao"] = self._validar_projecoes_custos(
            projecoes["custos_projetados"]
        )

        logger.info("Projeção de custos futuros concluída")

        return projecoes

    def _validar_projecoes_custos(
        self, custos_projetados: pd.DataFrame
    ) -> Dict[str, Any]:
        """
        Valida as projeções de custos geradas.

        Args:
            custos_projetados: DataFrame com custos projetados

        Returns:
            Dict com resultado da validação
        """
        logger.info("Validando projeções de custos...")

        validacao = {
            "todos_positivos": True,
            "sem_valores_nulos": True,
            "sem_valores_infinitos": True,
            "valores_razoaveis": True,
            "proporcoes_consistentes": True,
            "detalhes_validacao": {},
        }

        # Verificar cada categoria de custo projetado
        for categoria in self.categorias_custo:
            coluna_projetada = f"{categoria}_projetado"

            if coluna_projetada not in custos_projetados.columns:
                continue

            valores = custos_projetados[coluna_projetada]

            # Verificar valores positivos
            todos_positivos = (valores >= 0).all()
            if not todos_positivos:
                validacao["todos_positivos"] = False

            # Verificar valores nulos
            sem_nulos = not valores.isnull().any()
            if not sem_nulos:
                validacao["sem_valores_nulos"] = False

            # Verificar valores infinitos
            sem_infinitos = not np.isinf(valores).any()
            if not sem_infinitos:
                validacao["sem_valores_infinitos"] = False

            # Verificar se valores são razoáveis (dentro de 5x a média histórica)
            if categoria in self.dados_historicos.columns:
                media_historica = self.dados_historicos[categoria].mean()
                limite_superior = media_historica * 5
                valores_razoaveis = (valores <= limite_superior).all()
                if not valores_razoaveis:
                    validacao["valores_razoaveis"] = False

            validacao["detalhes_validacao"][categoria] = {
                "todos_positivos": todos_positivos,
                "sem_valores_nulos": sem_nulos,
                "sem_valores_infinitos": sem_infinitos,
                "valores_razoaveis": (
                    valores_razoaveis
                    if categoria in self.dados_historicos.columns
                    else True
                ),
            }

        # Verificar proporções entre categorias
        if "custo_total_projetado" in custos_projetados.columns:
            custo_total = custos_projetados["custo_total_projetado"]

            for categoria in self.categorias_custo:
                coluna_projetada = f"{categoria}_projetado"
                if coluna_projetada in custos_projetados.columns:
                    proporcao_projetada = (
                        custos_projetados[coluna_projetada].sum() / custo_total.sum()
                    )

                    # Comparar com proporção histórica
                    if (
                        categoria in self.dados_historicos.columns
                        and "custo_total" in self.dados_historicos.columns
                    ):
                        proporcao_historica = (
                            self.dados_historicos[categoria].sum()
                            / self.dados_historicos["custo_total"].sum()
                        )

                        # Verificar se a diferença é menor que 50%
                        diferenca_percentual = (
                            abs(proporcao_projetada - proporcao_historica)
                            / proporcao_historica
                        )
                        if diferenca_percentual > 0.5:  # 50% de diferença
                            validacao["proporcoes_consistentes"] = False

        # Resultado geral da validação
        validacao["validacao_passou"] = all(
            [
                validacao["todos_positivos"],
                validacao["sem_valores_nulos"],
                validacao["sem_valores_infinitos"],
                validacao["valores_razoaveis"],
                validacao["proporcoes_consistentes"],
            ]
        )

        if validacao["validacao_passou"]:
            logger.info("✓ Validação das projeções passou")
        else:
            logger.warning("⚠ Algumas validações das projeções falharam")

        return validacao

    def analisar_sensibilidade_custos(
        self,
        previsoes_demanda: pd.DataFrame,
        cenarios_variacao: List[float] = [-0.2, -0.1, 0.1, 0.2, 0.3],
    ) -> Dict[str, Any]:
        """
        Realiza análise de sensibilidade dos custos a variações na demanda.

        Args:
            previsoes_demanda: DataFrame com previsões de demanda
            cenarios_variacao: Lista de variações percentuais para análise

        Returns:
            Dict com análise de sensibilidade
        """
        logger.info("Realizando análise de sensibilidade de custos...")

        if self.dados_historicos is None:
            raise ValueError("Dados históricos não foram carregados")

        # Se não temos modelos de correlação, calcular primeiro
        if not self.modelos_correlacao:
            self.analisar_correlacao_demanda_custo()

        analise_sensibilidade = {
            "cenarios_analisados": cenarios_variacao,
            "data_analise": datetime.now().isoformat(),
            "resultados_por_cenario": {},
            "resumo_sensibilidade": {},
            "elasticidades_calculadas": {},
        }

        # Projeção base (sem variação)
        projecao_base = self.projetar_custos_futuros(
            previsoes_demanda, "regressao_linear"
        )
        custos_base = projecao_base["custos_projetados"]

        # Analisar cada cenário de variação
        for variacao in cenarios_variacao:
            logger.info(f"Analisando cenário com variação de {variacao*100:.1f}%...")

            # Criar previsões ajustadas
            previsoes_ajustadas = previsoes_demanda.copy()
            previsoes_ajustadas["previsao_demanda"] = previsoes_demanda[
                "previsao_demanda"
            ] * (1 + variacao)

            # Projetar custos para o cenário
            projecao_cenario = self.projetar_custos_futuros(
                previsoes_ajustadas, "regressao_linear"
            )
            custos_cenario = projecao_cenario["custos_projetados"]

            # Calcular impactos
            impactos_cenario = {}

            for categoria in self.categorias_custo + ["custo_total"]:
                coluna_base = (
                    f"{categoria}_projetado"
                    if categoria != "custo_total"
                    else "custo_total_projetado"
                )

                if (
                    coluna_base in custos_base.columns
                    and coluna_base in custos_cenario.columns
                ):
                    custo_base_total = custos_base[coluna_base].sum()
                    custo_cenario_total = custos_cenario[coluna_base].sum()

                    variacao_absoluta = custo_cenario_total - custo_base_total
                    variacao_percentual = (
                        (variacao_absoluta / custo_base_total)
                        if custo_base_total != 0
                        else 0
                    )

                    # Calcular elasticidade (variação % custo / variação % demanda)
                    elasticidade = (
                        (variacao_percentual / variacao) if variacao != 0 else 0
                    )

                    impactos_cenario[categoria] = {
                        "custo_base": float(custo_base_total),
                        "custo_cenario": float(custo_cenario_total),
                        "variacao_absoluta": float(variacao_absoluta),
                        "variacao_percentual": float(variacao_percentual),
                        "elasticidade": float(elasticidade),
                    }

            analise_sensibilidade["resultados_por_cenario"][
                f"variacao_{variacao*100:+.1f}%"
            ] = impactos_cenario

        # Calcular resumo da sensibilidade
        analise_sensibilidade["resumo_sensibilidade"] = (
            self._calcular_resumo_sensibilidade(
                analise_sensibilidade["resultados_por_cenario"]
            )
        )

        # Calcular elasticidades médias
        for categoria in self.categorias_custo + ["custo_total"]:
            elasticidades = []

            for cenario_key, cenario_data in analise_sensibilidade[
                "resultados_por_cenario"
            ].items():
                if categoria in cenario_data:
                    elasticidades.append(cenario_data[categoria]["elasticidade"])

            if elasticidades:
                analise_sensibilidade["elasticidades_calculadas"][categoria] = {
                    "elasticidade_media": float(np.mean(elasticidades)),
                    "elasticidade_mediana": float(np.median(elasticidades)),
                    "desvio_padrao": float(np.std(elasticidades)),
                    "min_elasticidade": float(np.min(elasticidades)),
                    "max_elasticidade": float(np.max(elasticidades)),
                }

        logger.info("Análise de sensibilidade concluída")

        return analise_sensibilidade

    def _calcular_resumo_sensibilidade(
        self, resultados_cenarios: Dict
    ) -> Dict[str, Any]:
        """
        Calcula resumo da análise de sensibilidade.

        Args:
            resultados_cenarios: Resultados por cenário

        Returns:
            Dict com resumo da sensibilidade
        """
        resumo = {
            "categoria_mais_sensivel": None,
            "categoria_menos_sensivel": None,
            "sensibilidade_media": {},
            "amplitude_variacao": {},
        }

        # Calcular sensibilidade média por categoria
        sensibilidades_por_categoria = {}

        for categoria in self.categorias_custo + ["custo_total"]:
            elasticidades = []
            variacoes_percentuais = []

            for cenario_data in resultados_cenarios.values():
                if categoria in cenario_data:
                    elasticidades.append(abs(cenario_data[categoria]["elasticidade"]))
                    variacoes_percentuais.append(
                        abs(cenario_data[categoria]["variacao_percentual"])
                    )

            if elasticidades:
                sensibilidades_por_categoria[categoria] = {
                    "elasticidade_media": np.mean(elasticidades),
                    "variacao_percentual_media": np.mean(variacoes_percentuais),
                    "amplitude_elasticidade": np.max(elasticidades)
                    - np.min(elasticidades),
                    "amplitude_variacao": np.max(variacoes_percentuais)
                    - np.min(variacoes_percentuais),
                }

        # Identificar categoria mais e menos sensível
        if sensibilidades_por_categoria:
            categoria_mais_sensivel = max(
                sensibilidades_por_categoria.keys(),
                key=lambda x: sensibilidades_por_categoria[x]["elasticidade_media"],
            )
            categoria_menos_sensivel = min(
                sensibilidades_por_categoria.keys(),
                key=lambda x: sensibilidades_por_categoria[x]["elasticidade_media"],
            )

            resumo["categoria_mais_sensivel"] = {
                "categoria": categoria_mais_sensivel,
                "elasticidade_media": sensibilidades_por_categoria[
                    categoria_mais_sensivel
                ]["elasticidade_media"],
            }

            resumo["categoria_menos_sensivel"] = {
                "categoria": categoria_menos_sensivel,
                "elasticidade_media": sensibilidades_por_categoria[
                    categoria_menos_sensivel
                ]["elasticidade_media"],
            }

        resumo["sensibilidade_media"] = sensibilidades_por_categoria

        return resumo

    def gerar_relatorio_completo(
        self, previsoes_demanda: pd.DataFrame
    ) -> Dict[str, Any]:
        """
        Gera relatório completo de estimativa de custos futuros.

        Args:
            previsoes_demanda: DataFrame com previsões de demanda

        Returns:
            Dict com relatório completo
        """
        logger.info("Gerando relatório completo de estimativa de custos futuros...")

        relatorio = {
            "data_geracao": datetime.now().isoformat(),
            "periodo_previsao": {
                "inicio": (
                    pd.to_datetime(previsoes_demanda["data"]).min().isoformat()
                    if "data" in previsoes_demanda.columns
                    else None
                ),
                "fim": (
                    pd.to_datetime(previsoes_demanda["data"]).max().isoformat()
                    if "data" in previsoes_demanda.columns
                    else None
                ),
                "num_meses": len(previsoes_demanda),
            },
            "analise_correlacao": {},
            "projecoes_custos": {},
            "analise_sensibilidade": {},
            "recomendacoes": [],
        }

        try:
            # 1. Análise de correlação
            relatorio["analise_correlacao"] = self.analisar_correlacao_demanda_custo()

            # 2. Projeções de custos
            relatorio["projecoes_custos"] = self.projetar_custos_futuros(
                previsoes_demanda
            )

            # 3. Análise de sensibilidade
            relatorio["analise_sensibilidade"] = self.analisar_sensibilidade_custos(
                previsoes_demanda
            )

            # 4. Gerar recomendações
            relatorio["recomendacoes"] = self._gerar_recomendacoes(relatorio)

            logger.info("Relatório completo gerado com sucesso")

        except Exception as e:
            logger.error(f"Erro ao gerar relatório completo: {str(e)}")
            relatorio["erro"] = str(e)

        return relatorio

    def _gerar_recomendacoes(self, relatorio: Dict) -> List[str]:
        """
        Gera recomendações baseadas na análise de custos futuros.

        Args:
            relatorio: Relatório com análises

        Returns:
            Lista de recomendações
        """
        recomendacoes = []

        try:
            # Recomendações baseadas na correlação
            if "analise_correlacao" in relatorio:
                correlacoes = relatorio["analise_correlacao"].get(
                    "correlacao_pearson", {}
                )

                for categoria, dados in correlacoes.items():
                    if dados.get("significativo", False):
                        if dados["coeficiente"] > 0.7:
                            recomendacoes.append(
                                f"Forte correlação positiva detectada entre demanda e {categoria} "
                                f"(r={dados['coeficiente']:.3f}). Monitorar custos desta categoria "
                                f"durante picos de demanda."
                            )
                        elif dados["coeficiente"] < 0.3:
                            recomendacoes.append(
                                f"Baixa correlação entre demanda e {categoria} "
                                f"(r={dados['coeficiente']:.3f}). Investigar oportunidades "
                                f"de otimização independente da demanda."
                            )

            # Recomendações baseadas na sensibilidade
            if "analise_sensibilidade" in relatorio:
                resumo_sens = relatorio["analise_sensibilidade"].get(
                    "resumo_sensibilidade", {}
                )

                if "categoria_mais_sensivel" in resumo_sens:
                    categoria = resumo_sens["categoria_mais_sensivel"]["categoria"]
                    elasticidade = resumo_sens["categoria_mais_sensivel"][
                        "elasticidade_media"
                    ]

                    recomendacoes.append(
                        f"Categoria {categoria} é a mais sensível a variações de demanda "
                        f"(elasticidade média: {elasticidade:.2f}). Priorizar controle "
                        f"de custos nesta categoria."
                    )

                if "categoria_menos_sensivel" in resumo_sens:
                    categoria = resumo_sens["categoria_menos_sensivel"]["categoria"]

                    recomendacoes.append(
                        f"Categoria {categoria} apresenta menor sensibilidade à demanda. "
                        f"Considerar estratégias de otimização de custos fixos."
                    )

            # Recomendações baseadas nas projeções
            if "projecoes_custos" in relatorio:
                estatisticas = relatorio["projecoes_custos"].get(
                    "estatisticas_projecao", {}
                )

                for categoria, dados in estatisticas.items():
                    cv = dados.get("coeficiente_variacao", 0)

                    if cv > 0.3:  # Alta variabilidade
                        recomendacoes.append(
                            f"Alta variabilidade projetada para {categoria} "
                            f"(CV={cv:.2f}). Implementar estratégias de gestão "
                            f"de risco para esta categoria."
                        )

            # Recomendação geral
            recomendacoes.append(
                "Revisar projeções mensalmente e ajustar estratégias de custos "
                "baseadas em dados atualizados de demanda."
            )

        except Exception as e:
            logger.warning(f"Erro ao gerar recomendações: {str(e)}")
            recomendacoes.append(
                "Erro ao gerar recomendações específicas. Revisar dados de entrada."
            )

        return recomendacoes

    def salvar_relatorio(self, relatorio: Dict, nome_arquivo: str = None) -> str:
        """
        Salva o relatório de estimativa de custos futuros.

        Args:
            relatorio: Relatório a ser salvo
            nome_arquivo: Nome do arquivo (opcional)

        Returns:
            Caminho do arquivo salvo
        """
        if nome_arquivo is None:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            nome_arquivo = f"relatorio_estimativa_custos_futuros_{timestamp}.json"

        caminho_arquivo = os.path.join(self.caminho_dados_gold, nome_arquivo)

        # Garantir que o diretório existe
        os.makedirs(self.caminho_dados_gold, exist_ok=True)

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
            elif isinstance(obj, pd.DataFrame):
                return obj.to_dict("records")
            elif isinstance(obj, dict):
                return {key: converter_numpy_types(value) for key, value in obj.items()}
            elif isinstance(obj, list):
                return [converter_numpy_types(item) for item in obj]
            elif isinstance(obj, pd.Timestamp):
                return obj.isoformat()
            return obj

        relatorio_serializavel = converter_numpy_types(relatorio)

        with open(caminho_arquivo, "w", encoding="utf-8") as f:
            json.dump(relatorio_serializavel, f, indent=2, ensure_ascii=False)

        logger.info(f"Relatório salvo em: {caminho_arquivo}")

        return caminho_arquivo


def processar_estimativa_custos_futuros(
    arquivo_previsoes: str = None,
    salvar_resultado: bool = True,
) -> Tuple[Dict[str, Any], str]:
    """
    Função principal para processar estimativa de custos futuros.

    Args:
        arquivo_previsoes: Nome do arquivo de previsões na camada Gold (None para usar o mais recente)
        salvar_resultado: Se deve salvar o resultado

    Returns:
        Tuple com relatório e caminho do arquivo salvo
    """
    logger.info("=== INICIANDO ESTIMATIVA DE CUSTOS FUTUROS ===")

    estimador = EstimadorCustosFuturos()

    try:
        # Carregar dados históricos
        estimador.carregar_dados_historicos()

        # Determinar arquivo de previsões
        if arquivo_previsoes is None:
            # Buscar arquivo mais recente
            import glob

            arquivos_previsoes = glob.glob("dados/gold/previsoes_demanda_*.csv")
            if not arquivos_previsoes:
                raise FileNotFoundError("Nenhum arquivo de previsões encontrado")

            arquivo_previsoes = max(arquivos_previsoes, key=os.path.getctime)
            caminho_previsoes = arquivo_previsoes
        else:
            caminho_previsoes = os.path.join("dados/gold", arquivo_previsoes)

        if not os.path.exists(caminho_previsoes):
            raise FileNotFoundError(
                f"Arquivo de previsões não encontrado: {caminho_previsoes}"
            )

        previsoes_demanda = pd.read_csv(caminho_previsoes)
        logger.info(
            f"Previsões de demanda carregadas: {len(previsoes_demanda)} registros"
        )

        # Gerar relatório completo
        relatorio = estimador.gerar_relatorio_completo(previsoes_demanda)

        # Salvar resultado se solicitado
        caminho_arquivo = None
        if salvar_resultado:
            caminho_arquivo = estimador.salvar_relatorio(relatorio)

        logger.info("=== ESTIMATIVA DE CUSTOS FUTUROS CONCLUÍDA ===")

        return relatorio, caminho_arquivo

    except Exception as e:
        logger.error(f"Erro durante estimativa de custos futuros: {str(e)}")
        raise


if __name__ == "__main__":
    """Execução principal do módulo."""
    try:
        relatorio, caminho_arquivo = processar_estimativa_custos_futuros()

        print("\n=== RESUMO DA ESTIMATIVA DE CUSTOS FUTUROS ===")

        if "projecoes_custos" in relatorio:
            estatisticas = relatorio["projecoes_custos"].get(
                "estatisticas_projecao", {}
            )

            if "custo_total" in estatisticas:
                print(
                    f"Custo total projetado (12 meses): R$ {estatisticas['custo_total']['custo_total_projetado']:.2f}"
                )
                print(
                    f"Custo médio mensal: R$ {estatisticas['custo_total']['custo_medio_mensal']:.2f}"
                )

        if "analise_sensibilidade" in relatorio:
            resumo_sens = relatorio["analise_sensibilidade"].get(
                "resumo_sensibilidade", {}
            )

            if "categoria_mais_sensivel" in resumo_sens:
                categoria = resumo_sens["categoria_mais_sensivel"]["categoria"]
                elasticidade = resumo_sens["categoria_mais_sensivel"][
                    "elasticidade_media"
                ]
                print(
                    f"Categoria mais sensível: {categoria} (elasticidade: {elasticidade:.2f})"
                )

        if "recomendacoes" in relatorio:
            print(
                f"\nNúmero de recomendações geradas: {len(relatorio['recomendacoes'])}"
            )

        if caminho_arquivo:
            print(f"\nRelatório salvo em: {caminho_arquivo}")

    except Exception as e:
        print(f"Erro na execução: {str(e)}")
        sys.exit(1)
