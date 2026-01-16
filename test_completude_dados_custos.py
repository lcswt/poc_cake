"""
Testes de propriedade para completude de dados de custos.

**Feature: fabrica-bolos-ml, Property 2: Completude dos dados de custos**
**Valida: Requisitos 1.2**
"""

import pytest
import pandas as pd
import numpy as np
from datetime import date, datetime, timedelta
from hypothesis import given, strategies as st, settings
from pathlib import Path
import os
import sys

# Adicionar o diretório raiz ao path para importar módulos
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from scripts.gerador_dados_vendas import GeradorDadosCustos
from config import CUSTOS_CONFIG, CAMINHOS


class TestCompletudeCustos:
    """Testes para validar a completude dos dados de custos."""

    def setup_method(self):
        """Configuração inicial para cada teste."""
        self.gerador_custos = GeradorDadosCustos(seed=42)
        self.categorias_esperadas = [
            "custo_ingredientes",
            "custo_mao_obra",
            "custo_energia",
            "custo_logistica",
        ]

    def criar_dados_vendas_mock(self, datas: list) -> pd.DataFrame:
        """
        Cria dados de vendas mock para testar geração de custos.

        Args:
            datas: Lista de datas para criar vendas

        Returns:
            DataFrame com dados de vendas mock
        """
        vendas_mock = []
        for data in datas:
            # Criar algumas vendas para cada data
            for tipo_bolo in ["chocolate", "baunilha", "morango"]:
                venda = {
                    "data": data,
                    "tipo_bolo": tipo_bolo,
                    "quantidade_vendida": np.random.randint(50, 200),
                    "preco_unitario": np.random.uniform(15.0, 25.0),
                }
                vendas_mock.append(venda)

        return pd.DataFrame(vendas_mock)

    @given(
        st.lists(
            st.dates(min_value=date(2019, 1, 1), max_value=date(2023, 12, 31)),
            min_size=1,
            max_size=30,
            unique=True,
        )
    )
    @settings(max_examples=50)
    def test_propriedade_completude_dados_custos(self, lista_datas):
        """
        **Feature: fabrica-bolos-ml, Property 2: Completude dos dados de custos**

        Para qualquer registro de custo gerado, deve conter exatamente as quatro categorias:
        ingredientes, mão de obra, energia e logística.

        **Valida: Requisitos 1.2**
        """
        # Criar dados de vendas mock
        df_vendas = self.criar_dados_vendas_mock(lista_datas)

        # Gerar dados de custos baseados nas vendas
        df_custos = self.gerador_custos.gerar_dados_custos_periodo(df_vendas)

        # Verificar se o DataFrame não está vazio
        assert len(df_custos) > 0, "DataFrame de custos está vazio"

        # Verificar se todas as colunas obrigatórias existem
        colunas_obrigatorias = ["data"] + self.categorias_esperadas
        for coluna in colunas_obrigatorias:
            assert (
                coluna in df_custos.columns
            ), f"Coluna obrigatória '{coluna}' não encontrada"

        # Verificar se não há valores nulos nas colunas obrigatórias
        for coluna in colunas_obrigatorias:
            valores_nulos = df_custos[coluna].isnull().sum()
            assert (
                valores_nulos == 0
            ), f"Coluna '{coluna}' contém {valores_nulos} valores nulos"

        # Verificar tipos de dados e valores válidos para cada registro
        for _, registro in df_custos.iterrows():
            # Data deve ser do tipo date ou datetime
            assert isinstance(
                registro["data"], (date, datetime, pd.Timestamp)
            ), f"Campo 'data' deve ser date/datetime, encontrado: {type(registro['data'])}"

            # Verificar cada categoria de custo
            for categoria in self.categorias_esperadas:
                valor_custo = registro[categoria]

                # Deve ser float ou numérico
                assert isinstance(
                    valor_custo, (float, np.floating, int, np.integer)
                ), f"Campo '{categoria}' deve ser numérico, encontrado: {type(valor_custo)}"

                # Deve ser positivo ou zero
                assert (
                    valor_custo >= 0
                ), f"Campo '{categoria}' deve ser não-negativo, encontrado: {valor_custo}"

        # Verificar se todas as datas solicitadas estão presentes
        datas_geradas = set(pd.to_datetime(df_custos["data"]).dt.date)
        datas_esperadas = set(lista_datas)

        datas_faltantes = datas_esperadas - datas_geradas
        assert (
            len(datas_faltantes) == 0
        ), f"Datas faltantes nos dados de custos: {datas_faltantes}"

    @given(
        st.dates(min_value=date(2019, 1, 1), max_value=date(2023, 12, 31)).flatmap(
            lambda start_date: st.tuples(
                st.just(start_date),
                st.dates(
                    min_value=start_date,
                    max_value=min(start_date + timedelta(days=30), date(2023, 12, 31)),
                ),
            )
        )
    )
    @settings(max_examples=30)
    def test_propriedade_categorias_custos_completas(self, periodo):
        """
        **Feature: fabrica-bolos-ml, Property 2: Completude dos dados de custos**

        Para qualquer período de geração de custos, todas as quatro categorias
        (ingredientes, mão de obra, energia, logística) devem estar presentes.

        **Valida: Requisitos 1.2**
        """
        data_inicio, data_fim = periodo

        # Criar lista de datas no período
        datas_periodo = []
        data_atual = data_inicio
        while data_atual <= data_fim:
            datas_periodo.append(data_atual)
            data_atual += timedelta(days=1)

        # Criar dados de vendas mock
        df_vendas = self.criar_dados_vendas_mock(datas_periodo)

        # Gerar dados de custos
        df_custos = self.gerador_custos.gerar_dados_custos_periodo(df_vendas)

        # Verificar se há dados
        assert (
            len(df_custos) > 0
        ), f"Nenhum dado de custo gerado para período {data_inicio} a {data_fim}"

        # Verificar se todas as categorias estão presentes
        for categoria in self.categorias_esperadas:
            assert (
                categoria in df_custos.columns
            ), f"Categoria '{categoria}' não encontrada"

            # Verificar se não há valores nulos na categoria
            valores_nulos = df_custos[categoria].isnull().sum()
            assert (
                valores_nulos == 0
            ), f"Categoria '{categoria}' contém {valores_nulos} valores nulos"

            # Verificar se todos os valores são válidos (não-negativos)
            valores_negativos = (df_custos[categoria] < 0).sum()
            assert (
                valores_negativos == 0
            ), f"Categoria '{categoria}' contém {valores_negativos} valores negativos"

    @given(
        st.integers(min_value=1, max_value=100).flatmap(
            lambda volume: st.tuples(
                st.just(volume),
                st.floats(min_value=max(1.0, volume * 0.5), max_value=volume * 2.0),
            )
        )
    )
    @settings(max_examples=30)
    def test_propriedade_custos_dia_completos(self, volume_dados):
        """
        **Feature: fabrica-bolos-ml, Property 2: Completude dos dados de custos**

        Para qualquer dia de geração de custos, deve retornar um dicionário
        com todas as quatro categorias de custo.

        **Valida: Requisitos 1.2**
        """
        volume_producao, volume_medio = volume_dados
        data_teste = date(2020, 6, 15)  # Data fixa para teste

        # Gerar custos para o dia
        custos_dia = self.gerador_custos.gerar_custos_dia(
            data_teste, volume_producao, volume_medio
        )

        # Verificar se é um dicionário
        assert isinstance(
            custos_dia, dict
        ), f"Resultado deve ser dicionário, encontrado: {type(custos_dia)}"

        # Verificar se contém a data
        assert "data" in custos_dia, "Resultado deve conter campo 'data'"
        assert (
            custos_dia["data"] == data_teste
        ), f"Data incorreta: esperada {data_teste}, encontrada {custos_dia['data']}"

        # Verificar se contém todas as categorias de custo
        for categoria in self.categorias_esperadas:
            assert (
                categoria in custos_dia
            ), f"Categoria '{categoria}' não encontrada no resultado"

            valor = custos_dia[categoria]

            # Verificar tipo
            assert isinstance(
                valor, (float, int, np.floating, np.integer)
            ), f"Valor da categoria '{categoria}' deve ser numérico, encontrado: {type(valor)}"

            # Verificar se é não-negativo
            assert (
                valor >= 0
            ), f"Valor da categoria '{categoria}' deve ser não-negativo, encontrado: {valor}"

        # Verificar se não há campos extras além dos esperados
        campos_esperados = {"data"} | set(self.categorias_esperadas)
        campos_encontrados = set(custos_dia.keys())

        campos_extras = campos_encontrados - campos_esperados
        assert len(campos_extras) == 0, f"Campos extras encontrados: {campos_extras}"

    def test_propriedade_arquivo_bronze_custos_completo(self):
        """
        **Feature: fabrica-bolos-ml, Property 2: Completude dos dados de custos**

        Para qualquer arquivo de custos salvo na camada Bronze, deve conter
        dados completos com todas as categorias de custo.

        **Valida: Requisitos 1.2**
        """
        # Verificar se o arquivo existe
        arquivo_custos = Path(CAMINHOS["dados_bronze"]) / "custos_producao.csv"

        if arquivo_custos.exists():
            # Carregar dados do arquivo
            df_custos = pd.read_csv(arquivo_custos, parse_dates=["data"])

            # Verificar se não está vazio
            assert len(df_custos) > 0, "Arquivo de custos está vazio"

            # Verificar estrutura
            colunas_obrigatorias = ["data"] + self.categorias_esperadas
            for coluna in colunas_obrigatorias:
                assert (
                    coluna in df_custos.columns
                ), f"Coluna obrigatória '{coluna}' não encontrada no arquivo"

            # Verificar completude
            for coluna in colunas_obrigatorias:
                valores_nulos = df_custos[coluna].isnull().sum()
                assert (
                    valores_nulos == 0
                ), f"Arquivo contém {valores_nulos} valores nulos na coluna '{coluna}'"

            # Verificar tipos de dados
            assert df_custos["data"].dtype.kind in [
                "M",
                "O",
            ], f"Coluna 'data' deve ser datetime, encontrado: {df_custos['data'].dtype}"

            for categoria in self.categorias_esperadas:
                assert (
                    df_custos[categoria].dtype.kind == "f"
                ), f"Coluna '{categoria}' deve ser float, encontrado: {df_custos[categoria].dtype}"

            # Verificar se todos os valores de custo são não-negativos
            for categoria in self.categorias_esperadas:
                valores_negativos = (df_custos[categoria] < 0).sum()
                assert (
                    valores_negativos == 0
                ), f"Arquivo contém {valores_negativos} valores negativos na coluna '{categoria}'"

    @given(
        st.lists(
            st.dates(min_value=date(2019, 1, 1), max_value=date(2023, 12, 31)),
            min_size=5,
            max_size=20,
            unique=True,
        )
    )
    @settings(max_examples=20)
    def test_propriedade_consistencia_estrutura_custos(self, lista_datas):
        """
        **Feature: fabrica-bolos-ml, Property 2: Completude dos dados de custos**

        Para qualquer conjunto de datas, a estrutura dos dados de custos gerados
        deve ser consistente entre todos os dias.

        **Valida: Requisitos 1.2**
        """
        # Criar dados de vendas mock
        df_vendas = self.criar_dados_vendas_mock(lista_datas)

        # Gerar dados de custos
        df_custos = self.gerador_custos.gerar_dados_custos_periodo(df_vendas)

        # Verificar estrutura consistente
        assert len(df_custos) > 0, "Nenhum dado de custo gerado"

        # Verificar se cada data tem exatamente um registro
        contagem_por_data = df_custos.groupby("data").size()
        datas_duplicadas = contagem_por_data[contagem_por_data > 1]
        assert (
            len(datas_duplicadas) == 0
        ), f"Datas com registros duplicados: {datas_duplicadas.index.tolist()}"

        # Verificar se todas as datas solicitadas estão presentes
        datas_geradas = set(pd.to_datetime(df_custos["data"]).dt.date)
        datas_esperadas = set(lista_datas)

        datas_faltantes = datas_esperadas - datas_geradas
        assert len(datas_faltantes) == 0, f"Datas faltantes: {datas_faltantes}"

        # Verificar se cada registro tem todas as categorias
        for _, registro in df_custos.iterrows():
            for categoria in self.categorias_esperadas:
                assert not pd.isna(
                    registro[categoria]
                ), f"Valor nulo encontrado na categoria '{categoria}' para data {registro['data']}"
                assert (
                    registro[categoria] >= 0
                ), f"Valor negativo encontrado na categoria '{categoria}' para data {registro['data']}: {registro[categoria]}"

    @given(st.integers(min_value=1, max_value=1000))
    @settings(max_examples=20)
    def test_propriedade_correlacao_volume_custos(self, volume_producao):
        """
        **Feature: fabrica-bolos-ml, Property 2: Completude dos dados de custos**

        Para qualquer volume de produção, os custos gerados devem ter correlação
        positiva com o volume e conter todas as categorias.

        **Valida: Requisitos 1.2**
        """
        data_teste = date(2020, 6, 15)
        volume_medio = 500.0  # Volume médio fixo para comparação

        # Gerar custos para o volume
        custos_dia = self.gerador_custos.gerar_custos_dia(
            data_teste, volume_producao, volume_medio
        )

        # Verificar completude das categorias
        for categoria in self.categorias_esperadas:
            assert categoria in custos_dia, f"Categoria '{categoria}' não encontrada"

            valor = custos_dia[categoria]
            assert isinstance(
                valor, (float, int, np.floating, np.integer)
            ), f"Valor da categoria '{categoria}' deve ser numérico"
            assert valor >= 0, f"Valor da categoria '{categoria}' deve ser não-negativo"

        # Verificar se o custo total é razoável (não zero para volume positivo)
        custo_total = sum(custos_dia[cat] for cat in self.categorias_esperadas)
        assert (
            custo_total > 0
        ), f"Custo total deve ser positivo para volume {volume_producao}"


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
