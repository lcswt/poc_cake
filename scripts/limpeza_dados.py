"""
Módulo de limpeza de dados para o sistema de fábrica de bolos.

Este módulo implementa funções para detectar e tratar valores ausentes,
validar tipos de dados e ranges válidos, e detectar/tratar outliers.
"""

import pandas as pd
import numpy as np
from typing import Dict, List, Tuple, Optional, Any
import logging
from datetime import datetime

# Configurar logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class LimpadorDados:
    """
    Classe responsável pela limpeza e validação de dados da fábrica de bolos.
    """

    def __init__(self):
        """Inicializa o limpador de dados com configurações padrão."""
        # Definir ranges válidos para cada tipo de dado
        self.ranges_validos = {
            "vendas": {
                "quantidade_vendida": (1, 2000),  # Entre 1 e 2000 unidades por dia
                "preco_unitario": (5.0, 50.0),  # Entre R$ 5,00 e R$ 50,00
            },
            "custos": {
                "custo_ingredientes": (0.0, 15000.0),  # Até R$ 15.000 por dia
                "custo_mao_obra": (0.0, 10000.0),  # Até R$ 10.000 por dia
                "custo_energia": (0.0, 5000.0),  # Até R$ 5.000 por dia
                "custo_logistica": (0.0, 3000.0),  # Até R$ 3.000 por dia
            },
        }

        # Tipos de bolo válidos
        self.tipos_bolo_validos = [
            "chocolate",
            "baunilha",
            "morango",
            "cenoura",
            "coco",
            "limao",
        ]

        # Configurações para detecção de outliers (método IQR)
        self.multiplicador_iqr = 1.5

    def detectar_valores_ausentes(self, df: pd.DataFrame) -> Dict[str, int]:
        """
        Detecta valores ausentes no DataFrame.

        Args:
            df: DataFrame a ser analisado

        Returns:
            Dicionário com contagem de valores ausentes por coluna
        """
        valores_ausentes = df.isnull().sum().to_dict()

        # Log dos valores ausentes encontrados
        total_ausentes = sum(valores_ausentes.values())
        if total_ausentes > 0:
            logger.warning(f"Encontrados {total_ausentes} valores ausentes no dataset")
            for coluna, count in valores_ausentes.items():
                if count > 0:
                    logger.warning(f"  - {coluna}: {count} valores ausentes")
        else:
            logger.info("Nenhum valor ausente encontrado")

        return valores_ausentes

    def tratar_valores_ausentes(
        self, df: pd.DataFrame, estrategia: str = "remover"
    ) -> pd.DataFrame:
        """
        Trata valores ausentes no DataFrame.

        Args:
            df: DataFrame a ser tratado
            estrategia: 'remover', 'media', 'mediana', 'forward_fill'

        Returns:
            DataFrame com valores ausentes tratados
        """
        df_limpo = df.copy()

        if estrategia == "remover":
            linhas_antes = len(df_limpo)
            df_limpo = df_limpo.dropna()
            linhas_removidas = linhas_antes - len(df_limpo)
            if linhas_removidas > 0:
                logger.info(f"Removidas {linhas_removidas} linhas com valores ausentes")

        elif estrategia == "media":
            colunas_numericas = df_limpo.select_dtypes(include=[np.number]).columns
            for coluna in colunas_numericas:
                if df_limpo[coluna].isnull().any():
                    media = df_limpo[coluna].mean()
                    df_limpo[coluna].fillna(media, inplace=True)
                    logger.info(
                        f"Preenchidos valores ausentes em '{coluna}' com média: {media:.2f}"
                    )

        elif estrategia == "mediana":
            colunas_numericas = df_limpo.select_dtypes(include=[np.number]).columns
            for coluna in colunas_numericas:
                if df_limpo[coluna].isnull().any():
                    mediana = df_limpo[coluna].median()
                    df_limpo[coluna].fillna(mediana, inplace=True)
                    logger.info(
                        f"Preenchidos valores ausentes em '{coluna}' com mediana: {mediana:.2f}"
                    )

        elif estrategia == "forward_fill":
            df_limpo = df_limpo.fillna(method="ffill")
            logger.info("Valores ausentes preenchidos com forward fill")

        return df_limpo

    def validar_tipos_dados(
        self, df: pd.DataFrame, tipo_dataset: str
    ) -> Tuple[bool, List[str]]:
        """
        Valida os tipos de dados das colunas.

        Args:
            df: DataFrame a ser validado
            tipo_dataset: 'vendas' ou 'custos'

        Returns:
            Tupla (é_válido, lista_de_erros)
        """
        erros = []

        # Validar se coluna 'data' existe e pode ser convertida para datetime
        if "data" not in df.columns:
            erros.append("Coluna 'data' não encontrada")
        else:
            try:
                pd.to_datetime(df["data"])
            except:
                erros.append("Coluna 'data' não pode ser convertida para datetime")

        if tipo_dataset == "vendas":
            # Validar colunas obrigatórias para vendas
            colunas_obrigatorias = [
                "data",
                "tipo_bolo",
                "quantidade_vendida",
                "preco_unitario",
            ]
            for coluna in colunas_obrigatorias:
                if coluna not in df.columns:
                    erros.append(f"Coluna obrigatória '{coluna}' não encontrada")

            # Validar tipos específicos
            if "quantidade_vendida" in df.columns:
                if not pd.api.types.is_numeric_dtype(df["quantidade_vendida"]):
                    erros.append("Coluna 'quantidade_vendida' deve ser numérica")

            if "preco_unitario" in df.columns:
                if not pd.api.types.is_numeric_dtype(df["preco_unitario"]):
                    erros.append("Coluna 'preco_unitario' deve ser numérica")

            if "tipo_bolo" in df.columns:
                tipos_invalidos = set(df["tipo_bolo"].unique()) - set(
                    self.tipos_bolo_validos
                )
                if tipos_invalidos:
                    erros.append(
                        f"Tipos de bolo inválidos encontrados: {tipos_invalidos}"
                    )

        elif tipo_dataset == "custos":
            # Validar colunas obrigatórias para custos
            colunas_obrigatorias = [
                "data",
                "custo_ingredientes",
                "custo_mao_obra",
                "custo_energia",
                "custo_logistica",
            ]
            for coluna in colunas_obrigatorias:
                if coluna not in df.columns:
                    erros.append(f"Coluna obrigatória '{coluna}' não encontrada")

            # Validar se todas as colunas de custo são numéricas
            colunas_custo = [
                "custo_ingredientes",
                "custo_mao_obra",
                "custo_energia",
                "custo_logistica",
            ]
            for coluna in colunas_custo:
                if coluna in df.columns and not pd.api.types.is_numeric_dtype(
                    df[coluna]
                ):
                    erros.append(f"Coluna '{coluna}' deve ser numérica")

        eh_valido = len(erros) == 0

        if not eh_valido:
            logger.error(f"Erros de validação encontrados em dataset '{tipo_dataset}':")
            for erro in erros:
                logger.error(f"  - {erro}")
        else:
            logger.info(
                f"Validação de tipos de dados passou para dataset '{tipo_dataset}'"
            )

        return eh_valido, erros

    def validar_ranges_valores(
        self, df: pd.DataFrame, tipo_dataset: str
    ) -> Tuple[bool, List[str]]:
        """
        Valida se os valores estão dentro dos ranges esperados.

        Args:
            df: DataFrame a ser validado
            tipo_dataset: 'vendas' ou 'custos'

        Returns:
            Tupla (é_válido, lista_de_erros)
        """
        erros = []

        if tipo_dataset not in self.ranges_validos:
            erros.append(f"Tipo de dataset '{tipo_dataset}' não reconhecido")
            return False, erros

        ranges = self.ranges_validos[tipo_dataset]

        for coluna, (min_val, max_val) in ranges.items():
            if coluna in df.columns:
                valores_fora_range = df[(df[coluna] < min_val) | (df[coluna] > max_val)]

                if len(valores_fora_range) > 0:
                    erros.append(
                        f"Coluna '{coluna}': {len(valores_fora_range)} valores fora do range "
                        f"[{min_val}, {max_val}]"
                    )

        eh_valido = len(erros) == 0

        if not eh_valido:
            logger.warning(
                f"Valores fora do range encontrados em dataset '{tipo_dataset}':"
            )
            for erro in erros:
                logger.warning(f"  - {erro}")
        else:
            logger.info(f"Validação de ranges passou para dataset '{tipo_dataset}'")

        return eh_valido, erros

    def detectar_outliers_iqr(self, df: pd.DataFrame, coluna: str) -> pd.Series:
        """
        Detecta outliers usando o método IQR (Interquartile Range).

        Args:
            df: DataFrame
            coluna: Nome da coluna a ser analisada

        Returns:
            Series booleana indicando outliers
        """
        if coluna not in df.columns:
            logger.error(f"Coluna '{coluna}' não encontrada no DataFrame")
            return pd.Series([False] * len(df))

        Q1 = df[coluna].quantile(0.25)
        Q3 = df[coluna].quantile(0.75)
        IQR = Q3 - Q1

        limite_inferior = Q1 - self.multiplicador_iqr * IQR
        limite_superior = Q3 + self.multiplicador_iqr * IQR

        outliers = (df[coluna] < limite_inferior) | (df[coluna] > limite_superior)

        num_outliers = outliers.sum()
        if num_outliers > 0:
            logger.info(
                f"Detectados {num_outliers} outliers na coluna '{coluna}' "
                f"(limites: {limite_inferior:.2f} - {limite_superior:.2f})"
            )

        return outliers

    def tratar_outliers(
        self, df: pd.DataFrame, coluna: str, metodo: str = "remover"
    ) -> pd.DataFrame:
        """
        Trata outliers na coluna especificada.

        Args:
            df: DataFrame
            coluna: Nome da coluna
            metodo: 'remover', 'winsorizar', 'mediana'

        Returns:
            DataFrame com outliers tratados
        """
        df_tratado = df.copy()
        outliers = self.detectar_outliers_iqr(df_tratado, coluna)

        if not outliers.any():
            logger.info(f"Nenhum outlier encontrado na coluna '{coluna}'")
            return df_tratado

        if metodo == "remover":
            linhas_antes = len(df_tratado)
            df_tratado = df_tratado[~outliers]
            linhas_removidas = linhas_antes - len(df_tratado)
            logger.info(
                f"Removidas {linhas_removidas} linhas com outliers na coluna '{coluna}'"
            )

        elif metodo == "winsorizar":
            Q1 = df_tratado[coluna].quantile(0.25)
            Q3 = df_tratado[coluna].quantile(0.75)
            IQR = Q3 - Q1

            limite_inferior = Q1 - self.multiplicador_iqr * IQR
            limite_superior = Q3 + self.multiplicador_iqr * IQR

            df_tratado.loc[df_tratado[coluna] < limite_inferior, coluna] = (
                limite_inferior
            )
            df_tratado.loc[df_tratado[coluna] > limite_superior, coluna] = (
                limite_superior
            )

            logger.info(
                f"Outliers winzorizados na coluna '{coluna}' "
                f"(limites: {limite_inferior:.2f} - {limite_superior:.2f})"
            )

        elif metodo == "mediana":
            mediana = df_tratado[coluna].median()
            df_tratado.loc[outliers, coluna] = mediana
            logger.info(
                f"Outliers substituídos pela mediana ({mediana:.2f}) na coluna '{coluna}'"
            )

        return df_tratado

    def limpar_dataset_vendas(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Aplica limpeza completa no dataset de vendas.

        Args:
            df: DataFrame de vendas

        Returns:
            DataFrame limpo
        """
        logger.info("Iniciando limpeza do dataset de vendas")

        df_limpo = df.copy()

        # 1. Detectar valores ausentes
        self.detectar_valores_ausentes(df_limpo)

        # 2. Tratar valores ausentes
        df_limpo = self.tratar_valores_ausentes(df_limpo, estrategia="remover")

        # 3. Validar tipos de dados
        tipos_validos, erros_tipos = self.validar_tipos_dados(df_limpo, "vendas")
        if not tipos_validos:
            raise ValueError(f"Erros de validação de tipos: {erros_tipos}")

        # 4. Converter coluna de data
        df_limpo["data"] = pd.to_datetime(df_limpo["data"])

        # 5. Validar ranges de valores
        ranges_validos, erros_ranges = self.validar_ranges_valores(df_limpo, "vendas")
        if not ranges_validos:
            logger.warning(f"Avisos de ranges: {erros_ranges}")

        # 6. Tratar outliers nas colunas numéricas
        df_limpo = self.tratar_outliers(
            df_limpo, "quantidade_vendida", metodo="winsorizar"
        )
        df_limpo = self.tratar_outliers(df_limpo, "preco_unitario", metodo="winsorizar")

        logger.info(f"Limpeza de vendas concluída. Registros finais: {len(df_limpo)}")
        return df_limpo

    def limpar_dataset_custos(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Aplica limpeza completa no dataset de custos.

        Args:
            df: DataFrame de custos

        Returns:
            DataFrame limpo
        """
        logger.info("Iniciando limpeza do dataset de custos")

        df_limpo = df.copy()

        # 1. Detectar valores ausentes
        self.detectar_valores_ausentes(df_limpo)

        # 2. Tratar valores ausentes
        df_limpo = self.tratar_valores_ausentes(df_limpo, estrategia="remover")

        # 3. Validar tipos de dados
        tipos_validos, erros_tipos = self.validar_tipos_dados(df_limpo, "custos")
        if not tipos_validos:
            raise ValueError(f"Erros de validação de tipos: {erros_tipos}")

        # 4. Converter coluna de data
        df_limpo["data"] = pd.to_datetime(df_limpo["data"])

        # 5. Validar ranges de valores
        ranges_validos, erros_ranges = self.validar_ranges_valores(df_limpo, "custos")
        if not ranges_validos:
            logger.warning(f"Avisos de ranges: {erros_ranges}")

        # 6. Tratar outliers nas colunas de custo
        colunas_custo = [
            "custo_ingredientes",
            "custo_mao_obra",
            "custo_energia",
            "custo_logistica",
        ]
        for coluna in colunas_custo:
            if coluna in df_limpo.columns:
                df_limpo = self.tratar_outliers(df_limpo, coluna, metodo="winsorizar")

        logger.info(f"Limpeza de custos concluída. Registros finais: {len(df_limpo)}")
        return df_limpo

    def gerar_relatorio_qualidade(
        self, df_original: pd.DataFrame, df_limpo: pd.DataFrame, tipo_dataset: str
    ) -> Dict[str, Any]:
        """
        Gera relatório de qualidade dos dados após limpeza.

        Args:
            df_original: DataFrame original
            df_limpo: DataFrame após limpeza
            tipo_dataset: 'vendas' ou 'custos'

        Returns:
            Dicionário com métricas de qualidade
        """
        relatorio = {
            "tipo_dataset": tipo_dataset,
            "registros_originais": len(df_original),
            "registros_finais": len(df_limpo),
            "registros_removidos": len(df_original) - len(df_limpo),
            "percentual_retido": (len(df_limpo) / len(df_original)) * 100,
            "valores_ausentes_original": df_original.isnull().sum().sum(),
            "valores_ausentes_final": df_limpo.isnull().sum().sum(),
            "colunas": list(df_limpo.columns),
            "tipos_dados": df_limpo.dtypes.to_dict(),
        }

        logger.info(f"Relatório de qualidade - {tipo_dataset}:")
        logger.info(
            f"  - Registros: {relatorio['registros_originais']} → {relatorio['registros_finais']}"
        )
        logger.info(f"  - Percentual retido: {relatorio['percentual_retido']:.1f}%")
        logger.info(
            f"  - Valores ausentes: {relatorio['valores_ausentes_original']} → {relatorio['valores_ausentes_final']}"
        )

        return relatorio


def processar_dados_bronze_para_silver():
    """
    Função principal para processar dados da camada Bronze para Silver.
    """
    logger.info("Iniciando processamento Bronze → Silver")

    try:
        # Inicializar limpador
        limpador = LimpadorDados()

        # Carregar dados da camada Bronze
        logger.info("Carregando dados da camada Bronze...")
        df_vendas = pd.read_csv("dados/bronze/vendas_diarias.csv")
        df_custos = pd.read_csv("dados/bronze/custos_producao.csv")

        logger.info(
            f"Dados carregados - Vendas: {len(df_vendas)} registros, Custos: {len(df_custos)} registros"
        )

        # Limpar datasets
        df_vendas_limpo = limpador.limpar_dataset_vendas(df_vendas)
        df_custos_limpo = limpador.limpar_dataset_custos(df_custos)

        # Gerar relatórios de qualidade
        relatorio_vendas = limpador.gerar_relatorio_qualidade(
            df_vendas, df_vendas_limpo, "vendas"
        )
        relatorio_custos = limpador.gerar_relatorio_qualidade(
            df_custos, df_custos_limpo, "custos"
        )

        # Salvar dados limpos na camada Silver
        logger.info("Salvando dados limpos na camada Silver...")
        df_vendas_limpo.to_csv("dados/silver/vendas_limpas.csv", index=False)
        df_custos_limpo.to_csv("dados/silver/custos_limpos.csv", index=False)

        logger.info("Processamento Bronze → Silver concluído com sucesso!")

        return {
            "vendas_limpas": df_vendas_limpo,
            "custos_limpos": df_custos_limpo,
            "relatorio_vendas": relatorio_vendas,
            "relatorio_custos": relatorio_custos,
        }

    except Exception as e:
        logger.error(f"Erro durante processamento Bronze → Silver: {str(e)}")
        raise


if __name__ == "__main__":
    # Executar processamento se script for chamado diretamente
    resultado = processar_dados_bronze_para_silver()
    print("Processamento concluído!")
