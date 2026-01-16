"""
Módulo de agregação de dados para o sistema de fábrica de bolos.

Este módulo implementa funcionalidades para:
- Implementar agregações diárias, semanais e mensais
- Criar cálculo de médias móveis (7 dias, 30 dias)
- Implementar cálculo de tendências e sazonalidade

Requisitos atendidos: 2.3
"""

import pandas as pd
import numpy as np
from datetime import datetime, timedelta
from typing import Dict, List, Tuple, Optional, Any
import logging
import os
import sys

# Configurar logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class AgregadorDados:
    """
    Classe responsável pela agregação de dados da camada Silver para Gold.

    Implementa agregações temporais, médias móveis e cálculos de tendência/sazonalidade.
    """

    def __init__(self):
        """Inicializa o agregador de dados."""
        logger.info("AgregadorDados inicializado")

    def agregar_dados_diarios(
        self, df_vendas: pd.DataFrame, df_custos: pd.DataFrame
    ) -> pd.DataFrame:
        """
        Agrega dados por dia, combinando vendas e custos.

        Args:
            df_vendas: DataFrame de vendas enriquecidas
            df_custos: DataFrame de custos enriquecidos

        Returns:
            DataFrame com agregação diária
        """
        logger.info("Agregando dados por dia...")

        # Garantir que as datas estão no formato datetime
        df_vendas = df_vendas.copy()
        df_custos = df_custos.copy()

        df_vendas["data"] = pd.to_datetime(df_vendas["data"])
        df_custos["data"] = pd.to_datetime(df_custos["data"])

        # Agregar vendas por dia
        vendas_diarias = (
            df_vendas.groupby("data")
            .agg(
                {
                    "quantidade_vendida": "sum",
                    "receita_total": "sum",
                    "mes": "first",
                    "dia_semana": "first",
                    "dia_ano": "first",
                    "ano": "first",
                    "trimestre": "first",
                    "semana_ano": "first",
                    "eh_feriado": "first",
                    "eh_fim_semana": "first",
                    "eh_dezembro": "first",
                    "nome_feriado": "first",
                }
            )
            .reset_index()
        )

        # Renomear colunas para clareza
        vendas_diarias.rename(
            columns={
                "quantidade_vendida": "demanda_total",
                "receita_total": "receita_total",
            },
            inplace=True,
        )

        # Agregar custos por dia
        custos_diarios = (
            df_custos.groupby("data")
            .agg(
                {
                    "custo_total": "sum",
                    "custo_ingredientes": "sum",
                    "custo_mao_obra": "sum",
                    "custo_energia": "sum",
                    "custo_logistica": "sum",
                }
            )
            .reset_index()
        )

        # Combinar vendas e custos
        dados_diarios = pd.merge(vendas_diarias, custos_diarios, on="data", how="outer")

        # Preencher valores ausentes com 0
        colunas_numericas = [
            "demanda_total",
            "receita_total",
            "custo_total",
            "custo_ingredientes",
            "custo_mao_obra",
            "custo_energia",
            "custo_logistica",
        ]
        dados_diarios[colunas_numericas] = dados_diarios[colunas_numericas].fillna(0)

        # Calcular margem de lucro
        dados_diarios["margem"] = (
            dados_diarios["receita_total"] - dados_diarios["custo_total"]
        )
        dados_diarios["margem_percentual"] = np.where(
            dados_diarios["receita_total"] > 0,
            (dados_diarios["margem"] / dados_diarios["receita_total"]) * 100,
            0,
        )

        # Ordenar por data
        dados_diarios = dados_diarios.sort_values("data").reset_index(drop=True)

        logger.info(f"Agregação diária concluída: {len(dados_diarios)} registros")
        logger.info(
            f"Período: {dados_diarios['data'].min()} a {dados_diarios['data'].max()}"
        )

        return dados_diarios

    def agregar_dados_semanais(self, dados_diarios: pd.DataFrame) -> pd.DataFrame:
        """
        Agrega dados diários em agregações semanais.

        Args:
            dados_diarios: DataFrame com dados agregados por dia

        Returns:
            DataFrame com agregação semanal
        """
        logger.info("Agregando dados por semana...")

        df = dados_diarios.copy()
        df["data"] = pd.to_datetime(df["data"])

        # Criar coluna de semana (início da semana)
        df["semana_inicio"] = df["data"] - pd.to_timedelta(
            df["data"].dt.dayofweek, unit="d"
        )

        # Agregar por semana
        dados_semanais = (
            df.groupby("semana_inicio")
            .agg(
                {
                    "demanda_total": "sum",
                    "receita_total": "sum",
                    "custo_total": "sum",
                    "custo_ingredientes": "sum",
                    "custo_mao_obra": "sum",
                    "custo_energia": "sum",
                    "custo_logistica": "sum",
                    "margem": "sum",
                    "margem_percentual": "mean",
                    "ano": "first",
                    "mes": "first",
                    "trimestre": "first",
                    "semana_ano": "first",
                    "eh_dezembro": lambda x: x.any(),  # True se qualquer dia da semana for dezembro
                }
            )
            .reset_index()
        )

        # Renomear coluna
        dados_semanais.rename(columns={"semana_inicio": "data"}, inplace=True)

        # Adicionar informações da semana
        dados_semanais["periodo"] = "semanal"
        dados_semanais["dias_na_semana"] = 7

        # Calcular médias diárias da semana
        dados_semanais["demanda_media_diaria"] = dados_semanais["demanda_total"] / 7
        dados_semanais["receita_media_diaria"] = dados_semanais["receita_total"] / 7
        dados_semanais["custo_medio_diario"] = dados_semanais["custo_total"] / 7

        logger.info(f"Agregação semanal concluída: {len(dados_semanais)} registros")

        return dados_semanais

    def agregar_dados_mensais(self, dados_diarios: pd.DataFrame) -> pd.DataFrame:
        """
        Agrega dados diários em agregações mensais.

        Args:
            dados_diarios: DataFrame com dados agregados por dia

        Returns:
            DataFrame com agregação mensal
        """
        logger.info("Agregando dados por mês...")

        df = dados_diarios.copy()
        df["data"] = pd.to_datetime(df["data"])

        # Criar coluna de mês (primeiro dia do mês)
        df["mes_inicio"] = df["data"].dt.to_period("M").dt.start_time

        # Agregar por mês
        dados_mensais = (
            df.groupby("mes_inicio")
            .agg(
                {
                    "demanda_total": "sum",
                    "receita_total": "sum",
                    "custo_total": "sum",
                    "custo_ingredientes": "sum",
                    "custo_mao_obra": "sum",
                    "custo_energia": "sum",
                    "custo_logistica": "sum",
                    "margem": "sum",
                    "margem_percentual": "mean",
                    "ano": "first",
                    "mes": "first",
                    "trimestre": "first",
                    "eh_dezembro": "first",
                    "data": "count",  # Contar dias no mês
                }
            )
            .reset_index()
        )

        # Renomear colunas
        dados_mensais.rename(
            columns={"mes_inicio": "data", "data": "dias_no_mes"}, inplace=True
        )

        # Adicionar informações do mês
        dados_mensais["periodo"] = "mensal"

        # Calcular médias diárias do mês
        dados_mensais["demanda_media_diaria"] = (
            dados_mensais["demanda_total"] / dados_mensais["dias_no_mes"]
        )
        dados_mensais["receita_media_diaria"] = (
            dados_mensais["receita_total"] / dados_mensais["dias_no_mes"]
        )
        dados_mensais["custo_medio_diario"] = (
            dados_mensais["custo_total"] / dados_mensais["dias_no_mes"]
        )

        logger.info(f"Agregação mensal concluída: {len(dados_mensais)} registros")

        return dados_mensais

    def calcular_medias_moveis(
        self, dados_diarios: pd.DataFrame, janelas: List[int] = [7, 30]
    ) -> pd.DataFrame:
        """
        Calcula médias móveis para diferentes janelas temporais.

        Args:
            dados_diarios: DataFrame com dados diários
            janelas: Lista de janelas para médias móveis (em dias)

        Returns:
            DataFrame com médias móveis adicionadas
        """
        logger.info(f"Calculando médias móveis para janelas: {janelas}")

        df = dados_diarios.copy()
        df = df.sort_values("data").reset_index(drop=True)

        # Colunas para calcular médias móveis
        colunas_metricas = ["demanda_total", "receita_total", "custo_total", "margem"]

        for janela in janelas:
            logger.info(f"Calculando média móvel de {janela} dias...")

            for coluna in colunas_metricas:
                if coluna in df.columns:
                    nome_coluna = f"{coluna}_ma_{janela}d"
                    df[nome_coluna] = (
                        df[coluna]
                        .rolling(window=janela, min_periods=1, center=False)
                        .mean()
                    )

        logger.info("Médias móveis calculadas com sucesso")

        return df

    def calcular_tendencias(self, dados_diarios: pd.DataFrame) -> pd.DataFrame:
        """
        Calcula tendências usando regressão linear simples.

        Args:
            dados_diarios: DataFrame com dados diários

        Returns:
            DataFrame com tendências adicionadas
        """
        logger.info("Calculando tendências...")

        df = dados_diarios.copy()
        df = df.sort_values("data").reset_index(drop=True)

        # Criar índice numérico para regressão
        df["indice_tempo"] = range(len(df))

        # Colunas para calcular tendências
        colunas_metricas = ["demanda_total", "receita_total", "custo_total", "margem"]

        for coluna in colunas_metricas:
            if coluna in df.columns:
                # Calcular tendência usando regressão linear simples
                # Usando janela móvel de 30 dias para tendência local
                janela_tendencia = 30

                tendencia_values = []

                for i in range(len(df)):
                    inicio = max(0, i - janela_tendencia + 1)
                    fim = i + 1

                    x = np.array(range(fim - inicio))
                    y = df[coluna].iloc[inicio:fim].values

                    if len(x) > 1 and not np.all(np.isnan(y)):
                        # Remover NaN values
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

                df[f"{coluna}_tendencia"] = tendencia_values

        logger.info("Tendências calculadas com sucesso")

        return df

    def calcular_sazonalidade(self, dados_diarios: pd.DataFrame) -> pd.DataFrame:
        """
        Calcula indicadores de sazonalidade.

        Args:
            dados_diarios: DataFrame com dados diários

        Returns:
            DataFrame com indicadores de sazonalidade adicionados
        """
        logger.info("Calculando sazonalidade...")

        df = dados_diarios.copy()

        # Colunas para calcular sazonalidade
        colunas_metricas = ["demanda_total", "receita_total", "custo_total", "margem"]

        for coluna in colunas_metricas:
            if coluna in df.columns:
                # Sazonalidade mensal (comparação com média mensal)
                media_mensal = df.groupby("mes")[coluna].transform("mean")
                media_geral = df[coluna].mean()
                df[f"{coluna}_sazonalidade_mensal"] = (
                    (media_mensal - media_geral) / media_geral * 100
                )

                # Sazonalidade semanal (comparação com média por dia da semana)
                media_dia_semana = df.groupby("dia_semana")[coluna].transform("mean")
                df[f"{coluna}_sazonalidade_semanal"] = (
                    (media_dia_semana - media_geral) / media_geral * 100
                )

                # Indicador de alta sazonalidade (dezembro)
                df[f"{coluna}_dezembro_vs_media"] = np.where(
                    df["eh_dezembro"], (df[coluna] - media_geral) / media_geral * 100, 0
                )

        logger.info("Sazonalidade calculada com sucesso")

        return df

    def gerar_dataset_agregado_completo(
        self, df_vendas: pd.DataFrame, df_custos: pd.DataFrame
    ) -> Dict[str, pd.DataFrame]:
        """
        Gera dataset completo com todas as agregações e cálculos.

        Args:
            df_vendas: DataFrame de vendas enriquecidas
            df_custos: DataFrame de custos enriquecidos

        Returns:
            Dicionário com diferentes níveis de agregação
        """
        logger.info("Gerando dataset agregado completo...")

        # 1. Agregação diária base
        dados_diarios = self.agregar_dados_diarios(df_vendas, df_custos)

        # 2. Calcular médias móveis
        dados_diarios = self.calcular_medias_moveis(dados_diarios, [7, 30])

        # 3. Calcular tendências
        dados_diarios = self.calcular_tendencias(dados_diarios)

        # 4. Calcular sazonalidade
        dados_diarios = self.calcular_sazonalidade(dados_diarios)

        # 5. Agregações semanais e mensais
        dados_semanais = self.agregar_dados_semanais(dados_diarios)
        dados_mensais = self.agregar_dados_mensais(dados_diarios)

        # 6. Criar dataset principal para ML (dados diários com todas as features)
        dataset_ml = dados_diarios.copy()

        # Adicionar features de lag (valores anteriores)
        for lag in [1, 7, 30]:
            for coluna in ["demanda_total", "receita_total", "custo_total"]:
                if coluna in dataset_ml.columns:
                    dataset_ml[f"{coluna}_lag_{lag}d"] = dataset_ml[coluna].shift(lag)

        logger.info("Dataset agregado completo gerado com sucesso")

        return {
            "diario": dados_diarios,
            "semanal": dados_semanais,
            "mensal": dados_mensais,
            "ml_features": dataset_ml,
        }

    def validar_agregacoes(self, datasets: Dict[str, pd.DataFrame]) -> Dict[str, Any]:
        """
        Valida a qualidade das agregações geradas.

        Args:
            datasets: Dicionário com datasets agregados

        Returns:
            Dicionário com resultados da validação
        """
        logger.info("Validando agregações...")

        validacao = {
            "timestamp": datetime.now().isoformat(),
            "validacao_passou": True,
            "erros": [],
            "avisos": [],
            "estatisticas": {},
        }

        for nome, df in datasets.items():
            logger.info(f"Validando dataset: {nome}")

            stats = {
                "total_registros": len(df),
                "periodo_inicio": df["data"].min() if "data" in df.columns else None,
                "periodo_fim": df["data"].max() if "data" in df.columns else None,
                "colunas_total": len(df.columns),
                "valores_ausentes": df.isnull().sum().sum(),
                "registros_com_dados": (
                    df.select_dtypes(include=[np.number]).sum(axis=1) > 0
                ).sum(),
            }

            # Validações específicas
            if stats["total_registros"] == 0:
                validacao["erros"].append(f"Dataset {nome} está vazio")
                validacao["validacao_passou"] = False

            if (
                stats["valores_ausentes"] > stats["total_registros"] * 0.1
            ):  # Mais de 10% de valores ausentes
                validacao["avisos"].append(
                    f"Dataset {nome} tem muitos valores ausentes: {stats['valores_ausentes']}"
                )

            # Validar consistência temporal
            if "data" in df.columns and len(df) > 1:
                datas_ordenadas = df["data"].is_monotonic_increasing
                if not datas_ordenadas:
                    validacao["avisos"].append(
                        f"Dataset {nome} não está ordenado por data"
                    )

            validacao["estatisticas"][nome] = stats

        if validacao["validacao_passou"]:
            logger.info("Validação das agregações passou com sucesso")
        else:
            logger.error(f"Validação falhou. Erros: {validacao['erros']}")

        if validacao["avisos"]:
            logger.warning(f"Avisos encontrados: {validacao['avisos']}")

        return validacao

    def salvar_dados_gold(
        self, datasets: Dict[str, pd.DataFrame], diretorio_gold: str = "dados/gold"
    ) -> bool:
        """
        Salva os datasets agregados na camada Gold.

        Args:
            datasets: Dicionário com datasets agregados
            diretorio_gold: Diretório da camada Gold

        Returns:
            True se salvou com sucesso, False caso contrário
        """
        logger.info("Salvando dados na camada Gold...")

        try:
            # Criar diretório se não existir
            os.makedirs(diretorio_gold, exist_ok=True)

            # Salvar cada dataset
            for nome, df in datasets.items():
                caminho_arquivo = os.path.join(diretorio_gold, f"{nome}_agregado.csv")
                df.to_csv(caminho_arquivo, index=False)
                logger.info(
                    f"Dataset {nome} salvo: {len(df)} registros em {caminho_arquivo}"
                )

            logger.info("Todos os datasets foram salvos na camada Gold com sucesso")
            return True

        except Exception as e:
            logger.error(f"Erro ao salvar dados na camada Gold: {str(e)}")
            return False

    def executar_agregacao_completa(
        self,
        caminho_vendas: str = "dados/silver/vendas_enriquecidas.csv",
        caminho_custos: str = "dados/silver/custos_enriquecidos.csv",
    ) -> Dict[str, Any]:
        """
        Executa o processo completo de agregação Silver → Gold.

        Args:
            caminho_vendas: Caminho para dados de vendas enriquecidas
            caminho_custos: Caminho para dados de custos enriquecidos

        Returns:
            Dicionário com resultados do processamento
        """
        logger.info("=== INICIANDO AGREGAÇÃO SILVER → GOLD ===")

        try:
            # 1. Carregar dados da camada Silver
            logger.info("Carregando dados da camada Silver...")

            if not os.path.exists(caminho_vendas):
                raise FileNotFoundError(f"Arquivo não encontrado: {caminho_vendas}")
            if not os.path.exists(caminho_custos):
                raise FileNotFoundError(f"Arquivo não encontrado: {caminho_custos}")

            df_vendas = pd.read_csv(caminho_vendas)
            df_custos = pd.read_csv(caminho_custos)

            logger.info(
                f"Dados carregados - Vendas: {len(df_vendas)} registros, Custos: {len(df_custos)} registros"
            )

            # 2. Gerar agregações
            datasets = self.gerar_dataset_agregado_completo(df_vendas, df_custos)

            # 3. Validar agregações
            validacao = self.validar_agregacoes(datasets)

            # 4. Salvar na camada Gold
            sucesso_salvamento = self.salvar_dados_gold(datasets)

            if not sucesso_salvamento:
                raise Exception("Falha ao salvar dados na camada Gold")

            logger.info("=== AGREGAÇÃO SILVER → GOLD CONCLUÍDA COM SUCESSO ===")

            return {
                "sucesso": True,
                "datasets": datasets,
                "validacao": validacao,
                "resumo": {
                    "datasets_gerados": len(datasets),
                    "total_registros_diarios": len(datasets["diario"]),
                    "total_registros_semanais": len(datasets["semanal"]),
                    "total_registros_mensais": len(datasets["mensal"]),
                    "features_ml": len(datasets["ml_features"].columns),
                },
            }

        except Exception as e:
            logger.error(f"Erro durante agregação Silver → Gold: {str(e)}")
            return {
                "sucesso": False,
                "erro": str(e),
                "datasets": None,
                "validacao": None,
            }


def main():
    """
    Função principal para executar a agregação Silver → Gold.
    """
    # Criar diretório de logs se não existir
    os.makedirs("logs", exist_ok=True)

    # Inicializar agregador
    agregador = AgregadorDados()

    # Executar agregação
    resultado = agregador.executar_agregacao_completa()

    if resultado["sucesso"]:
        print("✅ Agregação Silver → Gold concluída com sucesso!")
        print(f"📊 Resumo:")
        print(f"   - Datasets gerados: {resultado['resumo']['datasets_gerados']}")
        print(
            f"   - Registros diários: {resultado['resumo']['total_registros_diarios']}"
        )
        print(
            f"   - Registros semanais: {resultado['resumo']['total_registros_semanais']}"
        )
        print(
            f"   - Registros mensais: {resultado['resumo']['total_registros_mensais']}"
        )
        print(f"   - Features para ML: {resultado['resumo']['features_ml']}")

        if resultado["validacao"]["avisos"]:
            print(f"⚠️  Avisos: {len(resultado['validacao']['avisos'])}")

    else:
        print("❌ Agregação Silver → Gold falhou!")
        print(f"Erro: {resultado['erro']}")
        return 1

    return 0


if __name__ == "__main__":
    exit(main())
