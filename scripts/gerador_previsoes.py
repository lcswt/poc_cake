"""
Módulo de geração de previsões para demanda futura.

Este módulo implementa a geração de previsões de 12 meses futuros,
cálculo de intervalos de confiança e validação das previsões geradas.
"""

import pandas as pd
import numpy as np
import pickle
import os
from datetime import datetime, timedelta
from dateutil.relativedelta import relativedelta
import logging
from typing import Dict, List, Tuple, Optional
import warnings
from scripts.persistencia_modelo import GerenciadorPersistenciaModelo

warnings.filterwarnings("ignore")

# Configurar logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class GeradorPrevisoes:
    """
    Classe responsável pela geração de previsões de demanda futura.
    """

    def __init__(self, caminho_modelos="modelos", caminho_dados_gold="dados/gold"):
        """
        Inicializa o gerador de previsões.

        Args:
            caminho_modelos (str): Caminho para a pasta de modelos
            caminho_dados_gold (str): Caminho para a pasta de dados Gold
        """
        self.caminho_modelos = caminho_modelos
        self.caminho_dados_gold = caminho_dados_gold
        self.modelo = None
        self.features_utilizadas = None
        self.dados_historicos = None
        self.ultima_data_historica = None

        # Inicializar gerenciador de persistência
        self.gerenciador_persistencia = GerenciadorPersistenciaModelo(caminho_modelos)

    def carregar_modelo_mais_recente(self) -> str:
        """
        Carrega o modelo mais recente disponível usando o sistema de versionamento.

        Returns:
            str: ID da versão do modelo carregado
        """
        logger.info("Carregando modelo mais recente com sistema de versionamento")

        try:
            # Tentar usar o sistema de versionamento primeiro
            dados_modelo = self.gerenciador_persistencia.carregar_modelo_mais_recente()

            self.modelo = dados_modelo["modelo"]
            self.features_utilizadas = dados_modelo["features_utilizadas"]

            id_versao = dados_modelo.get("metadados_versao", {}).get(
                "id_versao", "desconhecida"
            )

            logger.info(f"Modelo carregado via sistema de versionamento:")
            logger.info(f"  Versão: {id_versao}")
            logger.info(f"  Features: {len(self.features_utilizadas)}")

            return id_versao

        except FileNotFoundError:
            # Fallback para método legado se não houver modelos versionados
            logger.warning(
                "Nenhum modelo versionado encontrado, tentando método legado"
            )
            return self._carregar_modelo_legado()

    def _carregar_modelo_legado(self) -> str:
        """
        Método legado para carregar modelos (mantido para compatibilidade).

        Returns:
            str: Caminho do modelo carregado
        """
        # Listar todos os arquivos de modelo
        arquivos_modelo = [
            f
            for f in os.listdir(self.caminho_modelos)
            if f.startswith("xgboost_demanda_") and f.endswith(".pkl")
        ]

        if not arquivos_modelo:
            raise FileNotFoundError("Nenhum modelo encontrado na pasta de modelos")

        # Ordenar por data de modificação (mais recente primeiro)
        arquivos_modelo.sort(
            key=lambda x: os.path.getmtime(os.path.join(self.caminho_modelos, x)),
            reverse=True,
        )

        caminho_modelo = os.path.join(self.caminho_modelos, arquivos_modelo[0])
        return self.carregar_modelo(caminho_modelo)

    def carregar_modelo_por_versao(self, id_versao: str) -> str:
        """
        Carrega um modelo específico por ID de versão.

        Args:
            id_versao (str): ID da versão do modelo

        Returns:
            str: ID da versão carregada
        """
        logger.info(f"Carregando modelo versão: {id_versao}")

        dados_modelo = self.gerenciador_persistencia.carregar_modelo_por_versao(
            id_versao
        )

        self.modelo = dados_modelo["modelo"]
        self.features_utilizadas = dados_modelo["features_utilizadas"]

        logger.info(f"Modelo versão {id_versao} carregado com sucesso")

        return id_versao

    def listar_versoes_disponiveis(self) -> List[Dict]:
        """
        Lista todas as versões de modelos disponíveis.

        Returns:
            List[Dict]: Lista de informações das versões
        """
        return self.gerenciador_persistencia.listar_todas_versoes()

    def carregar_modelo(self, caminho_arquivo: str) -> str:
        """
        Carrega um modelo específico (método legado).

        Args:
            caminho_arquivo (str): Caminho para o arquivo do modelo

        Returns:
            str: Caminho do modelo carregado
        """
        logger.warning(
            "Método carregar_modelo() é legado. Use carregar_modelo_por_versao() para melhor controle."
        )

        if not os.path.exists(caminho_arquivo):
            raise FileNotFoundError(f"Arquivo não encontrado: {caminho_arquivo}")

        with open(caminho_arquivo, "rb") as f:
            dados_modelo = pickle.load(f)

        self.modelo = dados_modelo["modelo"]
        self.features_utilizadas = dados_modelo["features_utilizadas"]

        logger.info(f"Modelo carregado de: {caminho_arquivo}")
        logger.info(f"Features utilizadas: {len(self.features_utilizadas)}")

        return caminho_arquivo

    def carregar_dados_historicos(self, arquivo_features="ml_features_completo.csv"):
        """
        Carrega os dados históricos para usar como base para previsões.

        Args:
            arquivo_features (str): Nome do arquivo de features na camada Gold
        """
        caminho_arquivo = os.path.join(self.caminho_dados_gold, arquivo_features)

        if not os.path.exists(caminho_arquivo):
            raise FileNotFoundError(f"Arquivo não encontrado: {caminho_arquivo}")

        self.dados_historicos = pd.read_csv(caminho_arquivo)
        self.dados_historicos["data"] = pd.to_datetime(self.dados_historicos["data"])
        self.dados_historicos = self.dados_historicos.sort_values("data").reset_index(
            drop=True
        )

        self.ultima_data_historica = self.dados_historicos["data"].max()

        logger.info(
            f"Dados históricos carregados: {len(self.dados_historicos)} registros"
        )
        logger.info(f"Última data histórica: {self.ultima_data_historica}")

    def criar_features_futuras(
        self, data_inicio: datetime, num_meses: int = 12
    ) -> pd.DataFrame:
        """
        Cria features para datas futuras baseadas nos padrões históricos.

        Args:
            data_inicio (datetime): Data de início das previsões
            num_meses (int): Número de meses para prever

        Returns:
            pd.DataFrame: DataFrame com features para datas futuras
        """
        # Gerar datas futuras (mensais)
        datas_futuras = []
        data_atual = data_inicio

        for i in range(num_meses):
            data_atual = data_atual + relativedelta(months=1)
            # Usar o primeiro dia do mês para previsões mensais
            data_mes = data_atual.replace(day=1)
            datas_futuras.append(data_mes)

        # Criar DataFrame base
        df_futuro = pd.DataFrame({"data": datas_futuras})

        # Importar módulo de feriados
        import sys

        sys.path.append("utils")
        from feriados_brasileiros import FeriadosBrasileiros

        feriados_br = FeriadosBrasileiros()

        # Criar features temporais básicas
        df_futuro["mes"] = df_futuro["data"].dt.month
        df_futuro["dia_semana"] = (
            df_futuro["data"].dt.dayofweek + 1
        )  # 1=segunda, 7=domingo
        df_futuro["dia_ano"] = df_futuro["data"].dt.dayofyear
        df_futuro["ano"] = df_futuro["data"].dt.year
        df_futuro["trimestre"] = df_futuro["data"].dt.quarter
        df_futuro["semana_ano"] = df_futuro["data"].dt.isocalendar().week
        df_futuro["dia"] = df_futuro["data"].dt.day

        # Features de feriados e fins de semana
        df_futuro["eh_feriado"] = df_futuro["data"].apply(
            lambda x: feriados_br.eh_feriado(x.date())
        )
        df_futuro["eh_fim_semana"] = (df_futuro["dia_semana"] >= 6).astype(int)
        df_futuro["eh_dezembro"] = (df_futuro["mes"] == 12).astype(int)

        # Features trigonométricas
        df_futuro["mes_sin"] = np.sin(2 * np.pi * df_futuro["mes"] / 12)
        df_futuro["mes_cos"] = np.cos(2 * np.pi * df_futuro["mes"] / 12)
        df_futuro["dia_semana_sin"] = np.sin(2 * np.pi * df_futuro["dia_semana"] / 7)
        df_futuro["dia_semana_cos"] = np.cos(2 * np.pi * df_futuro["dia_semana"] / 7)
        df_futuro["dia_ano_sin"] = np.sin(2 * np.pi * df_futuro["dia_ano"] / 365)
        df_futuro["dia_ano_cos"] = np.cos(2 * np.pi * df_futuro["dia_ano"] / 365)

        # Features categóricas de tempo
        df_futuro["eh_inicio_mes"] = (df_futuro["dia"] <= 10).astype(int)
        df_futuro["eh_meio_mes"] = (
            (df_futuro["dia"] > 10) & (df_futuro["dia"] <= 20)
        ).astype(int)
        df_futuro["eh_fim_mes"] = (df_futuro["dia"] > 20).astype(int)

        # Features de dias da semana
        df_futuro["eh_segunda"] = (df_futuro["dia_semana"] == 1).astype(int)
        df_futuro["eh_sexta"] = (df_futuro["dia_semana"] == 5).astype(int)

        # Features de meses específicos
        df_futuro["eh_janeiro"] = (df_futuro["mes"] == 1).astype(int)
        df_futuro["eh_junho"] = (df_futuro["mes"] == 6).astype(int)
        df_futuro["eh_maio"] = (df_futuro["mes"] == 5).astype(int)
        df_futuro["eh_agosto"] = (df_futuro["mes"] == 8).astype(int)

        # Features de períodos
        df_futuro["eh_periodo_festas"] = (df_futuro["mes"] == 12).astype(int)
        df_futuro["eh_q1"] = (df_futuro["trimestre"] == 1).astype(int)
        df_futuro["eh_q2"] = (df_futuro["trimestre"] == 2).astype(int)
        df_futuro["eh_q3"] = (df_futuro["trimestre"] == 3).astype(int)
        df_futuro["eh_q4"] = (df_futuro["trimestre"] == 4).astype(int)

        # Features de estações (hemisfério sul)
        df_futuro["eh_verao"] = df_futuro["mes"].isin([12, 1, 2]).astype(int)
        df_futuro["eh_outono"] = df_futuro["mes"].isin([3, 4, 5]).astype(int)
        df_futuro["eh_inverno"] = df_futuro["mes"].isin([6, 7, 8]).astype(int)
        df_futuro["eh_primavera"] = df_futuro["mes"].isin([9, 10, 11]).astype(int)

        # Features de feriados específicos (aproximadas)
        df_futuro["eh_confraternizacao"] = (df_futuro["mes"] == 1).astype(int)
        df_futuro["eh_carnaval"] = (df_futuro["mes"] == 2).astype(int)
        df_futuro["eh_pascoa"] = (df_futuro["mes"] == 4).astype(int)
        df_futuro["eh_dia_trabalho"] = (df_futuro["mes"] == 5).astype(int)
        df_futuro["eh_independencia"] = (df_futuro["mes"] == 9).astype(int)
        df_futuro["eh_aparecida"] = (df_futuro["mes"] == 10).astype(int)
        df_futuro["eh_finados"] = (df_futuro["mes"] == 11).astype(int)
        df_futuro["eh_proclamacao"] = (df_futuro["mes"] == 11).astype(int)
        df_futuro["eh_natal"] = (df_futuro["mes"] == 12).astype(int)

        # Aproximar features de distância de feriados (simplificado)
        df_futuro["dias_ate_proximo_feriado"] = 30  # Valor médio
        df_futuro["dias_desde_ultimo_feriado"] = 30  # Valor médio
        df_futuro["eh_pre_feriado"] = 0
        df_futuro["eh_pos_feriado"] = 0

        # Features combinadas
        df_futuro["feriado_fim_semana"] = (
            df_futuro["eh_feriado"] * df_futuro["eh_fim_semana"]
        )
        df_futuro["dezembro_fim_semana"] = (
            df_futuro["eh_dezembro"] * df_futuro["eh_fim_semana"]
        )
        df_futuro["mes_dia_semana"] = df_futuro["mes"] * df_futuro["dia_semana"]
        df_futuro["trimestre_feriado"] = (
            df_futuro["trimestre"] * df_futuro["eh_feriado"]
        )

        # Preencher features baseadas em médias históricas
        df_futuro = self._preencher_features_historicas(df_futuro)

        return df_futuro

    def _preencher_features_historicas(self, df_futuro: pd.DataFrame):
        """
        Preenche features baseadas em padrões históricos.

        Args:
            df_futuro (pd.DataFrame): DataFrame com features futuras
        """
        if self.dados_historicos is None:
            raise ValueError("Dados históricos não foram carregados")

        # Calcular médias históricas por mês para features principais
        medias_mensais = (
            self.dados_historicos.groupby("mes")
            .agg(
                {
                    "demanda_total": "mean",
                    "receita_total": "mean",
                    "custo_total": "mean",
                    "margem": "mean",
                    "custo_ingredientes": "mean",
                    "custo_mao_obra": "mean",
                    "custo_energia": "mean",
                    "custo_logistica": "mean",
                }
            )
            .reset_index()
        )

        # Merge com dados futuros
        df_futuro = df_futuro.merge(medias_mensais, on="mes", how="left")

        # Preencher features de lag com últimos valores conhecidos
        ultimos_valores = self.dados_historicos.tail(30).mean()

        # Features de lag (usar médias dos últimos valores)
        for lag in [1, 7, 14, 30]:
            for col in [
                "demanda_total",
                "receita_total",
                "custo_total",
                "margem",
                "custo_ingredientes",
                "custo_mao_obra",
                "custo_energia",
                "custo_logistica",
            ]:
                col_lag = f"{col}_lag_{lag}d"
                if col_lag in self.features_utilizadas:
                    df_futuro[col_lag] = ultimos_valores.get(col, 0)

        # Features de médias móveis (usar médias históricas)
        for window in [3, 7, 14, 30]:
            for col in [
                "demanda_total",
                "receita_total",
                "custo_total",
                "margem",
                "custo_ingredientes",
                "custo_mao_obra",
                "custo_energia",
                "custo_logistica",
            ]:
                for suffix in ["ma", "ema", "std"]:
                    col_ma = f"{col}_{suffix}_{window}d"
                    if col_ma in self.features_utilizadas:
                        if suffix == "std":
                            df_futuro[col_ma] = (
                                ultimos_valores.get(col, 0) * 0.1
                            )  # 10% como desvio
                        else:
                            df_futuro[col_ma] = ultimos_valores.get(col, 0)

        # Features de sazonalidade (usar médias por mês)
        sazonalidade_mensal = (
            self.dados_historicos.groupby("mes")
            .agg(
                {
                    "demanda_total": lambda x: x.mean()
                    - self.dados_historicos["demanda_total"].mean(),
                    "receita_total": lambda x: x.mean()
                    - self.dados_historicos["receita_total"].mean(),
                    "custo_total": lambda x: x.mean()
                    - self.dados_historicos["custo_total"].mean(),
                    "margem": lambda x: x.mean()
                    - self.dados_historicos["margem"].mean(),
                }
            )
            .reset_index()
        )

        # Renomear colunas de sazonalidade
        for col in ["demanda_total", "receita_total", "custo_total", "margem"]:
            sazonalidade_mensal = sazonalidade_mensal.rename(
                columns={col: f"{col}_sazonalidade_mensal"}
            )

        df_futuro = df_futuro.merge(sazonalidade_mensal, on="mes", how="left")

        # Features de sazonalidade semanal (aproximação)
        for col in ["demanda_total", "receita_total", "custo_total", "margem"]:
            col_saz = f"{col}_sazonalidade_semanal"
            if col_saz in self.features_utilizadas:
                df_futuro[col_saz] = 0  # Simplificação

        # Features de dezembro vs média
        media_geral = self.dados_historicos["demanda_total"].mean()
        media_dezembro = self.dados_historicos[self.dados_historicos["mes"] == 12][
            "demanda_total"
        ].mean()

        for col in ["demanda_total", "receita_total", "custo_total", "margem"]:
            col_dez = f"{col}_dezembro_vs_media"
            if col_dez in self.features_utilizadas:
                if col in df_futuro.columns:
                    df_futuro[col_dez] = np.where(
                        df_futuro["mes"] == 12,
                        df_futuro[col] - df_futuro[col].mean(),
                        0,
                    )
                else:
                    df_futuro[col_dez] = 0

        # Features de tendência (simplificação)
        for col in [
            "demanda_total",
            "receita_total",
            "custo_total",
            "margem",
            "custo_ingredientes",
            "custo_mao_obra",
            "custo_energia",
            "custo_logistica",
        ]:
            for suffix in ["tendencia", "tendencia_30d"]:
                col_tend = f"{col}_{suffix}"
                if col_tend in self.features_utilizadas:
                    df_futuro[col_tend] = 0  # Simplificação

        # Índice de tempo
        if "indice_tempo" in self.features_utilizadas:
            max_indice = self.dados_historicos["indice_tempo"].max()
            df_futuro["indice_tempo"] = range(
                max_indice + 1, max_indice + 1 + len(df_futuro)
            )

        # Preencher valores faltantes com 0
        for feature in self.features_utilizadas:
            if feature not in df_futuro.columns:
                df_futuro[feature] = 0

        # Garantir que todas as features necessárias estão presentes
        df_futuro = df_futuro.reindex(
            columns=["data"] + self.features_utilizadas, fill_value=0
        )

        return df_futuro

    def gerar_previsoes_12_meses(self, incluir_intervalos_confianca=True) -> Dict:
        """
        Gera previsões para os próximos 12 meses.

        Args:
            incluir_intervalos_confianca (bool): Se deve calcular intervalos de confiança

        Returns:
            Dict: Dicionário com previsões e metadados
        """
        if self.modelo is None:
            raise ValueError("Modelo não foi carregado")

        if self.dados_historicos is None:
            raise ValueError("Dados históricos não foram carregados")

        logger.info("Gerando previsões para os próximos 12 meses")

        # Criar features para datas futuras
        df_futuro = self.criar_features_futuras(self.ultima_data_historica, 12)

        # Selecionar apenas as features utilizadas pelo modelo
        X_futuro = df_futuro[self.features_utilizadas]

        # Gerar previsões pontuais
        previsoes_pontuais = self.modelo.predict(X_futuro)

        # Calcular intervalos de confiança se solicitado
        intervalos_confianca = None
        if incluir_intervalos_confianca:
            intervalos_confianca = self._calcular_intervalos_confianca(
                X_futuro, previsoes_pontuais
            )

        # Criar DataFrame de resultados
        resultados = pd.DataFrame(
            {
                "data": df_futuro["data"],
                "mes": df_futuro["mes"],
                "ano": df_futuro["ano"],
                "previsao_demanda": previsoes_pontuais,
            }
        )

        if intervalos_confianca is not None:
            resultados["limite_inferior_95"] = intervalos_confianca[
                "limite_inferior_95"
            ]
            resultados["limite_superior_95"] = intervalos_confianca[
                "limite_superior_95"
            ]
            resultados["limite_inferior_80"] = intervalos_confianca[
                "limite_inferior_80"
            ]
            resultados["limite_superior_80"] = intervalos_confianca[
                "limite_superior_80"
            ]

        # Validar previsões
        validacao = self._validar_previsoes(resultados)

        # Preparar resultado final
        resultado_final = {
            "previsoes": resultados,
            "metadados": {
                "data_geracao": datetime.now().isoformat(),
                "ultima_data_historica": self.ultima_data_historica.isoformat(),
                "num_meses_previstos": 12,
                "modelo_utilizado": "XGBoost",
                "features_utilizadas": len(self.features_utilizadas),
                "incluir_intervalos_confianca": incluir_intervalos_confianca,
            },
            "validacao": validacao,
            "resumo_estatistico": self._calcular_resumo_estatistico(resultados),
        }

        logger.info("Previsões geradas com sucesso")
        logger.info(f"Demanda média prevista: {previsoes_pontuais.mean():.2f}")
        logger.info(
            f"Demanda total prevista (12 meses): {previsoes_pontuais.sum():.2f}"
        )

        return resultado_final

    def _calcular_intervalos_confianca(
        self, X_futuro: pd.DataFrame, previsoes: np.ndarray
    ) -> Dict:
        """
        Calcula intervalos de confiança para as previsões.

        Args:
            X_futuro (pd.DataFrame): Features futuras
            previsoes (np.ndarray): Previsões pontuais

        Returns:
            Dict: Intervalos de confiança
        """
        logger.info("Calculando intervalos de confiança")

        # Método 1: Baseado no erro histórico do modelo
        # Calcular erro histórico usando dados de validação
        dados_validacao = self.dados_historicos.tail(
            int(len(self.dados_historicos) * 0.2)
        )
        X_val = dados_validacao[self.features_utilizadas].dropna()
        y_val = dados_validacao["demanda_total"].iloc[-len(X_val) :]

        if len(X_val) > 0:
            previsoes_val = self.modelo.predict(X_val)
            residuos = y_val - previsoes_val
            erro_padrao_base = np.std(residuos)
        else:
            # Fallback: usar 15% da média como erro padrão
            erro_padrao_base = np.mean(previsoes) * 0.15

        # Calcular intervalos de confiança com incerteza crescente
        # A incerteza aumenta com o horizonte de previsão (raiz quadrada do tempo)
        num_periodos = len(previsoes)
        horizonte = np.arange(1, num_periodos + 1)

        # Fator de crescimento da incerteza: sqrt(horizonte)
        # Isso reflete que a incerteza acumula ao longo do tempo
        fator_crescimento = np.sqrt(horizonte)

        # Erro padrão crescente para cada período
        erro_padrao_crescente = erro_padrao_base * fator_crescimento

        # 95% de confiança (aproximadamente 1.96 * erro_padrao)
        margem_95 = 1.96 * erro_padrao_crescente
        # 80% de confiança (aproximadamente 1.28 * erro_padrao)
        margem_80 = 1.28 * erro_padrao_crescente

        intervalos = {
            "limite_inferior_95": previsoes - margem_95,
            "limite_superior_95": previsoes + margem_95,
            "limite_inferior_80": previsoes - margem_80,
            "limite_superior_80": previsoes + margem_80,
            "erro_padrao": erro_padrao_base,
            "metodo": "erro_historico_crescente",
        }

        # Garantir que limites inferiores não sejam negativos
        intervalos["limite_inferior_95"] = np.maximum(
            intervalos["limite_inferior_95"], 0
        )
        intervalos["limite_inferior_80"] = np.maximum(
            intervalos["limite_inferior_80"], 0
        )

        logger.info(f"Erro padrão base estimado: {erro_padrao_base:.2f}")
        logger.info(
            f"Incerteza cresce de {erro_padrao_base:.2f} (mês 1) até {erro_padrao_crescente[-1]:.2f} (mês {num_periodos})"
        )

        return intervalos

    def _validar_previsoes(self, previsoes_df: pd.DataFrame) -> Dict:
        """
        Valida as previsões geradas.

        Args:
            previsoes_df (pd.DataFrame): DataFrame com previsões

        Returns:
            Dict: Resultado da validação
        """
        logger.info("Validando previsões geradas")

        validacao = {
            "num_previsoes": int(len(previsoes_df)),
            "todas_positivas": bool((previsoes_df["previsao_demanda"] > 0).all()),
            "sem_valores_nulos": bool(
                not previsoes_df["previsao_demanda"].isnull().any()
            ),
            "sem_valores_infinitos": bool(
                not np.isinf(previsoes_df["previsao_demanda"]).any()
            ),
            "cobertura_12_meses": bool(len(previsoes_df) == 12),
            "datas_sequenciais": bool(
                self._verificar_datas_sequenciais(previsoes_df["data"])
            ),
            "valores_razoaveis": bool(
                self._verificar_valores_razoaveis(previsoes_df["previsao_demanda"])
            ),
            "sazonalidade_dezembro": bool(
                self._verificar_sazonalidade_dezembro(previsoes_df)
            ),
        }

        # Verificar se passou em todas as validações
        validacao["validacao_passou"] = bool(
            all(
                [
                    validacao["todas_positivas"],
                    validacao["sem_valores_nulos"],
                    validacao["sem_valores_infinitos"],
                    validacao["cobertura_12_meses"],
                    validacao["datas_sequenciais"],
                    validacao["valores_razoaveis"],
                ]
            )
        )

        if validacao["validacao_passou"]:
            logger.info("✓ Todas as validações passaram")
        else:
            logger.warning("⚠ Algumas validações falharam")
            for chave, valor in validacao.items():
                if chave.endswith("_passou") or chave == "validacao_passou":
                    continue
                if not valor:
                    logger.warning(f"  - {chave}: {valor}")

        return validacao

    def _verificar_datas_sequenciais(self, datas: pd.Series) -> bool:
        """
        Verifica se as datas são sequenciais (mensais).

        Args:
            datas (pd.Series): Série com datas

        Returns:
            bool: True se as datas são sequenciais
        """
        datas_ordenadas = datas.sort_values()

        for i in range(1, len(datas_ordenadas)):
            data_anterior = datas_ordenadas.iloc[i - 1]
            data_atual = datas_ordenadas.iloc[i]

            # Verificar se a diferença é aproximadamente 1 mês
            diferenca = (data_atual.year - data_anterior.year) * 12 + (
                data_atual.month - data_anterior.month
            )

            if diferenca != 1:
                return False

        return True

    def _verificar_valores_razoaveis(self, previsoes: pd.Series) -> bool:
        """
        Verifica se os valores previstos são razoáveis.

        Args:
            previsoes (pd.Series): Série com previsões

        Returns:
            bool: True se os valores são razoáveis
        """
        if self.dados_historicos is None:
            return True

        # Calcular estatísticas históricas
        demanda_historica = self.dados_historicos["demanda_total"]
        media_historica = demanda_historica.mean()
        std_historica = demanda_historica.std()

        # Verificar se as previsões estão dentro de 3 desvios padrão da média histórica
        limite_inferior = media_historica - 3 * std_historica
        limite_superior = media_historica + 3 * std_historica

        valores_razoaveis = (
            (previsoes >= limite_inferior) & (previsoes <= limite_superior)
        ).all()

        return valores_razoaveis

    def _verificar_sazonalidade_dezembro(self, previsoes_df: pd.DataFrame) -> bool:
        """
        Verifica se dezembro tem demanda maior que a média (sazonalidade esperada).

        Args:
            previsoes_df (pd.DataFrame): DataFrame com previsões

        Returns:
            bool: True se dezembro tem demanda maior
        """
        dezembro_df = previsoes_df[previsoes_df["mes"] == 12]

        if len(dezembro_df) == 0:
            return True  # Não há dezembro nas previsões

        demanda_dezembro = dezembro_df["previsao_demanda"].mean()
        demanda_media = previsoes_df["previsao_demanda"].mean()

        # Dezembro deve ter pelo menos 5% mais demanda que a média
        return demanda_dezembro > demanda_media * 1.05

    def _calcular_resumo_estatistico(self, previsoes_df: pd.DataFrame) -> Dict:
        """
        Calcula resumo estatístico das previsões.

        Args:
            previsoes_df (pd.DataFrame): DataFrame com previsões

        Returns:
            Dict: Resumo estatístico
        """
        previsoes = previsoes_df["previsao_demanda"]

        resumo = {
            "demanda_total_12_meses": float(previsoes.sum()),
            "demanda_media_mensal": float(previsoes.mean()),
            "demanda_mediana_mensal": float(previsoes.median()),
            "demanda_min_mensal": float(previsoes.min()),
            "demanda_max_mensal": float(previsoes.max()),
            "desvio_padrao_mensal": float(previsoes.std()),
            "coeficiente_variacao": float(previsoes.std() / previsoes.mean()),
            "mes_maior_demanda": int(previsoes_df.loc[previsoes.idxmax(), "mes"]),
            "mes_menor_demanda": int(previsoes_df.loc[previsoes.idxmin(), "mes"]),
        }

        # Comparação com dados históricos se disponível
        if self.dados_historicos is not None:
            demanda_historica = self.dados_historicos["demanda_total"]
            resumo["comparacao_historica"] = {
                "media_historica": float(demanda_historica.mean()),
                "variacao_percentual_media": float(
                    (resumo["demanda_media_mensal"] - demanda_historica.mean())
                    / demanda_historica.mean()
                    * 100
                ),
            }

        return resumo

    def salvar_previsoes(self, previsoes_dict: Dict, nome_arquivo: str = None) -> str:
        """
        Salva as previsões em arquivo CSV.

        Args:
            previsoes_dict (Dict): Dicionário com previsões
            nome_arquivo (str, optional): Nome do arquivo

        Returns:
            str: Caminho do arquivo salvo
        """
        if nome_arquivo is None:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            nome_arquivo = f"previsoes_demanda_{timestamp}.csv"

        caminho_arquivo = os.path.join(self.caminho_dados_gold, nome_arquivo)

        # Salvar DataFrame de previsões
        previsoes_dict["previsoes"].to_csv(caminho_arquivo, index=False)

        # Salvar metadados em arquivo JSON
        nome_metadados = nome_arquivo.replace(".csv", "_metadados.json")
        caminho_metadados = os.path.join(self.caminho_dados_gold, nome_metadados)

        import json

        metadados_completos = {
            "metadados": previsoes_dict["metadados"],
            "validacao": previsoes_dict["validacao"],
            "resumo_estatistico": previsoes_dict["resumo_estatistico"],
        }

        with open(caminho_metadados, "w", encoding="utf-8") as f:
            json.dump(metadados_completos, f, indent=2, ensure_ascii=False)

        logger.info(f"Previsões salvas em: {caminho_arquivo}")
        logger.info(f"Metadados salvos em: {caminho_metadados}")

        return caminho_arquivo

    def pipeline_previsoes_completo(self, salvar_resultados=True) -> Dict:
        """
        Executa o pipeline completo de geração de previsões.

        Args:
            salvar_resultados (bool): Se deve salvar os resultados

        Returns:
            Dict: Resultados completos das previsões
        """
        logger.info("=== Iniciando Pipeline de Previsões Completo ===")

        # 1. Carregar modelo mais recente
        self.carregar_modelo_mais_recente()

        # 2. Carregar dados históricos
        self.carregar_dados_historicos()

        # 3. Gerar previsões
        resultados = self.gerar_previsoes_12_meses(incluir_intervalos_confianca=True)

        # 4. Salvar resultados se solicitado
        if salvar_resultados:
            caminho_arquivo = self.salvar_previsoes(resultados)
            resultados["caminho_arquivo"] = caminho_arquivo

        logger.info("=== Pipeline de Previsões Concluído ===")

        return resultados


