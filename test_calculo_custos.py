"""
Testes para o módulo de cálculo de custos totais.

Este módulo testa as funcionalidades de:
- Soma de todas as categorias de custo
- Validação de completude das categorias
- Cálculo de margem de lucro
"""

import pytest
import pandas as pd
import numpy as np
from datetime import date, datetime
from hypothesis import given, strategies as st, settings
from scripts.calculo_custos import CalculadorCustos


class TestCalculadorCustos:
    """Testes para a classe CalculadorCustos."""

    def setup_method(self):
        """Configuração inicial para cada teste."""
        self.calculador = CalculadorCustos()

    def test_validar_completude_categorias_dados_validos(self):
        """Testa validação de completude com dados válidos."""
        df = pd.DataFrame(
            {
                "data": ["2019-01-01", "2019-01-02"],
                "custo_ingredientes": [100.0, 150.0],
                "custo_mao_obra": [50.0, 75.0],
                "custo_energia": [20.0, 30.0],
                "custo_logistica": [10.0, 15.0],
            }
        )

        resultado = self.calculador.validar_completude_categorias(df)

        assert resultado["valido"] == True
        assert len(resultado["categorias_faltantes"]) == 0
        assert len(resultado["categorias_com_nulos"]) == 0
        assert len(resultado["categorias_com_negativos"]) == 0
        assert resultado["registros_completos"] == 2

    def test_validar_completude_categorias_faltantes(self):
        """Testa validação com categorias faltantes."""
        df = pd.DataFrame(
            {
                "data": ["2019-01-01", "2019-01-02"],
                "custo_ingredientes": [100.0, 150.0],
                "custo_mao_obra": [50.0, 75.0],
                # Faltam custo_energia e custo_logistica
            }
        )

        resultado = self.calculador.validar_completude_categorias(df)

        assert resultado["valido"] == False
        assert "custo_energia" in resultado["categorias_faltantes"]
        assert "custo_logistica" in resultado["categorias_faltantes"]

    def test_validar_completude_categorias_com_nulos(self):
        """Testa validação com valores nulos."""
        df = pd.DataFrame(
            {
                "data": ["2019-01-01", "2019-01-02"],
                "custo_ingredientes": [100.0, np.nan],
                "custo_mao_obra": [50.0, 75.0],
                "custo_energia": [20.0, 30.0],
                "custo_logistica": [10.0, 15.0],
            }
        )

        resultado = self.calculador.validar_completude_categorias(df)

        assert resultado["valido"] == False
        assert "custo_ingredientes" in resultado["categorias_com_nulos"]
        assert resultado["registros_completos"] == 1

    def test_validar_completude_categorias_com_negativos(self):
        """Testa validação com valores negativos."""
        df = pd.DataFrame(
            {
                "data": ["2019-01-01", "2019-01-02"],
                "custo_ingredientes": [100.0, 150.0],
                "custo_mao_obra": [-50.0, 75.0],  # Valor negativo
                "custo_energia": [20.0, 30.0],
                "custo_logistica": [10.0, 15.0],
            }
        )

        resultado = self.calculador.validar_completude_categorias(df)

        assert resultado["valido"] == False
        assert "custo_mao_obra" in resultado["categorias_com_negativos"]

    def test_calcular_custo_total_dados_validos(self):
        """Testa cálculo de custo total com dados válidos."""
        df = pd.DataFrame(
            {
                "data": ["2019-01-01", "2019-01-02"],
                "custo_ingredientes": [100.0, 150.0],
                "custo_mao_obra": [50.0, 75.0],
                "custo_energia": [20.0, 30.0],
                "custo_logistica": [10.0, 15.0],
            }
        )

        resultado = self.calculador.calcular_custo_total(df)

        assert "custo_total" in resultado.columns
        assert resultado["custo_total"].iloc[0] == 180.0  # 100+50+20+10
        assert resultado["custo_total"].iloc[1] == 270.0  # 150+75+30+15

    def test_calcular_custo_total_dados_invalidos(self):
        """Testa cálculo de custo total com dados inválidos."""
        df = pd.DataFrame(
            {
                "data": ["2019-01-01", "2019-01-02"],
                "custo_ingredientes": [100.0, 150.0],
                "custo_mao_obra": [50.0, 75.0],
                # Faltam categorias
            }
        )

        with pytest.raises(ValueError):
            self.calculador.calcular_custo_total(df)

    def test_calcular_margem_lucro_dados_validos(self):
        """Testa cálculo de margem de lucro com dados válidos."""
        df_vendas = pd.DataFrame(
            {"data": ["2019-01-01", "2019-01-02"], "receita_total": [300.0, 450.0]}
        )

        df_custos = pd.DataFrame(
            {
                "data": ["2019-01-01", "2019-01-02"],
                "custo_ingredientes": [100.0, 150.0],
                "custo_mao_obra": [50.0, 75.0],
                "custo_energia": [20.0, 30.0],
                "custo_logistica": [10.0, 15.0],
            }
        )

        resultado = self.calculador.calcular_margem_lucro(df_vendas, df_custos)

        assert "margem" in resultado.columns
        assert "margem_percentual" in resultado.columns
        assert resultado["margem"].iloc[0] == 120.0  # 300 - 180
        assert resultado["margem"].iloc[1] == 180.0  # 450 - 270
        assert (
            abs(resultado["margem_percentual"].iloc[0] - 40.0) < 0.01
        )  # 120/300 * 100
        assert (
            abs(resultado["margem_percentual"].iloc[1] - 40.0) < 0.01
        )  # 180/450 * 100

    def test_calcular_margem_lucro_receita_zero(self):
        """Testa cálculo de margem com receita zero."""
        df_vendas = pd.DataFrame({"data": ["2019-01-01"], "receita_total": [0.0]})

        df_custos = pd.DataFrame(
            {
                "data": ["2019-01-01"],
                "custo_ingredientes": [100.0],
                "custo_mao_obra": [50.0],
                "custo_energia": [20.0],
                "custo_logistica": [10.0],
            }
        )

        resultado = self.calculador.calcular_margem_lucro(df_vendas, df_custos)

        assert resultado["margem"].iloc[0] == -180.0  # 0 - 180
        assert resultado["margem_percentual"].iloc[0] == 0.0  # Tratado como 0

    def test_obter_estatisticas_custos(self):
        """Testa cálculo de estatísticas de custos."""
        df = pd.DataFrame(
            {
                "data": ["2019-01-01", "2019-01-02", "2019-01-03"],
                "custo_ingredientes": [100.0, 150.0, 200.0],
                "custo_mao_obra": [50.0, 75.0, 100.0],
                "custo_energia": [20.0, 30.0, 40.0],
                "custo_logistica": [10.0, 15.0, 20.0],
            }
        )

        estatisticas = self.calculador.obter_estatisticas_custos(df)

        assert "validacao" in estatisticas
        assert "por_categoria" in estatisticas
        assert "custo_total" in estatisticas
        assert "participacao_percentual" in estatisticas

        # Verificar se todas as categorias estão presentes
        for categoria in self.calculador.categorias_custo:
            assert categoria in estatisticas["por_categoria"]
            assert categoria in estatisticas["participacao_percentual"]

        # Verificar se as estatísticas básicas estão presentes
        assert "media" in estatisticas["custo_total"]
        assert "mediana" in estatisticas["custo_total"]
        assert "desvio_padrao" in estatisticas["custo_total"]

        # Verificar se a participação percentual soma aproximadamente 100%
        total_participacao = sum(estatisticas["participacao_percentual"].values())
        assert abs(total_participacao - 100.0) < 0.01

    @given(
        custo_ingredientes=st.lists(
            st.floats(min_value=0.01, max_value=10000.0), min_size=1, max_size=100
        ),
        custo_mao_obra=st.lists(
            st.floats(min_value=0.01, max_value=10000.0), min_size=1, max_size=100
        ),
        custo_energia=st.lists(
            st.floats(min_value=0.01, max_value=10000.0), min_size=1, max_size=100
        ),
        custo_logistica=st.lists(
            st.floats(min_value=0.01, max_value=10000.0), min_size=1, max_size=100
        ),
    )
    def test_soma_completa_custos_propriedade(
        self, custo_ingredientes, custo_mao_obra, custo_energia, custo_logistica
    ):
        """
        Testa a propriedade de que o custo total deve incluir todas as quatro categorias.

        **Feature: fabrica-bolos-ml, Property 14: Soma completa de custos**
        **Valida: Requisitos 4.1**
        """
        # Garantir que todas as listas tenham o mesmo tamanho
        tamanho = min(
            len(custo_ingredientes),
            len(custo_mao_obra),
            len(custo_energia),
            len(custo_logistica),
        )

        # Truncar todas as listas para o mesmo tamanho
        custo_ingredientes = custo_ingredientes[:tamanho]
        custo_mao_obra = custo_mao_obra[:tamanho]
        custo_energia = custo_energia[:tamanho]
        custo_logistica = custo_logistica[:tamanho]

        # Gerar datas para os registros
        datas = [f"2019-01-{i+1:02d}" for i in range(tamanho)]
        if tamanho > 31:
            # Para listas maiores, usar diferentes meses
            datas = []
            for i in range(tamanho):
                mes = (i // 31) + 1
                dia = (i % 31) + 1
                if mes > 12:
                    mes = 12
                    dia = min(dia, 31)
                datas.append(f"2019-{mes:02d}-{dia:02d}")

        # Criar DataFrame com dados de teste
        df = pd.DataFrame(
            {
                "data": datas,
                "custo_ingredientes": custo_ingredientes,
                "custo_mao_obra": custo_mao_obra,
                "custo_energia": custo_energia,
                "custo_logistica": custo_logistica,
            }
        )

        # Calcular custo total
        resultado = self.calculador.calcular_custo_total(df)

        # Verificar se o custo total é a soma exata de todas as categorias
        for i in range(len(resultado)):
            soma_manual = (
                resultado["custo_ingredientes"].iloc[i]
                + resultado["custo_mao_obra"].iloc[i]
                + resultado["custo_energia"].iloc[i]
                + resultado["custo_logistica"].iloc[i]
            )

            # Usar tolerância pequena para comparação de floats
            assert abs(resultado["custo_total"].iloc[i] - soma_manual) < 0.01, (
                f"Custo total incorreto no registro {i}: "
                f"calculado={resultado['custo_total'].iloc[i]}, "
                f"esperado={soma_manual}"
            )

        # Verificar se todas as categorias estão sendo consideradas
        validacao = self.calculador.validar_completude_categorias(resultado)
        assert (
            validacao["valido"] == True
        ), f"Validação de completude falhou: {validacao}"
        assert (
            len(validacao["categorias_faltantes"]) == 0
        ), f"Categorias faltantes detectadas: {validacao['categorias_faltantes']}"

    @given(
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
            min_size=30,  # Pelo menos um mês de dados
            max_size=200,
        )
    )
    @settings(max_examples=100)
    def test_propriedade_agregacao_mensal_correta(self, dados_custos):
        """
        **Feature: fabrica-bolos-ml, Property 15: Agregação mensal correta**

        Para qualquer mês, a soma dos custos diários deve corresponder ao custo mensal agregado.

        **Valida: Requisitos 4.2**
        """
        # Criar DataFrame com dados de custos diários
        df_custos = pd.DataFrame(
            [
                {
                    "data": data,
                    "custo_ingredientes": custo_ing,
                    "custo_mao_obra": custo_mao,
                    "custo_energia": custo_energia,
                    "custo_logistica": custo_log,
                }
                for data, custo_ing, custo_mao, custo_energia, custo_log in dados_custos
            ]
        )

        # Converter coluna de data para datetime
        df_custos["data"] = pd.to_datetime(df_custos["data"])

        # Calcular custo total nos dados diários
        df_custos = self.calculador.calcular_custo_total(df_custos)

        # Executar agregação mensal
        custos_mensais = self.calculador.agregar_custos_mensais(df_custos)

        # Verificar que a agregação mensal preserva os totais
        # 1. Verificar soma total de cada categoria de custo
        for categoria in self.calculador.categorias_custo:
            custo_diario_total = df_custos[categoria].sum()
            custo_mensal_total = custos_mensais[f"{categoria}_mensal"].sum()

            assert abs(custo_diario_total - custo_mensal_total) < 0.01, (
                f"Soma de {categoria} não preservada na agregação mensal: "
                f"diário={custo_diario_total}, mensal={custo_mensal_total}"
            )

        # 2. Verificar soma total de custos
        custo_total_diario = df_custos["custo_total"].sum()
        custo_total_mensal = custos_mensais["custo_total_mensal"].sum()

        assert abs(custo_total_diario - custo_total_mensal) < 0.01, (
            f"Soma de custo total não preservada na agregação mensal: "
            f"diário={custo_total_diario}, mensal={custo_total_mensal}"
        )

        # 3. Verificar que cada mês individual preserva os totais
        for _, mes_row in custos_mensais.iterrows():
            # Filtrar dados diários para este mês específico
            inicio_mes = mes_row["data"]
            fim_mes = mes_row["data"] + pd.DateOffset(months=1) - pd.DateOffset(days=1)

            dados_mes = df_custos[
                (df_custos["data"] >= inicio_mes) & (df_custos["data"] <= fim_mes)
            ]

            if len(dados_mes) > 0:
                # Verificar cada categoria de custo para este mês
                for categoria in self.calculador.categorias_custo:
                    soma_diaria_mes = dados_mes[categoria].sum()
                    soma_mensal_reportada = mes_row[f"{categoria}_mensal"]

                    assert abs(soma_diaria_mes - soma_mensal_reportada) < 0.01, (
                        f"Soma mensal incorreta para {categoria} no mês {inicio_mes}: "
                        f"soma_diária={soma_diaria_mes}, reportada={soma_mensal_reportada}"
                    )

                # Verificar custo total para este mês
                soma_total_diaria_mes = dados_mes["custo_total"].sum()
                soma_total_mensal_reportada = mes_row["custo_total_mensal"]

                assert (
                    abs(soma_total_diaria_mes - soma_total_mensal_reportada) < 0.01
                ), (
                    f"Soma total mensal incorreta no mês {inicio_mes}: "
                    f"soma_diária={soma_total_diaria_mes}, reportada={soma_total_mensal_reportada}"
                )

                # Verificar que a média diária está correta
                media_diaria_calculada = dados_mes["custo_total"].mean()
                media_diaria_reportada = mes_row["custo_medio_diario"]

                assert abs(media_diaria_calculada - media_diaria_reportada) < 0.01, (
                    f"Média diária incorreta no mês {inicio_mes}: "
                    f"calculada={media_diaria_calculada}, reportada={media_diaria_reportada}"
                )

                # Verificar que o número de dias está correto
                dias_calculados = len(dados_mes)
                dias_reportados = mes_row["dias_no_mes"]

                assert dias_calculados == dias_reportados, (
                    f"Número de dias incorreto no mês {inicio_mes}: "
                    f"calculado={dias_calculados}, reportado={dias_reportados}"
                )


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
