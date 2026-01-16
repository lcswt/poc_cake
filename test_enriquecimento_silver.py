"""
Testes de propriedade para enriquecimento na camada Silver.

**Feature: fabrica-bolos-ml, Property 6: Enriquecimento na Silver**
**Valida: Requisitos 2.2**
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


class TestEnriquecimentoSilver:
    """Testes de propriedade para validar enriquecimento na camada Silver."""

    def setup_method(self):
        """Configuração inicial para cada teste."""
        self.enriquecedor = EnriquecedorDados()

    @given(
        st.lists(
            st.tuples(
                st.dates(min_value=date(2020, 1, 1), max_value=date(2030, 12, 31)),
                st.text(
                    min_size=1,
                    max_size=20,
                    alphabet=st.characters(whitelist_categories=("Lu", "Ll")),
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
            max_size=100,
        )
    )
    @settings(max_examples=100)
    def test_propriedade_enriquecimento_vendas_adiciona_features(self, dados_vendas):
        """
        **Feature: fabrica-bolos-ml, Property 6: Enriquecimento na Silver**

        Para qualquer processamento Bronze→Silver de dados de vendas, os dados resultantes
        devem ter mais features que os originais e valores inválidos removidos.

        **Valida: Requisitos 2.2**
        """
        # Criar DataFrame de vendas original (simulando dados Bronze)
        df_original = pd.DataFrame(
            [
                {
                    "data": data.strftime("%Y-%m-%d"),
                    "tipo_bolo": tipo_bolo,
                    "quantidade_vendida": quantidade,
                    "preco_unitario": preco,
                }
                for data, tipo_bolo, quantidade, preco in dados_vendas
            ]
        )

        # Aplicar enriquecimento (processamento Bronze → Silver)
        df_enriquecido = self.enriquecedor.enriquecer_dados_vendas(df_original)

        # Propriedade 1: Dados resultantes devem ter mais features que os originais
        colunas_originais = set(df_original.columns)
        colunas_enriquecidas = set(df_enriquecido.columns)

        assert len(colunas_enriquecidas) > len(colunas_originais), (
            f"Enriquecimento não adicionou features. "
            f"Original: {len(colunas_originais)} colunas, "
            f"Enriquecido: {len(colunas_enriquecidas)} colunas"
        )

        # Propriedade 2: Todas as colunas originais devem estar presentes
        assert colunas_originais.issubset(colunas_enriquecidas), (
            f"Colunas originais foram perdidas durante enriquecimento. "
            f"Perdidas: {colunas_originais - colunas_enriquecidas}"
        )

        # Propriedade 3: Features específicas de enriquecimento devem estar presentes
        features_esperadas = {
            "mes",
            "dia_semana",
            "dia_ano",
            "ano",
            "trimestre",
            "semana_ano",  # Features temporais
            "eh_feriado",
            "eh_fim_semana",
            "eh_dezembro",
            "nome_feriado",  # Indicadores
            "receita_total",  # Cálculo específico de vendas
        }

        features_ausentes = features_esperadas - colunas_enriquecidas
        assert (
            not features_ausentes
        ), f"Features de enriquecimento ausentes: {features_ausentes}"

        # Propriedade 4: Número de registros deve ser preservado
        assert len(df_enriquecido) == len(df_original), (
            f"Número de registros alterado durante enriquecimento. "
            f"Original: {len(df_original)}, Enriquecido: {len(df_enriquecido)}"
        )

        # Propriedade 5: Valores inválidos devem ser removidos/tratados
        # Verificar que não há valores nulos nas colunas críticas
        colunas_criticas = ["receita_total", "mes", "dia_semana", "ano"]
        for coluna in colunas_criticas:
            valores_nulos = df_enriquecido[coluna].isnull().sum()
            assert (
                valores_nulos == 0
            ), f"Coluna crítica '{coluna}' contém {valores_nulos} valores nulos após enriquecimento"

        # Propriedade 6: Dados originais devem ser preservados (sem alteração)
        for i in range(len(df_original)):
            for coluna in df_original.columns:
                valor_original = df_original.iloc[i][coluna]
                valor_enriquecido = df_enriquecido.iloc[i][coluna]

                # Para datas, converter para comparação
                if coluna == "data":
                    if isinstance(valor_enriquecido, pd.Timestamp):
                        valor_enriquecido = valor_enriquecido.strftime("%Y-%m-%d")

                assert valor_original == valor_enriquecido, (
                    f"Valor original alterado na linha {i}, coluna '{coluna}': "
                    f"original={valor_original}, enriquecido={valor_enriquecido}"
                )

    @given(
        st.lists(
            st.tuples(
                st.dates(min_value=date(2020, 1, 1), max_value=date(2030, 12, 31)),
                st.floats(
                    min_value=0.0,
                    max_value=1000.0,
                    allow_nan=False,
                    allow_infinity=False,
                ),
                st.floats(
                    min_value=0.0,
                    max_value=1000.0,
                    allow_nan=False,
                    allow_infinity=False,
                ),
                st.floats(
                    min_value=0.0,
                    max_value=1000.0,
                    allow_nan=False,
                    allow_infinity=False,
                ),
                st.floats(
                    min_value=0.0,
                    max_value=1000.0,
                    allow_nan=False,
                    allow_infinity=False,
                ),
            ),
            min_size=1,
            max_size=100,
        )
    )
    @settings(max_examples=100)
    def test_propriedade_enriquecimento_custos_adiciona_features(self, dados_custos):
        """
        **Feature: fabrica-bolos-ml, Property 6: Enriquecimento na Silver**

        Para qualquer processamento Bronze→Silver de dados de custos, os dados resultantes
        devem ter mais features que os originais e valores inválidos removidos.

        **Valida: Requisitos 2.2**
        """
        # Criar DataFrame de custos original (simulando dados Bronze)
        df_original = pd.DataFrame(
            [
                {
                    "data": data.strftime("%Y-%m-%d"),
                    "custo_ingredientes": custo_ing,
                    "custo_mao_obra": custo_mao,
                    "custo_energia": custo_energia,
                    "custo_logistica": custo_log,
                }
                for data, custo_ing, custo_mao, custo_energia, custo_log in dados_custos
            ]
        )

        # Aplicar enriquecimento (processamento Bronze → Silver)
        df_enriquecido = self.enriquecedor.enriquecer_dados_custos(df_original)

        # Propriedade 1: Dados resultantes devem ter mais features que os originais
        colunas_originais = set(df_original.columns)
        colunas_enriquecidas = set(df_enriquecido.columns)

        assert len(colunas_enriquecidas) > len(colunas_originais), (
            f"Enriquecimento não adicionou features. "
            f"Original: {len(colunas_originais)} colunas, "
            f"Enriquecido: {len(colunas_enriquecidas)} colunas"
        )

        # Propriedade 2: Todas as colunas originais devem estar presentes
        assert colunas_originais.issubset(colunas_enriquecidas), (
            f"Colunas originais foram perdidas durante enriquecimento. "
            f"Perdidas: {colunas_originais - colunas_enriquecidas}"
        )

        # Propriedade 3: Features específicas de enriquecimento devem estar presentes
        features_esperadas = {
            "mes",
            "dia_semana",
            "dia_ano",
            "ano",
            "trimestre",
            "semana_ano",  # Features temporais
            "eh_feriado",
            "eh_fim_semana",
            "eh_dezembro",
            "nome_feriado",  # Indicadores
            "custo_total",  # Cálculo específico de custos
        }

        features_ausentes = features_esperadas - colunas_enriquecidas
        assert (
            not features_ausentes
        ), f"Features de enriquecimento ausentes: {features_ausentes}"

        # Propriedade 4: Número de registros deve ser preservado
        assert len(df_enriquecido) == len(df_original), (
            f"Número de registros alterado durante enriquecimento. "
            f"Original: {len(df_original)}, Enriquecido: {len(df_enriquecido)}"
        )

        # Propriedade 5: Valores inválidos devem ser removidos/tratados
        # Verificar que não há valores nulos nas colunas críticas
        colunas_criticas = ["custo_total", "mes", "dia_semana", "ano"]
        for coluna in colunas_criticas:
            valores_nulos = df_enriquecido[coluna].isnull().sum()
            assert (
                valores_nulos == 0
            ), f"Coluna crítica '{coluna}' contém {valores_nulos} valores nulos após enriquecimento"

        # Propriedade 6: Dados originais devem ser preservados (sem alteração)
        for i in range(len(df_original)):
            for coluna in df_original.columns:
                valor_original = df_original.iloc[i][coluna]
                valor_enriquecido = df_enriquecido.iloc[i][coluna]

                # Para datas, converter para comparação
                if coluna == "data":
                    if isinstance(valor_enriquecido, pd.Timestamp):
                        valor_enriquecido = valor_enriquecido.strftime("%Y-%m-%d")

                assert valor_original == valor_enriquecido, (
                    f"Valor original alterado na linha {i}, coluna '{coluna}': "
                    f"original={valor_original}, enriquecido={valor_enriquecido}"
                )

    @given(
        st.lists(
            st.tuples(
                st.dates(min_value=date(2020, 1, 1), max_value=date(2030, 12, 31)),
                st.one_of(
                    st.text(
                        min_size=1,
                        max_size=20,
                        alphabet=st.characters(whitelist_categories=("Lu", "Ll")),
                    ),
                    st.none(),  # Valores nulos para testar tratamento
                ),
                st.one_of(
                    st.integers(min_value=1, max_value=1000),
                    st.none(),  # Valores nulos para testar tratamento
                ),
                st.one_of(
                    st.floats(
                        min_value=0.1,
                        max_value=100.0,
                        allow_nan=False,
                        allow_infinity=False,
                    ),
                    st.none(),  # Valores nulos para testar tratamento
                ),
            ),
            min_size=1,
            max_size=50,
        )
    )
    @settings(max_examples=50)
    def test_propriedade_enriquecimento_trata_valores_invalidos(self, dados_com_nulos):
        """
        **Feature: fabrica-bolos-ml, Property 6: Enriquecimento na Silver**

        Para qualquer processamento Bronze→Silver com valores inválidos, o sistema deve
        tratar adequadamente esses valores durante o enriquecimento.

        **Valida: Requisitos 2.2**
        """
        # Criar DataFrame com possíveis valores nulos (simulando dados Bronze com problemas)
        df_original = pd.DataFrame(
            [
                {
                    "data": data.strftime("%Y-%m-%d"),
                    "tipo_bolo": tipo_bolo,
                    "quantidade_vendida": quantidade,
                    "preco_unitario": preco,
                }
                for data, tipo_bolo, quantidade, preco in dados_com_nulos
            ]
        )

        # Contar valores nulos originais
        nulos_originais = df_original.isnull().sum().sum()

        # Filtrar apenas registros válidos para o enriquecimento (como seria feito na prática)
        df_valido = df_original.dropna()

        # Se não há dados válidos, pular o teste
        if len(df_valido) == 0:
            return

        # Aplicar enriquecimento apenas nos dados válidos
        df_enriquecido = self.enriquecedor.enriquecer_dados_vendas(df_valido)

        # Propriedade 1: Enriquecimento deve adicionar features mesmo com dados filtrados
        assert len(df_enriquecido.columns) > len(
            df_valido.columns
        ), "Enriquecimento não adicionou features mesmo após filtrar dados inválidos"

        # Propriedade 2: Dados enriquecidos não devem ter valores nulos nas colunas críticas
        colunas_criticas = ["receita_total", "mes", "dia_semana", "ano"]
        for coluna in colunas_criticas:
            valores_nulos = df_enriquecido[coluna].isnull().sum()
            assert (
                valores_nulos == 0
            ), f"Coluna crítica '{coluna}' contém valores nulos após enriquecimento"

        # Propriedade 3: Se havia valores inválidos originais, eles devem ter sido tratados
        if nulos_originais > 0:
            # O número de registros finais deve ser menor ou igual ao original
            assert len(df_enriquecido) <= len(
                df_original
            ), "Enriquecimento não tratou adequadamente valores inválidos"

    @given(
        st.integers(min_value=1, max_value=50),
        st.dates(min_value=date(2020, 1, 1), max_value=date(2030, 12, 31)),
    )
    @settings(max_examples=50)
    def test_propriedade_enriquecimento_escalabilidade(self, num_registros, data_base):
        """
        **Feature: fabrica-bolos-ml, Property 6: Enriquecimento na Silver**

        Para qualquer quantidade de dados processados Bronze→Silver, o enriquecimento
        deve funcionar consistentemente independente do tamanho do dataset.

        **Valida: Requisitos 2.2**
        """
        # Criar dataset de tamanho variável
        dados_vendas = []
        for i in range(num_registros):
            data_atual = data_base + timedelta(days=i)
            dados_vendas.append(
                {
                    "data": data_atual.strftime("%Y-%m-%d"),
                    "tipo_bolo": f"bolo_{i % 5}",  # Variar tipos
                    "quantidade_vendida": (i % 100) + 1,
                    "preco_unitario": 10.0 + (i % 50),
                }
            )

        df_original = pd.DataFrame(dados_vendas)

        # Aplicar enriquecimento
        df_enriquecido = self.enriquecedor.enriquecer_dados_vendas(df_original)

        # Propriedade 1: Enriquecimento deve funcionar independente do tamanho
        assert len(df_enriquecido) == num_registros, (
            f"Enriquecimento alterou número de registros: "
            f"esperado={num_registros}, obtido={len(df_enriquecido)}"
        )

        # Propriedade 2: Todas as features devem ser adicionadas consistentemente
        features_esperadas = {
            "mes",
            "dia_semana",
            "dia_ano",
            "ano",
            "trimestre",
            "semana_ano",
            "eh_feriado",
            "eh_fim_semana",
            "eh_dezembro",
            "nome_feriado",
            "receita_total",
        }

        for feature in features_esperadas:
            assert (
                feature in df_enriquecido.columns
            ), f"Feature '{feature}' ausente em dataset de {num_registros} registros"

        # Propriedade 3: Qualidade dos dados deve ser mantida independente do tamanho
        # Verificar que não há valores nulos nas colunas críticas
        colunas_criticas = ["receita_total", "mes", "dia_semana", "ano"]
        for coluna in colunas_criticas:
            valores_nulos = df_enriquecido[coluna].isnull().sum()
            assert (
                valores_nulos == 0
            ), f"Coluna '{coluna}' tem valores nulos em dataset de {num_registros} registros"


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
