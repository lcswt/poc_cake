"""
Módulo de criação de features para Machine Learning.

Este módulo implementa funcionalidades para:
- Criar dataset com features temporais e sazonais
- Adicionar indicadores de feriados brasileiros
- Implementar features de lag e médias móveis

Requisitos atendidos: 3.2
"""

import pandas as pd
import numpy as np
from datetime import datetime, timedelta
from typing import Dict, List, Tuple, Optional, Any
import logging
import os
import sys

# Adicionar o diretório utils ao path para importar feriados
sys.path.append(os.path.join(os.path.dirname(__file__), "..", "utils"))
from feriados_brasileiros import FeriadosBrasileiros

# Configurar logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class CriadorFeaturesML:
    """
    Classe responsável pela criação de features específicas para Machine Learning.

    Implementa features temporais, sazonais, de lag, médias móveis e indicadores
    de feriados brasileiros para previsão de demanda.
    """

    def __init__(self):
        """Inicializa o criador de features ML."""
        self.feriados = FeriadosBrasileiros()
        logger.info("CriadorFeaturesML inicializado")

    def criar_features_temporais(
        self, df: pd.DataFrame, coluna_data: str = "data"
    ) -> pd.DataFrame:
        """
        Cria features temporais abrangentes para ML.

        Args:
            df: DataFrame com dados
            coluna_data: Nome da coluna de data

        Returns:
            DataFrame com features temporais adicionadas
        """
        logger.info("Criando features temporais para ML...")

        df_features = df.copy()
        df_features[coluna_data] = pd.to_datetime(df_features[coluna_data])

        # Features básicas de tempo
        df_features["ano"] = df_features[coluna_data].dt.year
        df_features["mes"] = df_features[coluna_data].dt.month
        df_features["dia"] = df_features[coluna_data].dt.day
        df_features["dia_semana"] = df_features[
            coluna_data
        ].dt.dayofweek  # 0=Segunda, 6=Domingo
        df_features["dia_ano"] = df_features[coluna_data].dt.dayofyear
        df_features["semana_ano"] = df_features[coluna_data].dt.isocalendar().week
        df_features["trimestre"] = df_features[coluna_data].dt.quarter

        # Features cíclicas (importantes para ML)
        # Transformar variáveis cíclicas em sin/cos para preservar continuidade
        df_features["mes_sin"] = np.sin(2 * np.pi * df_features["mes"] / 12)
        df_features["mes_cos"] = np.cos(2 * np.pi * df_features["mes"] / 12)
        df_features["dia_semana_sin"] = np.sin(
            2 * np.pi * df_features["dia_semana"] / 7
        )
        df_features["dia_semana_cos"] = np.cos(
            2 * np.pi * df_features["dia_semana"] / 7
        )
        df_features["dia_ano_sin"] = np.sin(2 * np.pi * df_features["dia_ano"] / 365)
        df_features["dia_ano_cos"] = np.cos(2 * np.pi * df_features["dia_ano"] / 365)

        # Features de período
        df_features["eh_inicio_mes"] = (df_features["dia"] <= 5).astype(int)
        df_features["eh_meio_mes"] = (
            (df_features["dia"] > 5) & (df_features["dia"] <= 25)
        ).astype(int)
        df_features["eh_fim_mes"] = (df_features["dia"] > 25).astype(int)

        # Features de fim de semana
        df_features["eh_fim_semana"] = (df_features["dia_semana"] >= 5).astype(int)
        df_features["eh_segunda"] = (df_features["dia_semana"] == 0).astype(int)
        df_features["eh_sexta"] = (df_features["dia_semana"] == 4).astype(int)

        logger.info(
            f"Features temporais criadas: {len(df_features.columns) - len(df.columns)} novas colunas"
        )
        return df_features

    def criar_features_sazonais(
        self, df: pd.DataFrame, coluna_data: str = "data"
    ) -> pd.DataFrame:
        """
        Cria features sazonais específicas para o negócio de bolos.

        Args:
            df: DataFrame com dados
            coluna_data: Nome da coluna de data

        Returns:
            DataFrame com features sazonais adicionadas
        """
        logger.info("Criando features sazonais para ML...")

        df_features = df.copy()
        df_features[coluna_data] = pd.to_datetime(df_features[coluna_data])

        # Sazonalidade mensal específica para bolos
        df_features["eh_dezembro"] = (df_features[coluna_data].dt.month == 12).astype(
            int
        )
        df_features["eh_janeiro"] = (df_features[coluna_data].dt.month == 1).astype(int)
        df_features["eh_junho"] = (df_features[coluna_data].dt.month == 6).astype(
            int
        )  # Festa Junina
        df_features["eh_maio"] = (df_features[coluna_data].dt.month == 5).astype(
            int
        )  # Dia das Mães
        df_features["eh_agosto"] = (df_features[coluna_data].dt.month == 8).astype(
            int
        )  # Dia dos Pais

        # Períodos de alta demanda
        df_features["eh_periodo_festas"] = (
            (df_features[coluna_data].dt.month == 12)  # Dezembro
            | (df_features[coluna_data].dt.month == 1)  # Janeiro
        ).astype(int)

        # Trimestres com características específicas
        df_features["eh_q1"] = (df_features[coluna_data].dt.quarter == 1).astype(
            int
        )  # Verão
        df_features["eh_q2"] = (df_features[coluna_data].dt.quarter == 2).astype(
            int
        )  # Outono
        df_features["eh_q3"] = (df_features[coluna_data].dt.quarter == 3).astype(
            int
        )  # Inverno
        df_features["eh_q4"] = (df_features[coluna_data].dt.quarter == 4).astype(
            int
        )  # Primavera

        # Estações do ano (hemisfério sul)
        mes = df_features[coluna_data].dt.month
        df_features["eh_verao"] = ((mes == 12) | (mes <= 2)).astype(int)
        df_features["eh_outono"] = ((mes >= 3) & (mes <= 5)).astype(int)
        df_features["eh_inverno"] = ((mes >= 6) & (mes <= 8)).astype(int)
        df_features["eh_primavera"] = ((mes >= 9) & (mes <= 11)).astype(int)

        logger.info(
            f"Features sazonais criadas: {len(df_features.columns) - len(df.columns)} novas colunas"
        )
        return df_features

    def criar_features_feriados(
        self, df: pd.DataFrame, coluna_data: str = "data"
    ) -> pd.DataFrame:
        """
        Cria features detalhadas de feriados brasileiros.

        Args:
            df: DataFrame com dados
            coluna_data: Nome da coluna de data

        Returns:
            DataFrame com features de feriados adicionadas
        """
        logger.info("Criando features de feriados brasileiros para ML...")

        df_features = df.copy()
        df_features[coluna_data] = pd.to_datetime(df_features[coluna_data])

        # Aplicar identificação de feriados
        for idx, row in df_features.iterrows():
            data = row[coluna_data].date()
            eh_feriado = self.feriados.eh_feriado(data)
            df_features.at[idx, "eh_feriado"] = eh_feriado

            # Obter nome do feriado se aplicável
            nome_feriado = ""
            if eh_feriado:
                feriados_ano = self.feriados.obter_todos_feriados(data.year)
                nome_feriado = feriados_ano.get(data, "")
            df_features.at[idx, "nome_feriado"] = nome_feriado

        # Features específicas de feriados importantes
        df_features["eh_confraternizacao"] = (
            df_features["nome_feriado"]
            .str.contains("Confraternização", na=False)
            .astype(int)
        )
        df_features["eh_carnaval"] = (
            df_features["nome_feriado"].str.contains("Carnaval", na=False).astype(int)
        )
        df_features["eh_pascoa"] = (
            df_features["nome_feriado"].str.contains("Páscoa", na=False).astype(int)
        )
        df_features["eh_dia_trabalho"] = (
            df_features["nome_feriado"]
            .str.contains("Trabalhador", na=False)
            .astype(int)
        )
        df_features["eh_independencia"] = (
            df_features["nome_feriado"]
            .str.contains("Independência", na=False)
            .astype(int)
        )
        df_features["eh_aparecida"] = (
            df_features["nome_feriado"].str.contains("Aparecida", na=False).astype(int)
        )
        df_features["eh_finados"] = (
            df_features["nome_feriado"].str.contains("Finados", na=False).astype(int)
        )
        df_features["eh_proclamacao"] = (
            df_features["nome_feriado"]
            .str.contains("Proclamação", na=False)
            .astype(int)
        )
        df_features["eh_natal"] = (
            df_features["nome_feriado"].str.contains("Natal", na=False).astype(int)
        )

        # Features de proximidade de feriados
        df_features["dias_ate_proximo_feriado"] = 0
        df_features["dias_desde_ultimo_feriado"] = 0

        # Calcular distância para feriados
        for idx, row in df_features.iterrows():
            data_atual = row[coluna_data].date()

            # Encontrar próximo feriado
            dias_ate = 365  # Valor máximo
            for i in range(1, 366):  # Procurar até 1 ano à frente
                data_futura = data_atual + timedelta(days=i)
                if self.feriados.eh_feriado(data_futura):
                    dias_ate = i
                    break
            df_features.at[idx, "dias_ate_proximo_feriado"] = dias_ate

            # Encontrar último feriado
            dias_desde = 365  # Valor máximo
            for i in range(1, 366):  # Procurar até 1 ano atrás
                data_passada = data_atual - timedelta(days=i)
                if self.feriados.eh_feriado(data_passada):
                    dias_desde = i
                    break
            df_features.at[idx, "dias_desde_ultimo_feriado"] = dias_desde

        # Features de período pré/pós feriado
        df_features["eh_pre_feriado"] = (
            df_features["dias_ate_proximo_feriado"] <= 3
        ).astype(int)
        df_features["eh_pos_feriado"] = (
            df_features["dias_desde_ultimo_feriado"] <= 3
        ).astype(int)

        logger.info(
            f"Features de feriados criadas: {len(df_features.columns) - len(df.columns)} novas colunas"
        )
        return df_features

    def criar_features_lag(
        self,
        df: pd.DataFrame,
        colunas_numericas: List[str],
        lags: List[int] = [1, 7, 14, 30],
    ) -> pd.DataFrame:
        """
        Cria features de lag (valores anteriores) para variáveis numéricas.

        Args:
            df: DataFrame com dados ordenados por data
            colunas_numericas: Lista de colunas para criar lags
            lags: Lista de períodos de lag em dias

        Returns:
            DataFrame com features de lag adicionadas
        """
        logger.info(f"Criando features de lag para {len(colunas_numericas)} colunas...")

        df_features = df.copy()

        for coluna in colunas_numericas:
            if coluna in df_features.columns:
                for lag in lags:
                    nome_feature = f"{coluna}_lag_{lag}d"
                    df_features[nome_feature] = df_features[coluna].shift(lag)

                    # Preencher valores iniciais com a média da coluna
                    if df_features[nome_feature].isna().sum() > 0:
                        media_coluna = df_features[coluna].mean()
                        df_features[nome_feature] = df_features[nome_feature].fillna(
                            media_coluna
                        )

        logger.info(
            f"Features de lag criadas: {len(colunas_numericas) * len(lags)} novas colunas"
        )
        return df_features

    def criar_features_medias_moveis(
        self,
        df: pd.DataFrame,
        colunas_numericas: List[str],
        janelas: List[int] = [3, 7, 14, 30],
    ) -> pd.DataFrame:
        """
        Cria features de médias móveis para variáveis numéricas.

        Args:
            df: DataFrame com dados ordenados por data
            colunas_numericas: Lista de colunas para criar médias móveis
            janelas: Lista de janelas em dias

        Returns:
            DataFrame com features de médias móveis adicionadas
        """
        logger.info(
            f"Criando features de médias móveis para {len(colunas_numericas)} colunas..."
        )

        df_features = df.copy()

        for coluna in colunas_numericas:
            if coluna in df_features.columns:
                for janela in janelas:
                    # Média móvel simples
                    nome_ma = f"{coluna}_ma_{janela}d"
                    df_features[nome_ma] = (
                        df_features[coluna]
                        .rolling(window=janela, min_periods=1, center=False)
                        .mean()
                    )

                    # Média móvel exponencial
                    nome_ema = f"{coluna}_ema_{janela}d"
                    df_features[nome_ema] = (
                        df_features[coluna].ewm(span=janela, adjust=False).mean()
                    )

                    # Desvio padrão móvel
                    nome_std = f"{coluna}_std_{janela}d"
                    df_features[nome_std] = (
                        df_features[coluna]
                        .rolling(window=janela, min_periods=1, center=False)
                        .std()
                        .fillna(0)
                    )

        logger.info(
            f"Features de médias móveis criadas: {len(colunas_numericas) * len(janelas) * 3} novas colunas"
        )
        return df_features

    def criar_features_tendencia(
        self, df: pd.DataFrame, colunas_numericas: List[str], janela: int = 30
    ) -> pd.DataFrame:
        """
        Cria features de tendência usando regressão linear móvel.

        Args:
            df: DataFrame com dados ordenados por data
            colunas_numericas: Lista de colunas para calcular tendência
            janela: Janela para cálculo da tendência

        Returns:
            DataFrame com features de tendência adicionadas
        """
        logger.info(
            f"Criando features de tendência para {len(colunas_numericas)} colunas..."
        )

        df_features = df.copy()

        for coluna in colunas_numericas:
            if coluna in df_features.columns:
                tendencia_values = []

                for i in range(len(df_features)):
                    inicio = max(0, i - janela + 1)
                    fim = i + 1

                    x = np.array(range(fim - inicio))
                    y = df_features[coluna].iloc[inicio:fim].values

                    if len(x) > 1 and not np.all(np.isnan(y)):
                        # Remover valores NaN
                        mask = ~np.isnan(y)
                        if np.sum(mask) > 1:
                            x_clean = x[mask]
                            y_clean = y[mask]

                            # Calcular coeficiente angular (tendência)
                            coef = np.polyfit(x_clean, y_clean, 1)[0]
                            tendencia_values.append(coef)
                        else:
                            tendencia_values.append(0)
                    else:
                        tendencia_values.append(0)

                df_features[f"{coluna}_tendencia_{janela}d"] = tendencia_values

        logger.info(
            f"Features de tendência criadas: {len(colunas_numericas)} novas colunas"
        )
        return df_features

    def criar_features_interacao(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Cria features de interação entre variáveis importantes.

        Args:
            df: DataFrame com features básicas

        Returns:
            DataFrame com features de interação adicionadas
        """
        logger.info("Criando features de interação...")

        df_features = df.copy()

        # Interações temporais com feriados
        if (
            "eh_feriado" in df_features.columns
            and "eh_fim_semana" in df_features.columns
        ):
            df_features["feriado_fim_semana"] = (
                df_features["eh_feriado"] * df_features["eh_fim_semana"]
            )

        # Interações sazonais
        if (
            "eh_dezembro" in df_features.columns
            and "eh_fim_semana" in df_features.columns
        ):
            df_features["dezembro_fim_semana"] = (
                df_features["eh_dezembro"] * df_features["eh_fim_semana"]
            )

        # Interação entre mês e dia da semana
        if "mes" in df_features.columns and "dia_semana" in df_features.columns:
            df_features["mes_dia_semana"] = (
                df_features["mes"] * df_features["dia_semana"]
            )

        # Interação entre trimestre e feriado
        if "trimestre" in df_features.columns and "eh_feriado" in df_features.columns:
            df_features["trimestre_feriado"] = (
                df_features["trimestre"] * df_features["eh_feriado"]
            )

        logger.info(
            f"Features de interação criadas: {len(df_features.columns) - len(df.columns)} novas colunas"
        )
        return df_features

    def criar_dataset_ml_completo(self, dados_agregados: pd.DataFrame) -> pd.DataFrame:
        """
        Cria dataset completo com todas as features para ML.

        Args:
            dados_agregados: DataFrame com dados agregados da camada Gold

        Returns:
            DataFrame com todas as features para ML
        """
        logger.info("=== CRIANDO DATASET COMPLETO PARA ML ===")

        # Garantir que os dados estão ordenados por data
        df_ml = dados_agregados.copy()
        df_ml["data"] = pd.to_datetime(df_ml["data"])
        df_ml = df_ml.sort_values("data").reset_index(drop=True)

        # 1. Features temporais
        df_ml = self.criar_features_temporais(df_ml)

        # 2. Features sazonais
        df_ml = self.criar_features_sazonais(df_ml)

        # 3. Features de feriados brasileiros
        df_ml = self.criar_features_feriados(df_ml)

        # 4. Definir colunas numéricas para lag e médias móveis
        colunas_numericas = [
            "demanda_total",
            "receita_total",
            "custo_total",
            "margem",
            "custo_ingredientes",
            "custo_mao_obra",
            "custo_energia",
            "custo_logistica",
        ]

        # Filtrar apenas colunas que existem no DataFrame
        colunas_numericas = [col for col in colunas_numericas if col in df_ml.columns]

        # 5. Features de lag
        df_ml = self.criar_features_lag(df_ml, colunas_numericas, [1, 7, 14, 30])

        # 6. Features de médias móveis
        df_ml = self.criar_features_medias_moveis(
            df_ml, colunas_numericas, [3, 7, 14, 30]
        )

        # 7. Features de tendência
        df_ml = self.criar_features_tendencia(df_ml, colunas_numericas, 30)

        # 8. Features de interação
        df_ml = self.criar_features_interacao(df_ml)

        # 9. Adicionar índice temporal
        df_ml["indice_tempo"] = range(len(df_ml))

        # 10. Remover colunas desnecessárias para ML
        colunas_remover = ["nome_feriado"]  # Manter apenas indicadores binários
        colunas_remover = [col for col in colunas_remover if col in df_ml.columns]
        if colunas_remover:
            df_ml = df_ml.drop(columns=colunas_remover)

        logger.info(f"Dataset ML completo criado com {len(df_ml.columns)} features")
        logger.info(f"Período: {df_ml['data'].min()} a {df_ml['data'].max()}")
        logger.info(f"Total de registros: {len(df_ml)}")

        return df_ml

    def validar_features_ml(self, df_ml: pd.DataFrame) -> Dict[str, Any]:
        """
        Valida a qualidade das features criadas para ML.

        Args:
            df_ml: DataFrame com features ML

        Returns:
            Dicionário com resultados da validação
        """
        logger.info("Validando features ML...")

        validacao = {
            "timestamp": datetime.now().isoformat(),
            "validacao_passou": True,
            "erros": [],
            "avisos": [],
            "estatisticas": {},
        }

        # Estatísticas básicas
        stats = {
            "total_features": len(df_ml.columns),
            "total_registros": len(df_ml),
            "valores_ausentes": df_ml.isnull().sum().sum(),
            "features_temporais": len(
                [
                    col
                    for col in df_ml.columns
                    if any(
                        x in col for x in ["mes", "dia", "ano", "semana", "trimestre"]
                    )
                ]
            ),
            "features_sazonais": len(
                [
                    col
                    for col in df_ml.columns
                    if any(
                        x in col
                        for x in ["eh_", "verao", "inverno", "outono", "primavera"]
                    )
                ]
            ),
            "features_feriados": len(
                [col for col in df_ml.columns if "feriado" in col]
            ),
            "features_lag": len([col for col in df_ml.columns if "lag_" in col]),
            "features_ma": len(
                [col for col in df_ml.columns if "_ma_" in col or "_ema_" in col]
            ),
            "features_tendencia": len(
                [col for col in df_ml.columns if "tendencia" in col]
            ),
        }

        # Validações específicas

        # 1. Verificar se há features temporais
        if stats["features_temporais"] == 0:
            validacao["erros"].append("Nenhuma feature temporal encontrada")
            validacao["validacao_passou"] = False

        # 2. Verificar se há features sazonais
        if stats["features_sazonais"] == 0:
            validacao["erros"].append("Nenhuma feature sazonal encontrada")
            validacao["validacao_passou"] = False

        # 3. Verificar se há indicadores de feriados brasileiros
        if stats["features_feriados"] == 0:
            validacao["erros"].append(
                "Nenhuma feature de feriados brasileiros encontrada"
            )
            validacao["validacao_passou"] = False

        # 4. Verificar se há features de lag
        if stats["features_lag"] == 0:
            validacao["avisos"].append("Nenhuma feature de lag encontrada")

        # 5. Verificar se há features de médias móveis
        if stats["features_ma"] == 0:
            validacao["avisos"].append("Nenhuma feature de média móvel encontrada")

        # 6. Verificar valores ausentes excessivos
        if stats["valores_ausentes"] > len(df_ml) * 0.1:
            validacao["avisos"].append(
                f"Muitos valores ausentes: {stats['valores_ausentes']}"
            )

        # 7. Verificar se há variáveis target
        colunas_target = ["demanda_total", "receita_total"]
        for target in colunas_target:
            if target not in df_ml.columns:
                validacao["erros"].append(f"Variável target '{target}' não encontrada")
                validacao["validacao_passou"] = False

        validacao["estatisticas"] = stats

        if validacao["validacao_passou"]:
            logger.info("✅ Validação das features ML passou com sucesso")
        else:
            logger.error(f"❌ Validação falhou. Erros: {validacao['erros']}")

        if validacao["avisos"]:
            logger.warning(f"⚠️ Avisos: {validacao['avisos']}")

        return validacao

    def salvar_dataset_ml(
        self, df_ml: pd.DataFrame, caminho: str = "dados/gold/ml_features_completo.csv"
    ) -> bool:
        """
        Salva o dataset ML na camada Gold.

        Args:
            df_ml: DataFrame com features ML
            caminho: Caminho para salvar o arquivo

        Returns:
            True se salvou com sucesso, False caso contrário
        """
        logger.info(f"Salvando dataset ML em {caminho}...")

        try:
            # Criar diretório se não existir
            os.makedirs(os.path.dirname(caminho), exist_ok=True)

            # Salvar dataset
            df_ml.to_csv(caminho, index=False)

            logger.info(
                f"✅ Dataset ML salvo com sucesso: {len(df_ml)} registros, {len(df_ml.columns)} features"
            )
            return True

        except Exception as e:
            logger.error(f"❌ Erro ao salvar dataset ML: {str(e)}")
            return False

    def executar_criacao_completa(
        self, caminho_dados_agregados: str = "dados/gold/diario_agregado.csv"
    ) -> Dict[str, Any]:
        """
        Executa o processo completo de criação de features ML.

        Args:
            caminho_dados_agregados: Caminho para dados agregados da camada Gold

        Returns:
            Dicionário com resultados do processamento
        """
        logger.info("=== INICIANDO CRIAÇÃO DE FEATURES ML ===")

        try:
            # 1. Carregar dados agregados
            logger.info("Carregando dados agregados...")

            if not os.path.exists(caminho_dados_agregados):
                raise FileNotFoundError(
                    f"Arquivo não encontrado: {caminho_dados_agregados}"
                )

            dados_agregados = pd.read_csv(caminho_dados_agregados)
            logger.info(f"Dados carregados: {len(dados_agregados)} registros")

            # 2. Criar dataset ML completo
            df_ml = self.criar_dataset_ml_completo(dados_agregados)

            # 3. Validar features
            validacao = self.validar_features_ml(df_ml)

            # 4. Salvar dataset ML
            sucesso_salvamento = self.salvar_dataset_ml(df_ml)

            if not sucesso_salvamento:
                raise Exception("Falha ao salvar dataset ML")

            logger.info("=== CRIAÇÃO DE FEATURES ML CONCLUÍDA COM SUCESSO ===")

            return {
                "sucesso": True,
                "dataset_ml": df_ml,
                "validacao": validacao,
                "resumo": {
                    "total_features": len(df_ml.columns),
                    "total_registros": len(df_ml),
                    "features_temporais": validacao["estatisticas"][
                        "features_temporais"
                    ],
                    "features_sazonais": validacao["estatisticas"]["features_sazonais"],
                    "features_feriados": validacao["estatisticas"]["features_feriados"],
                    "features_lag": validacao["estatisticas"]["features_lag"],
                    "features_ma": validacao["estatisticas"]["features_ma"],
                    "periodo_inicio": df_ml["data"].min(),
                    "periodo_fim": df_ml["data"].max(),
                },
            }

        except Exception as e:
            logger.error(f"Erro durante criação de features ML: {str(e)}")
            return {
                "sucesso": False,
                "erro": str(e),
                "dataset_ml": None,
                "validacao": None,
            }


def main():
    """
    Função principal para executar a criação de features ML.
    """
    # Criar diretório de logs se não existir
    os.makedirs("logs", exist_ok=True)

    # Inicializar criador de features
    criador = CriadorFeaturesML()

    # Executar criação completa
    resultado = criador.executar_criacao_completa()

    if resultado["sucesso"]:
        print("✅ Criação de features ML concluída com sucesso!")
        print(f"📊 Resumo:")
        print(f"   - Total de features: {resultado['resumo']['total_features']}")
        print(f"   - Total de registros: {resultado['resumo']['total_registros']}")
        print(f"   - Features temporais: {resultado['resumo']['features_temporais']}")
        print(f"   - Features sazonais: {resultado['resumo']['features_sazonais']}")
        print(f"   - Features de feriados: {resultado['resumo']['features_feriados']}")
        print(f"   - Features de lag: {resultado['resumo']['features_lag']}")
        print(f"   - Features de médias móveis: {resultado['resumo']['features_ma']}")
        print(
            f"   - Período: {resultado['resumo']['periodo_inicio']} a {resultado['resumo']['periodo_fim']}"
        )

        if resultado["validacao"]["avisos"]:
            print(f"⚠️  Avisos: {len(resultado['validacao']['avisos'])}")

    else:
        print("❌ Criação de features ML falhou!")
        print(f"Erro: {resultado['erro']}")
        return 1

    return 0


if __name__ == "__main__":
    exit(main())
