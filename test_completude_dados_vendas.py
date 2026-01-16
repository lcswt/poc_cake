"""
Testes de propriedade para completude de dados de vendas.

**Feature: fabrica-bolos-ml, Property 1: Completude dos dados de vendas**
**Valida: Requisitos 1.1**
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

from scripts.gerador_dados_vendas import GeradorDadosVendas
from config import DADOS_CONFIG, CAMINHOS


class TestCompletudeVendas:
    """Testes para validar a completude dos dados de vendas."""

    def setup_method(self):
        """Configuração inicial para cada teste."""
        self.gerador = GeradorDadosVendas(seed=42)
        self.tipos_bolo_esperados = DADOS_CONFIG["tipos_bolo"]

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
    @settings(max_examples=50)
    def test_propriedade_completude_dados_vendas(self, periodo):
        """
        **Feature: fabrica-bolos-ml, Property 1: Completude dos dados de vendas**

        Para qualquer execução da geração de dados sintéticos, todos os registros devem
        conter data, tipo_bolo, quantidade_vendida e preco_unitario com tipos de dados válidos.

        **Valida: Requisitos 1.1**
        """
        data_inicio, data_fim = periodo

        # Gerar dados para o período
        df_vendas = self.gerador.gerar_dados_vendas_periodo(data_inicio, data_fim)

        # Verificar se o DataFrame não está vazio
        assert len(df_vendas) > 0, "DataFrame de vendas está vazio"

        # Verificar se todas as colunas obrigatórias existem
        colunas_obrigatorias = [
            "data",
            "tipo_bolo",
            "quantidade_vendida",
            "preco_unitario",
        ]
        for coluna in colunas_obrigatorias:
            assert (
                coluna in df_vendas.columns
            ), f"Coluna obrigatória '{coluna}' não encontrada"

        # Verificar se não há valores nulos nas colunas obrigatórias
        for coluna in colunas_obrigatorias:
            valores_nulos = df_vendas[coluna].isnull().sum()
            assert (
                valores_nulos == 0
            ), f"Coluna '{coluna}' contém {valores_nulos} valores nulos"

        # Verificar tipos de dados
        for _, registro in df_vendas.iterrows():
            # Data deve ser do tipo date ou datetime
            assert isinstance(
                registro["data"], (date, datetime, pd.Timestamp)
            ), f"Campo 'data' deve ser date/datetime, encontrado: {type(registro['data'])}"

            # Tipo de bolo deve ser string não vazia
            assert isinstance(
                registro["tipo_bolo"], str
            ), f"Campo 'tipo_bolo' deve ser string, encontrado: {type(registro['tipo_bolo'])}"
            assert (
                len(registro["tipo_bolo"].strip()) > 0
            ), "Campo 'tipo_bolo' não pode estar vazio"

            # Quantidade vendida deve ser inteiro positivo
            assert isinstance(
                registro["quantidade_vendida"], (int, np.integer)
            ), f"Campo 'quantidade_vendida' deve ser inteiro, encontrado: {type(registro['quantidade_vendida'])}"
            assert (
                registro["quantidade_vendida"] > 0
            ), f"Campo 'quantidade_vendida' deve ser positivo, encontrado: {registro['quantidade_vendida']}"

            # Preço unitário deve ser float positivo
            assert isinstance(
                registro["preco_unitario"], (float, np.floating)
            ), f"Campo 'preco_unitario' deve ser float, encontrado: {type(registro['preco_unitario'])}"
            assert (
                registro["preco_unitario"] > 0
            ), f"Campo 'preco_unitario' deve ser positivo, encontrado: {registro['preco_unitario']}"

    @given(st.dates(min_value=date(2019, 1, 1), max_value=date(2023, 12, 31)))
    @settings(max_examples=30)
    def test_propriedade_tipos_bolo_completos(self, data_teste):
        """
        **Feature: fabrica-bolos-ml, Property 1: Completude dos dados de vendas**

        Para qualquer dia de geração de dados, todos os tipos de bolo configurados
        devem estar presentes nos dados gerados.

        **Valida: Requisitos 1.1**
        """
        # Criar informações básicas do calendário para o dia
        calendario_info = {
            "eh_feriado": False,
            "eh_fim_semana": data_teste.weekday() >= 5,
            "eh_dezembro": data_teste.month == 12,
            "mes": data_teste.month,
            "dia_semana": data_teste.weekday(),
        }

        # Gerar vendas para o dia
        vendas_dia = self.gerador.gerar_vendas_dia(data_teste, calendario_info)

        # Verificar se há vendas para o dia
        assert len(vendas_dia) > 0, f"Nenhuma venda gerada para {data_teste}"

        # Extrair tipos de bolo das vendas geradas
        tipos_gerados = {venda["tipo_bolo"] for venda in vendas_dia}
        tipos_esperados = set(self.tipos_bolo_esperados)

        # Verificar se todos os tipos esperados estão presentes
        tipos_faltantes = tipos_esperados - tipos_gerados
        assert (
            len(tipos_faltantes) == 0
        ), f"Tipos de bolo faltantes em {data_teste}: {tipos_faltantes}"

        # Verificar se não há tipos extras
        tipos_extras = tipos_gerados - tipos_esperados
        assert (
            len(tipos_extras) == 0
        ), f"Tipos de bolo extras em {data_teste}: {tipos_extras}"

    @given(
        st.lists(
            st.dates(min_value=date(2019, 1, 1), max_value=date(2023, 12, 31)),
            min_size=1,
            max_size=10,
            unique=True,
        )
    )
    @settings(max_examples=20)
    def test_propriedade_consistencia_estrutura_multiplos_dias(self, lista_datas):
        """
        **Feature: fabrica-bolos-ml, Property 1: Completude dos dados de vendas**

        Para qualquer conjunto de datas, a estrutura dos dados gerados deve ser
        consistente entre todos os dias.

        **Valida: Requisitos 1.1**
        """
        todas_vendas = []

        for data_teste in lista_datas:
            # Criar informações básicas do calendário para o dia
            calendario_info = {
                "eh_feriado": False,
                "eh_fim_semana": data_teste.weekday() >= 5,
                "eh_dezembro": data_teste.month == 12,
                "mes": data_teste.month,
                "dia_semana": data_teste.weekday(),
            }

            # Gerar vendas para o dia
            vendas_dia = self.gerador.gerar_vendas_dia(data_teste, calendario_info)
            todas_vendas.extend(vendas_dia)

        # Converter para DataFrame
        df_vendas = pd.DataFrame(todas_vendas)

        # Verificar estrutura consistente
        assert len(df_vendas) > 0, "Nenhuma venda gerada"

        # Verificar se todas as datas solicitadas estão presentes
        datas_geradas = set(pd.to_datetime(df_vendas["data"]).dt.date)
        datas_esperadas = set(lista_datas)

        datas_faltantes = datas_esperadas - datas_geradas
        assert (
            len(datas_faltantes) == 0
        ), f"Datas faltantes nos dados gerados: {datas_faltantes}"

        # Verificar se cada data tem todos os tipos de bolo
        for data_teste in lista_datas:
            vendas_data = df_vendas[
                pd.to_datetime(df_vendas["data"]).dt.date == data_teste
            ]
            tipos_na_data = set(vendas_data["tipo_bolo"])
            tipos_esperados = set(self.tipos_bolo_esperados)

            tipos_faltantes = tipos_esperados - tipos_na_data
            assert (
                len(tipos_faltantes) == 0
            ), f"Tipos de bolo faltantes em {data_teste}: {tipos_faltantes}"

    def test_propriedade_dados_5_anos_completos(self):
        """
        **Feature: fabrica-bolos-ml, Property 1: Completude dos dados de vendas**

        Para a geração de dados de 5 anos, todos os registros devem conter
        os campos obrigatórios com tipos válidos.

        **Valida: Requisitos 1.1**
        """
        # Gerar dados de 5 anos
        df_vendas = self.gerador.gerar_dados_5_anos()

        # Verificar se há dados
        assert len(df_vendas) > 0, "Nenhum dado gerado para 5 anos"

        # Verificar período correto (5 anos)
        data_min = pd.to_datetime(df_vendas["data"]).min().date()
        data_max = pd.to_datetime(df_vendas["data"]).max().date()

        data_inicio_esperada = DADOS_CONFIG["data_inicio"].date()
        data_fim_esperada = DADOS_CONFIG["data_fim"].date()

        assert (
            data_min == data_inicio_esperada
        ), f"Data mínima incorreta: esperada {data_inicio_esperada}, encontrada {data_min}"
        assert (
            data_max == data_fim_esperada
        ), f"Data máxima incorreta: esperada {data_fim_esperada}, encontrada {data_max}"

        # Verificar completude de todos os registros
        colunas_obrigatorias = [
            "data",
            "tipo_bolo",
            "quantidade_vendida",
            "preco_unitario",
        ]

        for coluna in colunas_obrigatorias:
            assert (
                coluna in df_vendas.columns
            ), f"Coluna obrigatória '{coluna}' não encontrada"

            valores_nulos = df_vendas[coluna].isnull().sum()
            assert (
                valores_nulos == 0
            ), f"Coluna '{coluna}' contém {valores_nulos} valores nulos"

        # Verificar se todos os tipos de bolo estão presentes
        tipos_gerados = set(df_vendas["tipo_bolo"].unique())
        tipos_esperados = set(self.tipos_bolo_esperados)

        assert tipos_gerados == tipos_esperados, (
            f"Tipos de bolo inconsistentes. Esperados: {tipos_esperados}, "
            f"Encontrados: {tipos_gerados}"
        )

        # Verificar se há vendas para todos os dias do período
        datas_unicas = pd.to_datetime(df_vendas["data"]).dt.date.unique()

        # Calcular número esperado de dias
        delta = data_fim_esperada - data_inicio_esperada
        dias_esperados = delta.days + 1

        # Cada dia deve ter vendas para todos os tipos de bolo
        registros_esperados = dias_esperados * len(self.tipos_bolo_esperados)

        assert len(df_vendas) == registros_esperados, (
            f"Número de registros incorreto. Esperado: {registros_esperados}, "
            f"Encontrado: {len(df_vendas)}"
        )

    def test_propriedade_arquivo_bronze_completo(self):
        """
        **Feature: fabrica-bolos-ml, Property 1: Completude dos dados de vendas**

        Para qualquer arquivo salvo na camada Bronze, deve conter dados completos
        e estrutura correta.

        **Valida: Requisitos 1.1**
        """
        # Verificar se o arquivo existe
        arquivo_vendas = Path(CAMINHOS["dados_bronze"]) / "vendas_diarias.csv"

        if arquivo_vendas.exists():
            # Carregar dados do arquivo
            df_vendas = pd.read_csv(arquivo_vendas, parse_dates=["data"])

            # Verificar se não está vazio
            assert len(df_vendas) > 0, "Arquivo de vendas está vazio"

            # Verificar estrutura
            colunas_obrigatorias = [
                "data",
                "tipo_bolo",
                "quantidade_vendida",
                "preco_unitario",
            ]
            for coluna in colunas_obrigatorias:
                assert (
                    coluna in df_vendas.columns
                ), f"Coluna obrigatória '{coluna}' não encontrada no arquivo"

            # Verificar completude
            for coluna in colunas_obrigatorias:
                valores_nulos = df_vendas[coluna].isnull().sum()
                assert (
                    valores_nulos == 0
                ), f"Arquivo contém {valores_nulos} valores nulos na coluna '{coluna}'"

            # Verificar tipos de dados
            assert df_vendas["data"].dtype.kind in [
                "M",
                "O",
            ], f"Coluna 'data' deve ser datetime, encontrado: {df_vendas['data'].dtype}"
            assert (
                df_vendas["tipo_bolo"].dtype == "object"
            ), f"Coluna 'tipo_bolo' deve ser string, encontrado: {df_vendas['tipo_bolo'].dtype}"
            assert df_vendas["quantidade_vendida"].dtype.kind in [
                "i",
                "u",
            ], f"Coluna 'quantidade_vendida' deve ser inteiro, encontrado: {df_vendas['quantidade_vendida'].dtype}"
            assert (
                df_vendas["preco_unitario"].dtype.kind == "f"
            ), f"Coluna 'preco_unitario' deve ser float, encontrado: {df_vendas['preco_unitario'].dtype}"


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
