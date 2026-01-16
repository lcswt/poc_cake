"""
Testes de propriedade para agregação correta na camada Gold.

**Feature: fabrica-bolos-ml, Property 7: Agregação correta na Gold**
**Valida: Requisitos 2.3**
"""

import pytest
import pandas as pd
import numpy as np
from datetime import datetime, date, timedelta
from hypothesis import given, strategies as st, settings
import sys
import os

# Adicionar o diretório scripts ao path
sys.path.append(os.path.join(os.path.dirname(__file__), "scripts"))

from agregacao_dados import AgregadorDados


class TestAgregacaoGold:
    """Testes de propriedade para validar agregação correta na camada Gold."""

    def setup_method(self):
        """Configuração inicial para cada teste."""
        self.agregador = AgregadorDados()

    def _criar_dados_vendas_mock(self, dados_vendas):
        """
        Cria DataFrame de vendas mock para testes.

        Args:
            dados_vendas: Lista de tuplas (data, tipo_bolo, quantidade, preco)

        Returns:
            DataFrame de vendas enriquecidas
        """
        vendas_mock = []
        for data, tipo_bolo, quantidade, preco in dados_vendas:
            receita_total = quantidade * preco
            vendas_mock.append(
                {
                    "data": data,
                    "tipo_bolo": tipo_bolo,
                    "quantidade_vendida": quantidade,
                    "preco_unitario": preco,
                    "receita_total": receita_total,
                    "mes": data.month,
                    "dia_semana": data.weekday(),
                    "dia_ano": data.timetuple().tm_yday,
                    "ano": data.year,
                    "trimestre": (data.month - 1) // 3 + 1,
                    "semana_ano": data.isocalendar()[1],
                    "eh_feriado": False,
                    "eh_fim_semana": data.weekday() >= 5,
                    "eh_dezembro": data.month == 12,
                    "nome_feriado": "",
                }
            )
        return pd.DataFrame(vendas_mock)

    def _criar_dados_custos_mock(self, dados_custos):
        """
        Cria DataFrame de custos mock para testes.

        Args:
            dados_custos: Lista de tuplas (data, custo_ingredientes, custo_mao_obra, custo_energia, custo_logistica)

        Returns:
            DataFrame de custos enriquecidos
        """
        custos_mock = []
        for data, custo_ing, custo_mao, custo_energia, custo_log in dados_custos:
            custo_total = custo_ing + custo_mao + custo_energia + custo_log
            custos_mock.append(
                {
                    "data": data,
                    "custo_ingredientes": custo_ing,
                    "custo_mao_obra": custo_mao,
                    "custo_energia": custo_energia,
                    "custo_logistica": custo_log,
                    "custo_total": custo_total,
                    "mes": data.month,
                    "dia_semana": data.weekday(),
                    "dia_ano": data.timetuple().tm_yday,
                    "ano": data.year,
                    "trimestre": (data.month - 1) // 3 + 1,
                    "semana_ano": data.isocalendar()[1],
                    "eh_feriado": False,
                    "eh_fim_semana": data.weekday() >= 5,
                    "eh_dezembro": data.month == 12,
                    "nome_feriado": "",
                }
            )
        return pd.DataFrame(custos_mock)

    @given(
        st.lists(
            st.tuples(
                st.dates(min_value=date(2020, 1, 1), max_value=date(2023, 12, 31)),
                st.sampled_from(
                    ["chocolate", "baunilha", "morango", "cenoura", "coco", "limao"]
                ),
                st.integers(min_value=1, max_value=1000),
                st.floats(
                    min_value=0.1,
                    max_value=100.0,
                    allow_nan=False,
                    allow_infinity=False,
                ),
            ),
            min_size=1,
            max_size=50,
        ),
        st.lists(
            st.tuples(
                st.dates(min_value=date(2020, 1, 1), max_value=date(2023, 12, 31)),
                st.floats(
                    min_value=1.0,
                    max_value=1000.0,
                    allow_nan=False,
                    allow_infinity=False,
                ),
                st.floats(
                    min_value=1.0,
                    max_value=1000.0,
                    allow_nan=False,
                    allow_infinity=False,
                ),
                st.floats(
                    min_value=1.0,
                    max_value=1000.0,
                    allow_nan=False,
                    allow_infinity=False,
                ),
                st.floats(
                    min_value=1.0,
                    max_value=1000.0,
                    allow_nan=False,
                    allow_infinity=False,
                ),
            ),
            min_size=1,
            max_size=50,
        ),
    )
    @settings(max_examples=100)
    def test_propriedade_agregacao_correta_na_gold(self, dados_vendas, dados_custos):
        """
        **Feature: fabrica-bolos-ml, Property 7: Agregação correta na Gold**

        Para qualquer conjunto de dados agregados, as métricas calculadas (somas, médias)
        devem corresponder aos cálculos manuais dos dados originais.

        **Valida: Requisitos 2.3**
        """
        # Criar DataFrames mock
        df_vendas = self._criar_dados_vendas_mock(dados_vendas)
        df_custos = self._criar_dados_custos_mock(dados_custos)

        # Executar agregação diária
        dados_agregados = self.agregador.agregar_dados_diarios(df_vendas, df_custos)

        # Verificar que a agregação preserva os totais
        # 1. Verificar soma total de demanda
        demanda_original = df_vendas["quantidade_vendida"].sum()
        demanda_agregada = dados_agregados["demanda_total"].sum()

        assert abs(demanda_original - demanda_agregada) < 0.01, (
            f"Soma de demanda não preservada: original={demanda_original}, "
            f"agregada={demanda_agregada}"
        )

        # 2. Verificar soma total de receita
        receita_original = df_vendas["receita_total"].sum()
        receita_agregada = dados_agregados["receita_total"].sum()

        assert abs(receita_original - receita_agregada) < 0.01, (
            f"Soma de receita não preservada: original={receita_original}, "
            f"agregada={receita_agregada}"
        )

        # 3. Verificar soma total de custos
        custo_original = df_custos["custo_total"].sum()
        custo_agregado = dados_agregados["custo_total"].sum()

        assert abs(custo_original - custo_agregado) < 0.01, (
            f"Soma de custos não preservada: original={custo_original}, "
            f"agregado={custo_agregado}"
        )

        # 4. Verificar que cada categoria de custo é preservada
        for categoria in [
            "custo_ingredientes",
            "custo_mao_obra",
            "custo_energia",
            "custo_logistica",
        ]:
            custo_cat_original = df_custos[categoria].sum()
            custo_cat_agregado = dados_agregados[categoria].sum()

            assert abs(custo_cat_original - custo_cat_agregado) < 0.01, (
                f"Soma de {categoria} não preservada: original={custo_cat_original}, "
                f"agregado={custo_cat_agregado}"
            )

        # 5. Verificar cálculo de margem
        margem_calculada_manual = receita_original - custo_original
        margem_agregada = dados_agregados["margem"].sum()

        assert abs(margem_calculada_manual - margem_agregada) < 0.01, (
            f"Cálculo de margem incorreto: manual={margem_calculada_manual}, "
            f"agregado={margem_agregada}"
        )

    @given(
        st.lists(
            st.tuples(
                st.dates(min_value=date(2020, 1, 1), max_value=date(2020, 12, 31)),
                st.sampled_from(["chocolate", "baunilha", "morango"]),
                st.integers(min_value=1, max_value=100),
                st.floats(
                    min_value=1.0, max_value=50.0, allow_nan=False, allow_infinity=False
                ),
            ),
            min_size=7,  # Pelo menos uma semana de dados
            max_size=100,
        )
    )
    @settings(max_examples=50)
    def test_propriedade_agregacao_semanal_correta(self, dados_vendas):
        """
        Testa se a agregação semanal preserva os totais dos dados diários.
        """
        # Criar dados mock com custos correspondentes
        df_vendas = self._criar_dados_vendas_mock(dados_vendas)

        # Criar custos mock para as mesmas datas
        dados_custos = []
        for _, row in df_vendas.iterrows():
            dados_custos.append(
                (
                    row["data"],
                    np.random.uniform(10, 100),  # custo_ingredientes
                    np.random.uniform(10, 100),  # custo_mao_obra
                    np.random.uniform(10, 100),  # custo_energia
                    np.random.uniform(10, 100),  # custo_logistica
                )
            )

        df_custos = self._criar_dados_custos_mock(dados_custos)

        # Executar agregações
        dados_diarios = self.agregador.agregar_dados_diarios(df_vendas, df_custos)
        dados_semanais = self.agregador.agregar_dados_semanais(dados_diarios)

        # Verificar que os totais semanais correspondem à soma dos dados diários
        total_demanda_diaria = dados_diarios["demanda_total"].sum()
        total_demanda_semanal = dados_semanais["demanda_total"].sum()

        assert abs(total_demanda_diaria - total_demanda_semanal) < 0.01, (
            f"Agregação semanal não preserva demanda total: "
            f"diária={total_demanda_diaria}, semanal={total_demanda_semanal}"
        )

        total_receita_diaria = dados_diarios["receita_total"].sum()
        total_receita_semanal = dados_semanais["receita_total"].sum()

        assert abs(total_receita_diaria - total_receita_semanal) < 0.01, (
            f"Agregação semanal não preserva receita total: "
            f"diária={total_receita_diaria}, semanal={total_receita_semanal}"
        )

    @given(
        st.lists(
            st.tuples(
                st.dates(min_value=date(2020, 1, 1), max_value=date(2020, 12, 31)),
                st.sampled_from(["chocolate", "baunilha"]),
                st.integers(min_value=1, max_value=100),
                st.floats(
                    min_value=1.0, max_value=50.0, allow_nan=False, allow_infinity=False
                ),
            ),
            min_size=30,  # Pelo menos um mês de dados
            max_size=100,
        )
    )
    @settings(max_examples=30)
    def test_propriedade_agregacao_mensal_correta(self, dados_vendas):
        """
        Testa se a agregação mensal preserva os totais dos dados diários.
        """
        # Criar dados mock
        df_vendas = self._criar_dados_vendas_mock(dados_vendas)

        # Criar custos mock para as mesmas datas
        dados_custos = []
        for _, row in df_vendas.iterrows():
            dados_custos.append(
                (
                    row["data"],
                    np.random.uniform(10, 100),
                    np.random.uniform(10, 100),
                    np.random.uniform(10, 100),
                    np.random.uniform(10, 100),
                )
            )

        df_custos = self._criar_dados_custos_mock(dados_custos)

        # Executar agregações
        dados_diarios = self.agregador.agregar_dados_diarios(df_vendas, df_custos)
        dados_mensais = self.agregador.agregar_dados_mensais(dados_diarios)

        # Verificar que os totais mensais correspondem à soma dos dados diários
        total_demanda_diaria = dados_diarios["demanda_total"].sum()
        total_demanda_mensal = dados_mensais["demanda_total"].sum()

        assert abs(total_demanda_diaria - total_demanda_mensal) < 0.01, (
            f"Agregação mensal não preserva demanda total: "
            f"diária={total_demanda_diaria}, mensal={total_demanda_mensal}"
        )

        # Verificar que as médias diárias são calculadas corretamente
        for _, row in dados_mensais.iterrows():
            demanda_media_calculada = row["demanda_total"] / row["dias_no_mes"]
            demanda_media_reportada = row["demanda_media_diaria"]

            assert abs(demanda_media_calculada - demanda_media_reportada) < 0.01, (
                f"Média diária mensal incorreta: calculada={demanda_media_calculada}, "
                f"reportada={demanda_media_reportada}"
            )

    @given(
        st.lists(
            st.dates(min_value=date(2020, 1, 1), max_value=date(2020, 12, 31)),
            min_size=10,
            max_size=50,
        )
    )
    @settings(max_examples=50)
    def test_propriedade_medias_moveis_corretas(self, datas):
        """
        Testa se as médias móveis são calculadas corretamente.
        """
        # Criar dados mock simples
        dados_vendas = []
        for data in sorted(set(datas)):  # Remove duplicatas e ordena
            dados_vendas.append((data, "chocolate", 100, 10.0))

        df_vendas = self._criar_dados_vendas_mock(dados_vendas)

        # Criar custos mock
        dados_custos = [
            (data, 50.0, 30.0, 20.0, 10.0) for data, _, _, _ in dados_vendas
        ]
        df_custos = self._criar_dados_custos_mock(dados_custos)

        # Executar agregação
        dados_diarios = self.agregador.agregar_dados_diarios(df_vendas, df_custos)
        dados_com_ma = self.agregador.calcular_medias_moveis(dados_diarios, [7])

        # Verificar que as médias móveis são calculadas corretamente
        if len(dados_com_ma) >= 7:
            # Para dados uniformes, a média móvel de 7 dias deve ser igual ao valor individual
            for i in range(6, len(dados_com_ma)):
                janela_dados = dados_com_ma["demanda_total"].iloc[i - 6 : i + 1]
                media_esperada = janela_dados.mean()
                media_calculada = dados_com_ma["demanda_total_ma_7d"].iloc[i]

                assert abs(media_esperada - media_calculada) < 0.01, (
                    f"Média móvel incorreta no índice {i}: "
                    f"esperada={media_esperada}, calculada={media_calculada}"
                )


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
