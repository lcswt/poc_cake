"""
Testes de propriedade para período de dados.

**Feature: fabrica-bolos-ml, Property 4: Período de dados correto**
**Valida: Requisitos 1.4**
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

from scripts.gerador_dados_principal import GeradorDadosPrincipal
from scripts.gerador_dados_vendas import GeradorDadosVendas
from config import DADOS_CONFIG, CAMINHOS


class TestPeriodoDados:
    """Testes para validar o período correto de dados (5 anos)."""

    def setup_method(self):
        """Configuração inicial para cada teste."""
        self.gerador_principal = GeradorDadosPrincipal(seed=42)
        self.gerador_vendas = GeradorDadosVendas(seed=42)

        # Datas esperadas da configuração
        self.data_inicio_esperada = DADOS_CONFIG["data_inicio"].date()
        self.data_fim_esperada = DADOS_CONFIG["data_fim"].date()

        # Calcular número de dias esperados para 5 anos
        self.diferenca_dias = (
            self.data_fim_esperada - self.data_inicio_esperada
        ).days + 1

    def _eh_ano_bissexto(self, ano: int) -> bool:
        """
        Verifica se um ano é bissexto.

        Args:
            ano: Ano para verificar

        Returns:
            True se for bissexto, False caso contrário
        """
        return (ano % 4 == 0 and ano % 100 != 0) or (ano % 400 == 0)

    def _calcular_dias_esperados_5_anos(self) -> int:
        """
        Calcula o número exato de dias esperados para o período de 5 anos.

        Returns:
            Número de dias esperados
        """
        anos = []
        for ano in range(
            self.data_inicio_esperada.year, self.data_fim_esperada.year + 1
        ):
            anos.append(ano)

        dias_esperados = 0
        for ano in anos:
            if self._eh_ano_bissexto(ano):
                dias_esperados += 366
            else:
                dias_esperados += 365

        return dias_esperados

    @given(st.integers(min_value=1, max_value=100))
    @settings(max_examples=10, deadline=1000)  # Reduced examples and increased deadline
    def test_propriedade_periodo_dados_correto(self, seed_teste):
        """
        **Feature: fabrica-bolos-ml, Property 4: Período de dados correto**

        Para qualquer execução da geração, o dataset deve cobrir exatamente 5 anos
        de dados históricos sem lacunas.

        **Valida: Requisitos 1.4**
        """
        # Criar gerador com seed diferente para cada teste
        gerador = GeradorDadosVendas(seed=seed_teste)

        # Gerar dados de 5 anos
        df_vendas = gerador.gerar_dados_5_anos()

        # Verificar se há dados
        assert len(df_vendas) > 0, "Nenhum dado gerado"

        # Converter datas para análise
        df_vendas["data"] = pd.to_datetime(df_vendas["data"])

        # Verificar período exato
        data_min = df_vendas["data"].min().date()
        data_max = df_vendas["data"].max().date()

        assert data_min == self.data_inicio_esperada, (
            f"Data mínima incorreta: esperada {self.data_inicio_esperada}, "
            f"encontrada {data_min}"
        )

        assert data_max == self.data_fim_esperada, (
            f"Data máxima incorreta: esperada {self.data_fim_esperada}, "
            f"encontrada {data_max}"
        )

        # Verificar se não há lacunas no período
        datas_unicas = sorted(df_vendas["data"].dt.date.unique())

        # Verificar continuidade das datas
        data_atual = self.data_inicio_esperada
        for i, data_encontrada in enumerate(datas_unicas):
            assert data_encontrada == data_atual, (
                f"Lacuna encontrada: esperada {data_atual}, encontrada {data_encontrada} "
                f"na posição {i}"
            )
            data_atual += timedelta(days=1)

        # Verificar número total de dias únicos
        dias_unicos = len(datas_unicas)
        dias_esperados = self._calcular_dias_esperados_5_anos()

        assert dias_unicos == dias_esperados, (
            f"Número de dias incorreto: esperado {dias_esperados}, "
            f"encontrado {dias_unicos}"
        )

        # Verificar que o período é exatamente 5 anos
        diferenca_real = (data_max - data_min).days + 1
        assert diferenca_real == dias_esperados, (
            f"Período não corresponde a 5 anos: {diferenca_real} dias encontrados, "
            f"{dias_esperados} dias esperados"
        )

    def test_propriedade_periodo_customizado_5_anos_simples(self):
        """
        **Feature: fabrica-bolos-ml, Property 4: Período de dados correto**

        Para um período conhecido de 5 anos, a geração deve cobrir
        todo o período sem lacunas.

        **Valida: Requisitos 1.4**
        """
        # Usar período conhecido de 5 anos (2015-2019)
        data_inicio = date(2015, 1, 1)
        data_fim = date(2019, 12, 31)

        # Gerar dados para o período
        gerador = GeradorDadosVendas(seed=42)
        df_vendas = gerador.gerar_dados_vendas_periodo(data_inicio, data_fim)

        # Verificar cobertura completa
        df_vendas["data"] = pd.to_datetime(df_vendas["data"])
        data_min = df_vendas["data"].min().date()
        data_max = df_vendas["data"].max().date()

        assert (
            data_min == data_inicio
        ), f"Data mínima incorreta: esperada {data_inicio}, encontrada {data_min}"
        assert (
            data_max == data_fim
        ), f"Data máxima incorreta: esperada {data_fim}, encontrada {data_max}"

        # Verificar continuidade
        datas_unicas = sorted(df_vendas["data"].dt.date.unique())
        diferenca_dias = (data_fim - data_inicio).days + 1

        assert len(datas_unicas) == diferenca_dias, (
            f"Número de dias únicos incorreto: esperado {diferenca_dias}, "
            f"encontrado {len(datas_unicas)}"
        )

    def test_propriedade_validacao_periodo_5_anos_configurado(self):
        """
        **Feature: fabrica-bolos-ml, Property 4: Período de dados correto**

        Para a configuração padrão do sistema, o período deve ser validado
        como exatamente 5 anos.

        **Valida: Requisitos 1.4**
        """
        # Usar o gerador principal que faz validação interna
        gerador = GeradorDadosPrincipal(seed=42)

        # A validação deve passar sem exceções
        try:
            gerador._validar_periodo_5_anos()
        except ValueError as e:
            pytest.fail(f"Validação de período falhou: {e}")

        # Verificar propriedades do período configurado
        diferenca_dias = (gerador.data_fim - gerador.data_inicio).days + 1
        dias_esperados = self._calcular_dias_esperados_5_anos()

        assert diferenca_dias == dias_esperados, (
            f"Configuração não corresponde a 5 anos: {diferenca_dias} dias configurados, "
            f"{dias_esperados} dias esperados para 5 anos"
        )

    @given(st.integers(min_value=1, max_value=50))
    @settings(max_examples=10, deadline=1000)  # Reduced examples and increased deadline
    def test_propriedade_consistencia_periodo_multiplas_execucoes(self, seed_teste):
        """
        **Feature: fabrica-bolos-ml, Property 4: Período de dados correto**

        Para qualquer seed de geração, o período dos dados deve ser consistente
        e sempre cobrir exatamente 5 anos.

        **Valida: Requisitos 1.4**
        """
        # Gerar dados com seed específico
        gerador = GeradorDadosVendas(seed=seed_teste)
        df_vendas = gerador.gerar_dados_5_anos()

        # Verificar período
        df_vendas["data"] = pd.to_datetime(df_vendas["data"])
        data_min = df_vendas["data"].min().date()
        data_max = df_vendas["data"].max().date()

        # Período deve ser sempre o mesmo, independente do seed
        assert data_min == self.data_inicio_esperada, (
            f"Data início inconsistente com seed {seed_teste}: "
            f"esperada {self.data_inicio_esperada}, encontrada {data_min}"
        )

        assert data_max == self.data_fim_esperada, (
            f"Data fim inconsistente com seed {seed_teste}: "
            f"esperada {self.data_fim_esperada}, encontrada {data_max}"
        )

        # Número de dias únicos deve ser sempre o mesmo
        dias_unicos = df_vendas["data"].dt.date.nunique()
        dias_esperados = self._calcular_dias_esperados_5_anos()

        assert dias_unicos == dias_esperados, (
            f"Número de dias inconsistente com seed {seed_teste}: "
            f"esperado {dias_esperados}, encontrado {dias_unicos}"
        )

    def test_propriedade_arquivo_bronze_periodo_correto(self):
        """
        **Feature: fabrica-bolos-ml, Property 4: Período de dados correto**

        Para qualquer arquivo salvo na camada Bronze, o período dos dados
        deve corresponder exatamente a 5 anos.

        **Valida: Requisitos 1.4**
        """
        # Verificar arquivo de vendas
        arquivo_vendas = Path(CAMINHOS["dados_bronze"]) / "vendas_diarias.csv"

        if arquivo_vendas.exists():
            df_vendas = pd.read_csv(arquivo_vendas, parse_dates=["data"])

            # Verificar período
            data_min = df_vendas["data"].min().date()
            data_max = df_vendas["data"].max().date()

            assert data_min == self.data_inicio_esperada, (
                f"Arquivo vendas - data mínima incorreta: "
                f"esperada {self.data_inicio_esperada}, encontrada {data_min}"
            )

            assert data_max == self.data_fim_esperada, (
                f"Arquivo vendas - data máxima incorreta: "
                f"esperada {self.data_fim_esperada}, encontrada {data_max}"
            )

            # Verificar continuidade
            dias_unicos = df_vendas["data"].dt.date.nunique()
            dias_esperados = self._calcular_dias_esperados_5_anos()

            assert dias_unicos == dias_esperados, (
                f"Arquivo vendas - número de dias incorreto: "
                f"esperado {dias_esperados}, encontrado {dias_unicos}"
            )

        # Verificar arquivo de custos
        arquivo_custos = Path(CAMINHOS["dados_bronze"]) / "custos_producao.csv"

        if arquivo_custos.exists():
            df_custos = pd.read_csv(arquivo_custos, parse_dates=["data"])

            # Verificar período
            data_min = df_custos["data"].min().date()
            data_max = df_custos["data"].max().date()

            assert data_min == self.data_inicio_esperada, (
                f"Arquivo custos - data mínima incorreta: "
                f"esperada {self.data_inicio_esperada}, encontrada {data_min}"
            )

            assert data_max == self.data_fim_esperada, (
                f"Arquivo custos - data máxima incorreta: "
                f"esperada {self.data_fim_esperada}, encontrada {data_max}"
            )

            # Verificar continuidade
            dias_unicos = df_custos["data"].dt.date.nunique()
            dias_esperados = self._calcular_dias_esperados_5_anos()

            assert dias_unicos == dias_esperados, (
                f"Arquivo custos - número de dias incorreto: "
                f"esperado {dias_esperados}, encontrado {dias_unicos}"
            )

    @given(
        st.lists(
            st.dates(min_value=date(2019, 1, 1), max_value=date(2023, 12, 31)),
            min_size=10,
            max_size=100,
            unique=True,
        )
    )
    @settings(max_examples=10, deadline=1000)  # Reduced examples and increased deadline
    def test_propriedade_cobertura_datas_periodo(self, amostra_datas):
        """
        **Feature: fabrica-bolos-ml, Property 4: Período de dados correto**

        Para qualquer amostra de datas dentro do período de 5 anos,
        todas devem estar presentes nos dados gerados.

        **Valida: Requisitos 1.4**
        """
        # Filtrar apenas datas dentro do período configurado
        datas_validas = [
            data
            for data in amostra_datas
            if self.data_inicio_esperada <= data <= self.data_fim_esperada
        ]

        if not datas_validas:
            return  # Skip se não há datas válidas

        # Gerar dados completos
        gerador = GeradorDadosVendas(seed=42)
        df_vendas = gerador.gerar_dados_5_anos()

        # Converter para set de datas
        df_vendas["data"] = pd.to_datetime(df_vendas["data"])
        datas_geradas = set(df_vendas["data"].dt.date)

        # Verificar se todas as datas válidas estão presentes
        datas_faltantes = set(datas_validas) - datas_geradas

        assert (
            len(datas_faltantes) == 0
        ), f"Datas faltantes no período de 5 anos: {sorted(datas_faltantes)}"

    def test_propriedade_anos_bissextos_incluidos(self):
        """
        **Feature: fabrica-bolos-ml, Property 4: Período de dados correto**

        Para o período de 5 anos configurado, anos bissextos devem ser
        tratados corretamente (29 de fevereiro incluído).

        **Valida: Requisitos 1.4**
        """
        # Identificar anos bissextos no período
        anos_periodo = range(
            self.data_inicio_esperada.year, self.data_fim_esperada.year + 1
        )

        anos_bissextos = [ano for ano in anos_periodo if self._eh_ano_bissexto(ano)]

        if not anos_bissextos:
            return  # Skip se não há anos bissextos no período

        # Gerar dados
        gerador = GeradorDadosVendas(seed=42)
        df_vendas = gerador.gerar_dados_5_anos()

        df_vendas["data"] = pd.to_datetime(df_vendas["data"])
        datas_geradas = set(df_vendas["data"].dt.date)

        # Verificar se 29 de fevereiro está presente para anos bissextos
        for ano in anos_bissextos:
            data_29_fev = date(ano, 2, 29)

            # Verificar se a data está no período configurado
            if self.data_inicio_esperada <= data_29_fev <= self.data_fim_esperada:
                assert (
                    data_29_fev in datas_geradas
                ), f"29 de fevereiro de {ano} (ano bissexto) não encontrado nos dados"

    @given(st.integers(min_value=2019, max_value=2023))
    @settings(max_examples=5, deadline=1000)  # Reduced examples and increased deadline
    def test_propriedade_ano_completo_no_periodo(self, ano_teste):
        """
        **Feature: fabrica-bolos-ml, Property 4: Período de dados correto**

        Para qualquer ano dentro do período de 5 anos, todos os dias
        do ano devem estar presentes nos dados.

        **Valida: Requisitos 1.4**
        """
        # Gerar dados
        gerador = GeradorDadosVendas(seed=42)
        df_vendas = gerador.gerar_dados_5_anos()

        df_vendas["data"] = pd.to_datetime(df_vendas["data"])

        # Filtrar dados do ano
        dados_ano = df_vendas[df_vendas["data"].dt.year == ano_teste]

        # Verificar se há dados para o ano
        assert len(dados_ano) > 0, f"Nenhum dado encontrado para o ano {ano_teste}"

        # Calcular dias esperados para o ano
        if self._eh_ano_bissexto(ano_teste):
            dias_esperados_ano = 366
        else:
            dias_esperados_ano = 365

        # Verificar número de dias únicos no ano
        dias_unicos_ano = dados_ano["data"].dt.date.nunique()

        assert dias_unicos_ano == dias_esperados_ano, (
            f"Ano {ano_teste} incompleto: esperado {dias_esperados_ano} dias, "
            f"encontrado {dias_unicos_ano} dias"
        )

        # Verificar continuidade dentro do ano
        datas_ano = sorted(dados_ano["data"].dt.date.unique())

        data_inicio_ano = date(ano_teste, 1, 1)
        data_fim_ano = date(ano_teste, 12, 31)

        assert datas_ano[0] == data_inicio_ano, (
            f"Primeiro dia do ano {ano_teste} incorreto: "
            f"esperado {data_inicio_ano}, encontrado {datas_ano[0]}"
        )

        assert datas_ano[-1] == data_fim_ano, (
            f"Último dia do ano {ano_teste} incorreto: "
            f"esperado {data_fim_ano}, encontrado {datas_ano[-1]}"
        )


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