def main():
    """
    Função principal para executar a geração de previsões.
    """
    try:
        # Criar instância do gerador
        gerador = GeradorPrevisoes()

        # Executar pipeline completo
        resultados = gerador.pipeline_previsoes_completo()

        print("\n=== RESULTADOS DAS PREVISÕES ===")

        # Mostrar resumo estatístico
        resumo = resultados["resumo_estatistico"]
        print(
            f"Demanda total prevista (12 meses): {resumo['demanda_total_12_meses']:.2f}"
        )
        print(f"Demanda média mensal: {resumo['demanda_media_mensal']:.2f}")
        print(f"Mês de maior demanda: {resumo['mes_maior_demanda']}")
        print(f"Mês de menor demanda: {resumo['mes_menor_demanda']}")

        # Mostrar validação
        validacao = resultados["validacao"]
        print(
            f"\nValidação das previsões: {'✓ PASSOU' if validacao['validacao_passou'] else '✗ FALHOU'}"
        )

        # Mostrar comparação histórica se disponível
        if "comparacao_historica" in resumo:
            comp = resumo["comparacao_historica"]
            print(
                f"Variação vs média histórica: {comp['variacao_percentual_media']:.1f}%"
            )

        # Mostrar previsões mensais
        print("\nPrevisões mensais:")
        previsoes_df = resultados["previsoes"]
        for _, row in previsoes_df.iterrows():
            data_str = row["data"].strftime("%Y-%m")
            demanda = row["previsao_demanda"]

            if "limite_inferior_95" in row:
                inf_95 = row["limite_inferior_95"]
                sup_95 = row["limite_superior_95"]
                print(
                    f"  {data_str}: {demanda:.0f} (IC 95%: {inf_95:.0f} - {sup_95:.0f})"
                )
            else:
                print(f"  {data_str}: {demanda:.0f}")

        if "caminho_arquivo" in resultados:
            print(f"\nResultados salvos em: {resultados['caminho_arquivo']}")

    except Exception as e:
        logger.error(f"Erro durante a geração de previsões: {str(e)}")
        raise


if __name__ == "__main__":
    main()
