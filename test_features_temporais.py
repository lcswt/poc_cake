"""
Testes de propriedade para features temporais.

**Feature: fabrica-bolos-ml, Property 8: Features temporais corretas**
**Valida: Requisitos 2.4**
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

from enriquecimento_dados import EnriquecedorDados
from utils.feriados_brasileiros import FeriadosBrasileiros


class TestFeaturesTemporais:
    """Testes de propriedade para validar features temporais corretas."""

    def setup_method(self):
        """Configuração inicial para cada teste."""
        self.enriquecedor = EnriquecedorDados()
        self.feriados = FeriadosBrasileiros()

    @given(st.dates(min_value=date(2020, 1, 1), max_value=date(2030, 12, 31)))
    @settings(max_examples=100)
    def test_propriedade_features_temporais_corretas(self, data_teste):
        """
        **Feature: fabrica-bolos-ml, Property 8: Features temporais corretas**

        Para qualquer data processada, as features temporais geradas (mês, dia_semana,
        indicadores de feriado) devem corresponder aos valores reais da data.

        **Valida: Requisitos 2.4**
        """
        # Criar DataFrame de teste com a data
        df_teste = pd.DataFrame(
            {"data": [data_teste.strftime("%Y-%m-%d")], "valor": [100]}
        )

        # Aplicar criação de features temporais
        resultado = self.enriquecedor.criar_features_temporais(df_teste)

        # Verificar que todas as features temporais foram criadas
        features_esperadas = [
            "mes",
            "dia_semana",
            "dia_ano",
            "ano",
            "trimestre",
            "semana_ano",
        ]
        for feature in features_esperadas:
            assert feature in resultado.columns, f"Feature '{feature}' não foi criada"

        # Verificar valores das features temporais
        linha = resultado.iloc[0]

        # Verificar mês
        assert linha["mes"] == data_teste.month, (
            f"Mês incorreto para {data_teste}: "
            f"calculado={linha['mes']}, esperado={data_teste.month}"
        )

        # Verificar dia da semana (pandas usa 0=segunda, 6=domingo)
        dia_semana_esperado = data_teste.weekday()
        assert linha["dia_semana"] == dia_semana_esperado, (
            f"Dia da semana incorreto para {data_teste}: "
            f"calculado={linha['dia_semana']}, esperado={dia_semana_esperado}"
        )

        # Verificar dia do ano
        dia_ano_esperado = data_teste.timetuple().tm_yday
        assert linha["dia_ano"] == dia_ano_esperado, (
            f"Dia do ano incorreto para {data_teste}: "
            f"calculado={linha['dia_ano']}, esperado={dia_ano_esperado}"
        )

        # Verificar ano
        assert linha["ano"] == data_teste.year, (
            f"Ano incorreto para {data_teste}: "
            f"calculado={linha['ano']}, esperado={data_teste.year}"
        )

        # Verificar trimestre
        trimestre_esperado = (data_teste.month - 1) // 3 + 1
        assert linha["trimestre"] == trimestre_esperado, (
            f"Trimestre incorreto para {data_teste}: "
            f"calculado={linha['trimestre']}, esperado={trimestre_esperado}"
        )

        # Verificar semana do ano (ISO week)
        semana_esperada = data_teste.isocalendar()[1]
        assert linha["semana_ano"] == semana_esperada, (
            f"Semana do ano incorreta para {data_teste}: "
            f"calculado={linha['semana_ano']}, esperado={semana_esperada}"
        )

    @given(st.dates(min_value=date(2020, 1, 1), max_value=date(2030, 12, 31)))
    @settings(max_examples=100)
    def test_propriedade_indicadores_feriados_fins_semana_corretos(self, data_teste):
        """
        **Feature: fabrica-bolos-ml, Property 8: Features temporais corretas**

        Para qualquer data processada, os indicadores de feriados e fins de semana
        devem corresponder aos valores reais da data.

        **Valida: Requisitos 2.4**
        """
        # Criar DataFrame de teste com a data
        df_teste = pd.DataFrame(
            {"data": [data_teste.strftime("%Y-%m-%d")], "valor": [100]}
        )

        # Aplicar adição de indicadores
        resultado = self.enriquecedor.adicionar_indicadores_feriados_fins_semana(
            df_teste
        )

        # Verificar que todos os indicadores foram criados
        indicadores_esperados = [
            "eh_feriado",
            "eh_fim_semana",
            "eh_dezembro",
            "nome_feriado",
        ]
        for indicador in indicadores_esperados:
            assert (
                indicador in resultado.columns
            ), f"Indicador '{indicador}' não foi criado"

        linha = resultado.iloc[0]

        # Verificar indicador de fim de semana
        eh_fim_semana_esperado = data_teste.weekday() >= 5  # 5=sábado, 6=domingo
        assert linha["eh_fim_semana"] == eh_fim_semana_esperado, (
            f"Indicador de fim de semana incorreto para {data_teste}: "
            f"calculado={linha['eh_fim_semana']}, esperado={eh_fim_semana_esperado}"
        )

        # Verificar indicador de dezembro
        eh_dezembro_esperado = data_teste.month == 12
        assert linha["eh_dezembro"] == eh_dezembro_esperado, (
            f"Indicador de dezembro incorreto para {data_teste}: "
            f"calculado={linha['eh_dezembro']}, esperado={eh_dezembro_esperado}"
        )

        # Verificar indicador de feriado usando a classe FeriadosBrasileiros
        eh_feriado_esperado = self.feriados.eh_feriado(data_teste)
        assert linha["eh_feriado"] == eh_feriado_esperado, (
            f"Indicador de feriado incorreto para {data_teste}: "
            f"calculado={linha['eh_feriado']}, esperado={eh_feriado_esperado}"
        )

        # Verificar consistência entre eh_feriado e nome_feriado
        if linha["eh_feriado"]:
            assert (
                linha["nome_feriado"] is not None
            ), f"Data marcada como feriado mas sem nome: {data_teste}"
        else:
            assert (
                linha["nome_feriado"] is None
            ), f"Data não-feriado com nome de feriado: {data_teste} - {linha['nome_feriado']}"

    @given(
        st.lists(
            st.dates(min_value=date(2020, 1, 1), max_value=date(2030, 12, 31)),
            min_size=1,
            max_size=50,
        )
    )
    @settings(max_examples=50)
    def test_propriedade_features_temporais_multiplas_datas(self, lista_datas):
        """
        **Feature: fabrica-bolos-ml, Property 8: Features temporais corretas**

        Para qualquer lista de datas processadas, todas as features temporais
        devem ser calculadas corretamente para cada data.

        **Valida: Requisitos 2.4**
        """
        # Criar DataFrame de teste com múltiplas datas
        df_teste = pd.DataFrame(
            {
                "data": [data.strftime("%Y-%m-%d") for data in lista_datas],
                "valor": list(range(len(lista_datas))),
            }
        )

        # Aplicar enriquecimento completo (features temporais + indicadores)
        resultado = self.enriquecedor.criar_features_temporais(df_teste)
        resultado = self.enriquecedor.adicionar_indicadores_feriados_fins_semana(
            resultado
        )

        # Verificar que o número de linhas se mantém
        assert len(resultado) == len(
            lista_datas
        ), f"Número de linhas alterado: original={len(lista_datas)}, resultado={len(resultado)}"

        # Verificar cada linha individualmente
        for i, data_original in enumerate(lista_datas):
            linha = resultado.iloc[i]

            # Verificar que a data não foi alterada
            data_resultado = pd.to_datetime(linha["data"]).date()
            assert (
                data_resultado == data_original
            ), f"Data alterada na linha {i}: original={data_original}, resultado={data_resultado}"

            # Verificar features temporais
            assert linha["mes"] == data_original.month
            assert linha["dia_semana"] == data_original.weekday()
            assert linha["ano"] == data_original.year

            # Verificar indicadores
            assert linha["eh_fim_semana"] == (data_original.weekday() >= 5)
            assert linha["eh_dezembro"] == (data_original.month == 12)
            assert linha["eh_feriado"] == self.feriados.eh_feriado(data_original)

    @given(
        st.dates(min_value=date(2020, 1, 1), max_value=date(2030, 12, 31)),
        st.integers(min_value=1, max_value=100),
        st.floats(
            min_value=1.0, max_value=100.0, allow_nan=False, allow_infinity=False
        ),
    )
    @settings(max_examples=100)
    def test_propriedade_enriquecimento_vendas_preserva_dados_originais(
        self, data_teste, quantidade, preco
    ):
        """
        **Feature: fabrica-bolos-ml, Property 8: Features temporais corretas**

        Para qualquer enriquecimento de dados de vendas, os dados originais devem ser
        preservados e as features temporais devem ser adicionadas corretamente.

        **Valida: Requisitos 2.4**
        """
        # Criar DataFrame de vendas de teste
        df_vendas = pd.DataFrame(
            {
                "data": [data_teste.strftime("%Y-%m-%d")],
                "tipo_bolo": ["chocolate"],
                "quantidade_vendida": [quantidade],
                "preco_unitario": [preco],
            }
        )

        # Aplicar enriquecimento completo de vendas
        resultado = self.enriquecedor.enriquecer_dados_vendas(df_vendas)

        # Verificar que dados originais foram preservados
        assert resultado.iloc[0]["tipo_bolo"] == "chocolate"
        assert resultado.iloc[0]["quantidade_vendida"] == quantidade
        assert resultado.iloc[0]["preco_unitario"] == preco

        # Verificar que receita total foi calculada corretamente
        receita_esperada = quantidade * preco
        assert abs(resultado.iloc[0]["receita_total"] - receita_esperada) < 0.01, (
            f"Receita total incorreta: calculada={resultado.iloc[0]['receita_total']}, "
            f"esperada={receita_esperada}"
        )

        # Verificar que features temporais foram adicionadas corretamente
        assert resultado.iloc[0]["mes"] == data_teste.month
        assert resultado.iloc[0]["dia_semana"] == data_teste.weekday()
        assert resultado.iloc[0]["ano"] == data_teste.year
        assert resultado.iloc[0]["eh_fim_semana"] == (data_teste.weekday() >= 5)
        assert resultado.iloc[0]["eh_dezembro"] == (data_teste.month == 12)

    @given(
        st.dates(min_value=date(2020, 1, 1), max_value=date(2030, 12, 31)),
        st.floats(
            min_value=0.0, max_value=1000.0, allow_nan=False, allow_infinity=False
        ),
        st.floats(
            min_value=0.0, max_value=1000.0, allow_nan=False, allow_infinity=False
        ),
        st.floats(
            min_value=0.0, max_value=1000.0, allow_nan=False, allow_infinity=False
        ),
        st.floats(
            min_value=0.0, max_value=1000.0, allow_nan=False, allow_infinity=False
        ),
    )
    @settings(max_examples=100)
    def test_propriedade_enriquecimento_custos_preserva_dados_originais(
        self, data_teste, custo_ing, custo_mao, custo_energia, custo_log
    ):
        """
        **Feature: fabrica-bolos-ml, Property 8: Features temporais corretas**

        Para qualquer enriquecimento de dados de custos, os dados originais devem ser
        preservados e as features temporais devem ser adicionadas corretamente.

        **Valida: Requisitos 2.4**
        """
        # Criar DataFrame de custos de teste
        df_custos = pd.DataFrame(
            {
                "data": [data_teste.strftime("%Y-%m-%d")],
                "custo_ingredientes": [custo_ing],
                "custo_mao_obra": [custo_mao],
                "custo_energia": [custo_energia],
                "custo_logistica": [custo_log],
            }
        )

        # Aplicar enriquecimento completo de custos
        resultado = self.enriquecedor.enriquecer_dados_custos(df_custos)

        # Verificar que dados originais foram preservados
        assert resultado.iloc[0]["custo_ingredientes"] == custo_ing
        assert resultado.iloc[0]["custo_mao_obra"] == custo_mao
        assert resultado.iloc[0]["custo_energia"] == custo_energia
        assert resultado.iloc[0]["custo_logistica"] == custo_log

        # Verificar que custo total foi calculado corretamente
        custo_total_esperado = custo_ing + custo_mao + custo_energia + custo_log
        assert abs(resultado.iloc[0]["custo_total"] - custo_total_esperado) < 0.01, (
            f"Custo total incorreto: calculado={resultado.iloc[0]['custo_total']}, "
            f"esperado={custo_total_esperado}"
        )

        # Verificar que features temporais foram adicionadas corretamente
        assert resultado.iloc[0]["mes"] == data_teste.month
        assert resultado.iloc[0]["dia_semana"] == data_teste.weekday()
        assert resultado.iloc[0]["ano"] == data_teste.year
        assert resultado.iloc[0]["eh_fim_semana"] == (data_teste.weekday() >= 5)
        assert resultado.iloc[0]["eh_dezembro"] == (data_teste.month == 12)


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
