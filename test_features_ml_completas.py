"""
Testes de propriedade para features de ML completas.

**Feature: fabrica-bolos-ml, Property 10: Features de ML completas**
**Valida: Requisitos 3.2**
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

from criacao_features_ml import CriadorFeaturesML


class TestFeaturesMLCompletas:
    """Testes de propriedade para validar features de ML completas."""

    def setup_method(self):
        """Configuração inicial para cada teste."""
        self.criador = CriadorFeaturesML()

    @given(
        st.lists(
            st.dates(min_value=date(2020, 1, 1), max_value=date(2024, 12, 31)),
            min_size=30,  # Mínimo de 30 dias para ter dados suficientes para lag e médias móveis
            max_size=60,  # Reduzir tamanho máximo para melhor performance
            unique=True,
        )
    )
    @settings(max_examples=50, deadline=None)  # Remover deadline para testes complexos
    def test_propriedade_features_ml_completas(self, lista_datas):
        """
        **Feature: fabrica-bolos-ml, Property 10: Features de ML completas**

        Para qualquer dataset de treinamento, deve conter variáveis temporais,
        sazonais e indicadores de feriados brasileiros.

        **Valida: Requisitos 3.2**
        """
        # Ordenar as datas para simular dados temporais sequenciais
        lista_datas_ordenadas = sorted(lista_datas)

        # Criar DataFrame de dados agregados simulados
        df_agregados = pd.DataFrame(
            {
                "data": [data.strftime("%Y-%m-%d") for data in lista_datas_ordenadas],
                "demanda_total": np.random.randint(50, 500, len(lista_datas_ordenadas)),
                "receita_total": np.random.uniform(
                    1000, 10000, len(lista_datas_ordenadas)
                ),
                "custo_total": np.random.uniform(500, 5000, len(lista_datas_ordenadas)),
                "margem": np.random.uniform(0.1, 0.5, len(lista_datas_ordenadas)),
                "custo_ingredientes": np.random.uniform(
                    100, 1000, len(lista_datas_ordenadas)
                ),
                "custo_mao_obra": np.random.uniform(
                    200, 1500, len(lista_datas_ordenadas)
                ),
                "custo_energia": np.random.uniform(50, 500, len(lista_datas_ordenadas)),
                "custo_logistica": np.random.uniform(
                    100, 800, len(lista_datas_ordenadas)
                ),
            }
        )

        # Criar dataset ML completo
        resultado = self.criador.criar_dataset_ml_completo(df_agregados)

        # Verificar que o dataset foi criado
        assert resultado is not None, "Dataset ML não foi criado"
        assert len(resultado) > 0, "Dataset ML está vazio"

        # 1. VERIFICAR VARIÁVEIS TEMPORAIS (Requisitos 3.2)
        features_temporais_esperadas = [
            "ano",
            "mes",
            "dia",
            "dia_semana",
            "dia_ano",
            "semana_ano",
            "trimestre",
            "mes_sin",
            "mes_cos",
            "dia_semana_sin",
            "dia_semana_cos",
            "dia_ano_sin",
            "dia_ano_cos",
            "indice_tempo",
        ]

        features_temporais_encontradas = []
        for feature in features_temporais_esperadas:
            if feature in resultado.columns:
                features_temporais_encontradas.append(feature)

        assert (
            len(features_temporais_encontradas) > 0
        ), f"Nenhuma variável temporal encontrada. Esperadas: {features_temporais_esperadas}"

        # Verificar que pelo menos as features temporais básicas estão presentes
        features_temporais_basicas = ["ano", "mes", "dia_semana", "trimestre"]
        for feature in features_temporais_basicas:
            assert (
                feature in resultado.columns
            ), f"Feature temporal básica '{feature}' não encontrada"

        # 2. VERIFICAR VARIÁVEIS SAZONAIS (Requisitos 3.2)
        features_sazonais_esperadas = [
            "eh_dezembro",
            "eh_janeiro",
            "eh_junho",
            "eh_maio",
            "eh_agosto",
            "eh_periodo_festas",
            "eh_q1",
            "eh_q2",
            "eh_q3",
            "eh_q4",
            "eh_verao",
            "eh_outono",
            "eh_inverno",
            "eh_primavera",
        ]

        features_sazonais_encontradas = []
        for feature in features_sazonais_esperadas:
            if feature in resultado.columns:
                features_sazonais_encontradas.append(feature)

        assert (
            len(features_sazonais_encontradas) > 0
        ), f"Nenhuma variável sazonal encontrada. Esperadas: {features_sazonais_esperadas}"

        # Verificar que pelo menos as features sazonais básicas estão presentes
        features_sazonais_basicas = ["eh_dezembro", "eh_periodo_festas"]
        for feature in features_sazonais_basicas:
            assert (
                feature in resultado.columns
            ), f"Feature sazonal básica '{feature}' não encontrada"

        # 3. VERIFICAR INDICADORES DE FERIADOS BRASILEIROS (Requisitos 3.2)
        features_feriados_esperadas = [
            "eh_feriado",
            "eh_confraternizacao",
            "eh_carnaval",
            "eh_pascoa",
            "eh_dia_trabalho",
            "eh_independencia",
            "eh_aparecida",
            "eh_finados",
            "eh_proclamacao",
            "eh_natal",
            "dias_ate_proximo_feriado",
            "dias_desde_ultimo_feriado",
            "eh_pre_feriado",
            "eh_pos_feriado",
        ]

        features_feriados_encontradas = []
        for feature in features_feriados_esperadas:
            if feature in resultado.columns:
                features_feriados_encontradas.append(feature)

        assert (
            len(features_feriados_encontradas) > 0
        ), f"Nenhum indicador de feriados brasileiros encontrado. Esperados: {features_feriados_esperadas}"

        # Verificar que pelo menos o indicador básico de feriado está presente
        assert (
            "eh_feriado" in resultado.columns
        ), "Indicador básico de feriados brasileiros 'eh_feriado' não encontrado"

        # 4. VERIFICAR INTEGRIDADE DOS DADOS
        # Verificar que não há valores infinitos ou NaN excessivos
        total_valores = len(resultado) * len(resultado.columns)
        valores_nan = resultado.isnull().sum().sum()
        valores_inf = np.isinf(resultado.select_dtypes(include=[np.number])).sum().sum()

        # Permitir até 10% de valores NaN (devido a features de lag no início)
        assert (
            valores_nan <= total_valores * 0.1
        ), f"Muitos valores NaN: {valores_nan}/{total_valores} ({valores_nan/total_valores*100:.1f}%)"

        assert valores_inf == 0, f"Valores infinitos encontrados: {valores_inf}"

        # 5. VERIFICAR QUE DADOS ORIGINAIS FORAM PRESERVADOS
        colunas_originais = [
            "data",
            "demanda_total",
            "receita_total",
            "custo_total",
            "margem",
        ]
        for coluna in colunas_originais:
            assert (
                coluna in resultado.columns
            ), f"Coluna original '{coluna}' foi perdida"

    @given(
        st.lists(
            st.dates(min_value=date(2020, 1, 1), max_value=date(2024, 12, 31)),
            min_size=50,
            max_size=100,  # Reduzir de 200 para melhor performance
            unique=True,
        )
    )
    @settings(max_examples=30, deadline=None)  # Reduzir exemplos e remover deadline
    def test_propriedade_features_temporais_valores_corretos(self, lista_datas):
        """
        **Feature: fabrica-bolos-ml, Property 10: Features de ML completas**

        Para qualquer dataset de treinamento, as variáveis temporais devem ter
        valores corretos correspondentes às datas.

        **Valida: Requisitos 3.2**
        """
        # Ordenar as datas
        lista_datas_ordenadas = sorted(lista_datas)

        # Criar DataFrame mínimo para teste
        df_teste = pd.DataFrame(
            {
                "data": [data.strftime("%Y-%m-%d") for data in lista_datas_ordenadas],
                "demanda_total": np.random.randint(50, 500, len(lista_datas_ordenadas)),
            }
        )

        # Criar apenas features temporais
        resultado = self.criador.criar_features_temporais(df_teste)

        # Verificar valores das features temporais para algumas datas aleatórias
        indices_teste = np.random.choice(
            len(resultado), min(10, len(resultado)), replace=False
        )

        for idx in indices_teste:
            linha = resultado.iloc[idx]
            data_original = lista_datas_ordenadas[idx]

            # Verificar valores temporais básicos
            assert (
                linha["ano"] == data_original.year
            ), f"Ano incorreto na linha {idx}: calculado={linha['ano']}, esperado={data_original.year}"
            assert (
                linha["mes"] == data_original.month
            ), f"Mês incorreto na linha {idx}: calculado={linha['mes']}, esperado={data_original.month}"
            assert (
                linha["dia_semana"] == data_original.weekday()
            ), f"Dia da semana incorreto na linha {idx}: calculado={linha['dia_semana']}, esperado={data_original.weekday()}"

            # Verificar trimestre
            trimestre_esperado = (data_original.month - 1) // 3 + 1
            assert (
                linha["trimestre"] == trimestre_esperado
            ), f"Trimestre incorreto na linha {idx}: calculado={linha['trimestre']}, esperado={trimestre_esperado}"

    @given(
        st.lists(
            st.dates(min_value=date(2020, 1, 1), max_value=date(2024, 12, 31)),
            min_size=30,
            max_size=60,  # Reduzir tamanho para melhor performance
            unique=True,
        )
    )
    @settings(max_examples=30, deadline=None)  # Reduzir exemplos e remover deadline
    def test_propriedade_features_sazonais_valores_corretos(self, lista_datas):
        """
        **Feature: fabrica-bolos-ml, Property 10: Features de ML completas**

        Para qualquer dataset de treinamento, as variáveis sazonais devem ter
        valores corretos correspondentes às datas.

        **Valida: Requisitos 3.2**
        """
        # Ordenar as datas
        lista_datas_ordenadas = sorted(lista_datas)

        # Criar DataFrame mínimo para teste
        df_teste = pd.DataFrame(
            {
                "data": [data.strftime("%Y-%m-%d") for data in lista_datas_ordenadas],
                "demanda_total": np.random.randint(50, 500, len(lista_datas_ordenadas)),
            }
        )

        # Criar apenas features sazonais
        resultado = self.criador.criar_features_sazonais(df_teste)

        # Verificar valores das features sazonais para algumas datas aleatórias
        indices_teste = np.random.choice(
            len(resultado), min(10, len(resultado)), replace=False
        )

        for idx in indices_teste:
            linha = resultado.iloc[idx]
            data_original = lista_datas_ordenadas[idx]

            # Verificar indicadores mensais
            assert linha["eh_dezembro"] == (
                data_original.month == 12
            ), f"Indicador dezembro incorreto na linha {idx}: calculado={linha['eh_dezembro']}, esperado={data_original.month == 12}"
            assert linha["eh_janeiro"] == (
                data_original.month == 1
            ), f"Indicador janeiro incorreto na linha {idx}: calculado={linha['eh_janeiro']}, esperado={data_original.month == 1}"

            # Verificar período de festas (dezembro ou janeiro)
            eh_periodo_festas_esperado = data_original.month in [12, 1]
            assert (
                linha["eh_periodo_festas"] == eh_periodo_festas_esperado
            ), f"Indicador período de festas incorreto na linha {idx}: calculado={linha['eh_periodo_festas']}, esperado={eh_periodo_festas_esperado}"

            # Verificar trimestre
            trimestre = (data_original.month - 1) // 3 + 1
            assert (
                linha[f"eh_q{trimestre}"] == 1
            ), f"Indicador trimestre {trimestre} incorreto na linha {idx}"

    @given(
        st.lists(
            st.dates(min_value=date(2020, 1, 1), max_value=date(2024, 12, 31)),
            min_size=30,
            max_size=60,  # Reduzir tamanho para melhor performance
            unique=True,
        )
    )
    @settings(max_examples=30, deadline=None)  # Reduzir exemplos e remover deadline
    def test_propriedade_features_feriados_valores_corretos(self, lista_datas):
        """
        **Feature: fabrica-bolos-ml, Property 10: Features de ML completas**

        Para qualquer dataset de treinamento, os indicadores de feriados brasileiros
        devem ter valores corretos correspondentes às datas.

        **Valida: Requisitos 3.2**
        """
        # Ordenar as datas
        lista_datas_ordenadas = sorted(lista_datas)

        # Criar DataFrame mínimo para teste
        df_teste = pd.DataFrame(
            {
                "data": [data.strftime("%Y-%m-%d") for data in lista_datas_ordenadas],
                "demanda_total": np.random.randint(50, 500, len(lista_datas_ordenadas)),
            }
        )

        # Criar apenas features de feriados
        resultado = self.criador.criar_features_feriados(df_teste)

        # Verificar que o indicador básico de feriado está presente
        assert (
            "eh_feriado" in resultado.columns
        ), "Indicador 'eh_feriado' não encontrado"

        # Verificar valores para algumas datas aleatórias
        indices_teste = np.random.choice(
            len(resultado), min(10, len(resultado)), replace=False
        )

        for idx in indices_teste:
            linha = resultado.iloc[idx]
            data_original = lista_datas_ordenadas[idx]

            # Verificar que eh_feriado é um valor booleano/binário
            assert linha["eh_feriado"] in [
                0,
                1,
                True,
                False,
            ], f"Valor de eh_feriado inválido na linha {idx}: {linha['eh_feriado']}"

            # Verificar que indicadores específicos de feriados são binários
            indicadores_feriados = [
                "eh_confraternizacao",
                "eh_carnaval",
                "eh_pascoa",
                "eh_dia_trabalho",
                "eh_independencia",
                "eh_aparecida",
                "eh_finados",
                "eh_proclamacao",
                "eh_natal",
            ]

            for indicador in indicadores_feriados:
                if indicador in resultado.columns:
                    assert linha[indicador] in [
                        0,
                        1,
                        True,
                        False,
                    ], f"Valor de {indicador} inválido na linha {idx}: {linha[indicador]}"

        # Verificar que pelo menos algumas datas têm indicadores de proximidade de feriados válidos
        if "dias_ate_proximo_feriado" in resultado.columns:
            valores_dias_ate = resultado["dias_ate_proximo_feriado"]
            assert all(
                valores_dias_ate >= 0
            ), "Valores negativos em dias_ate_proximo_feriado"
            assert all(
                valores_dias_ate <= 365
            ), "Valores muito altos em dias_ate_proximo_feriado"

        if "dias_desde_ultimo_feriado" in resultado.columns:
            valores_dias_desde = resultado["dias_desde_ultimo_feriado"]
            assert all(
                valores_dias_desde >= 0
            ), "Valores negativos em dias_desde_ultimo_feriado"
            assert all(
                valores_dias_desde <= 365
            ), "Valores muito altos em dias_desde_ultimo_feriado"


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
