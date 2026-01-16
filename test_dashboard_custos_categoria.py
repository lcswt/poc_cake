#!/usr/bin/env python3
"""
Teste de propriedade para visualização de custos por categoria no dashboard

**Feature: fabrica-bolos-ml, Property 20: Visualização de custos por categoria**
**Valida: Requisitos 5.4**
"""

import pytest
import pandas as pd
import numpy as np
from hypothesis import given, strategies as st, settings
from datetime import datetime, timedelta
import sys
import os
from pathlib import Path

# Adicionar o diretório raiz ao path para importar módulos
sys.path.append(str(Path(__file__).parent))

from app.dashboard_streamlit import DashboardFabricaBolos


class TestVisualizacaoCustosPorCategoria:
    """Testes de propriedade para visualização de custos por categoria"""

    def setup_method(self):
        """Configuração inicial para cada teste"""
        self.dashboard = DashboardFabricaBolos()
        self.categorias_esperadas = [
            "custo_ingredientes_mensal",
            "custo_mao_obra_mensal",
            "custo_energia_mensal",
            "custo_logistica_mensal",
        ]

    @given(
        num_meses=st.integers(min_value=3, max_value=24),
        custo_ingredientes=st.lists(
            st.floats(min_value=100.0, max_value=10000.0), min_size=3, max_size=24
        ),
        custo_mao_obra=st.lists(
            st.floats(min_value=50.0, max_value=8000.0), min_size=3, max_size=24
        ),
        custo_energia=st.lists(
            st.floats(min_value=20.0, max_value=3000.0), min_size=3, max_size=24
        ),
        custo_logistica=st.lists(
            st.floats(min_value=30.0, max_value=5000.0), min_size=3, max_size=24
        ),
    )
    @settings(max_examples=100)
    def test_propriedade_visualizacao_custos_categoria_completa(
        self,
        num_meses,
        custo_ingredientes,
        custo_mao_obra,
        custo_energia,
        custo_logistica,
    ):
        """
        **Feature: fabrica-bolos-ml, Property 20: Visualização de custos por categoria**

        Para qualquer análise de custos, gráficos devem mostrar breakdown por todas as
        categorias de custo (ingredientes, mão de obra, energia, logística).
        """
        # Ajustar listas para ter o mesmo tamanho
        tamanho = min(
            num_meses,
            len(custo_ingredientes),
            len(custo_mao_obra),
            len(custo_energia),
            len(custo_logistica),
        )

        # Gerar datas mensais
        data_inicio = datetime(2020, 1, 1)
        datas = [data_inicio + timedelta(days=30 * i) for i in range(tamanho)]

        # Criar DataFrame de custos mensais
        custos_mensais = pd.DataFrame(
            {
                "data": datas,
                "custo_ingredientes_mensal": custo_ingredientes[:tamanho],
                "custo_mao_obra_mensal": custo_mao_obra[:tamanho],
                "custo_energia_mensal": custo_energia[:tamanho],
                "custo_logistica_mensal": custo_logistica[:tamanho],
            }
        )

        # Calcular custo total e participações percentuais
        custos_mensais["custo_total_mensal"] = (
            custos_mensais["custo_ingredientes_mensal"]
            + custos_mensais["custo_mao_obra_mensal"]
            + custos_mensais["custo_energia_mensal"]
            + custos_mensais["custo_logistica_mensal"]
        )

        # Calcular participações percentuais
        for categoria in ["ingredientes", "mao_obra", "energia", "logistica"]:
            custos_mensais[f"custo_{categoria}_participacao_percentual"] = (
                custos_mensais[f"custo_{categoria}_mensal"]
                / custos_mensais["custo_total_mensal"]
                * 100
            )

        # Testar gráfico de custos por categoria (linhas)
        fig_categoria = self.dashboard._criar_grafico_custos_categoria(
            custos_mensais, None, False
        )

        # Verificar que o gráfico foi criado
        assert (
            fig_categoria is not None
        ), "Gráfico de custos por categoria não foi criado"

        # Verificar que todas as categorias estão presentes no gráfico
        nomes_traces = [trace.name for trace in fig_categoria.data]
        categorias_obrigatorias = [
            "Ingredientes",
            "Mão de Obra",
            "Energia",
            "Logística",
            "Total",
        ]

        for categoria in categorias_obrigatorias:
            assert (
                categoria in nomes_traces
            ), f"Categoria '{categoria}' não encontrada no gráfico"

        # Verificar que cada trace tem dados válidos
        for trace in fig_categoria.data:
            if trace.name in categorias_obrigatorias:
                assert (
                    len(trace.x) == tamanho
                ), f"Trace '{trace.name}' não tem o número correto de pontos"
                assert (
                    len(trace.y) == tamanho
                ), f"Trace '{trace.name}' não tem valores Y corretos"

                # Verificar que todos os valores são não-negativos
                assert all(
                    y >= 0 for y in trace.y
                ), f"Trace '{trace.name}' contém valores negativos"

        # Testar gráfico de pizza
        fig_pizza = self.dashboard._criar_grafico_pizza_custos(custos_mensais)

        # Verificar que o gráfico de pizza foi criado
        assert fig_pizza is not None, "Gráfico de pizza não foi criado"

        # Verificar que o gráfico de pizza tem exatamente 4 fatias (uma para cada categoria)
        assert len(fig_pizza.data) == 1, "Gráfico de pizza deve ter exatamente um trace"
        pizza_trace = fig_pizza.data[0]
        assert (
            len(pizza_trace.labels) == 4
        ), "Gráfico de pizza deve ter exatamente 4 categorias"

        # Verificar que as categorias estão presentes
        categorias_pizza = ["Ingredientes", "Mão de Obra", "Energia", "Logística"]
        for categoria in categorias_pizza:
            assert (
                categoria in pizza_trace.labels
            ), f"Categoria '{categoria}' não encontrada no gráfico de pizza"

        # Verificar que os valores somam o total esperado
        total_pizza = sum(pizza_trace.values)
        total_esperado = custos_mensais["custo_total_mensal"].sum()
        assert (
            abs(total_pizza - total_esperado) < 0.01
        ), "Soma do gráfico de pizza não corresponde ao total esperado"

        # Testar gráfico de barras empilhadas
        fig_barras = self.dashboard._criar_grafico_barras_custos(custos_mensais)

        # Verificar que o gráfico de barras foi criado
        assert fig_barras is not None, "Gráfico de barras empilhadas não foi criado"

        # Verificar que tem exatamente 4 traces (uma para cada categoria)
        assert (
            len(fig_barras.data) == 4
        ), "Gráfico de barras deve ter exatamente 4 traces"

        # Verificar que cada categoria está representada
        nomes_barras = [trace.name for trace in fig_barras.data]
        for categoria in categorias_pizza:
            assert (
                categoria in nomes_barras
            ), f"Categoria '{categoria}' não encontrada no gráfico de barras"

        # Testar gráfico de participação percentual
        fig_participacao = self.dashboard._criar_grafico_participacao_custos(
            custos_mensais
        )

        # Verificar que o gráfico de participação foi criado
        assert fig_participacao is not None, "Gráfico de participação não foi criado"

        # Verificar que tem exatamente 4 traces (uma para cada categoria)
        assert (
            len(fig_participacao.data) == 4
        ), "Gráfico de participação deve ter exatamente 4 traces"

        # Verificar que as participações somam aproximadamente 100% em cada ponto
        for i in range(tamanho):
            soma_participacao = 0
            for trace in fig_participacao.data:
                if i < len(trace.y):
                    soma_participacao += trace.y[i]

            # Permitir pequena tolerância devido a arredondamentos
            assert (
                abs(soma_participacao - 100.0) < 1.0
            ), f"Participações não somam 100% no ponto {i}: {soma_participacao}%"

    @given(
        custos_ingredientes=st.floats(min_value=100.0, max_value=5000.0),
        custos_mao_obra=st.floats(min_value=50.0, max_value=4000.0),
        custos_energia=st.floats(min_value=20.0, max_value=2000.0),
        custos_logistica=st.floats(min_value=30.0, max_value=3000.0),
    )
    @settings(max_examples=100)
    def test_propriedade_breakdown_custos_soma_total(
        self, custos_ingredientes, custos_mao_obra, custos_energia, custos_logistica
    ):
        """
        **Feature: fabrica-bolos-ml, Property 20: Visualização de custos por categoria**

        Para qualquer visualização de custos por categoria, a soma de todas as categorias
        deve corresponder ao custo total exibido.
        """
        # Criar DataFrame com um único mês
        custos_mensais = pd.DataFrame(
            {
                "data": [datetime(2020, 1, 1)],
                "custo_ingredientes_mensal": [custos_ingredientes],
                "custo_mao_obra_mensal": [custos_mao_obra],
                "custo_energia_mensal": [custos_energia],
                "custo_logistica_mensal": [custos_logistica],
            }
        )

        # Calcular custo total
        custo_total_esperado = (
            custos_ingredientes + custos_mao_obra + custos_energia + custos_logistica
        )
        custos_mensais["custo_total_mensal"] = custo_total_esperado

        # Calcular participações percentuais
        for categoria in ["ingredientes", "mao_obra", "energia", "logistica"]:
            custos_mensais[f"custo_{categoria}_participacao_percentual"] = (
                custos_mensais[f"custo_{categoria}_mensal"]
                / custos_mensais["custo_total_mensal"]
                * 100
            )

        # Testar gráfico de custos por categoria
        fig_categoria = self.dashboard._criar_grafico_custos_categoria(
            custos_mensais, None, False
        )

        # Encontrar o trace do total
        trace_total = None
        traces_categorias = []

        for trace in fig_categoria.data:
            if trace.name == "Total":
                trace_total = trace
            elif trace.name in ["Ingredientes", "Mão de Obra", "Energia", "Logística"]:
                traces_categorias.append(trace)

        # Verificar que o trace total existe e tem o valor correto
        assert trace_total is not None, "Trace 'Total' não encontrado no gráfico"
        assert len(trace_total.y) == 1, "Trace total deve ter exatamente um valor"
        assert (
            abs(trace_total.y[0] - custo_total_esperado) < 0.01
        ), f"Valor total no gráfico ({trace_total.y[0]}) não corresponde ao esperado ({custo_total_esperado})"

        # Verificar que a soma das categorias corresponde ao total
        soma_categorias = sum(trace.y[0] for trace in traces_categorias)
        assert (
            abs(soma_categorias - custo_total_esperado) < 0.01
        ), f"Soma das categorias ({soma_categorias}) não corresponde ao total esperado ({custo_total_esperado})"

        # Testar gráfico de pizza
        fig_pizza = self.dashboard._criar_grafico_pizza_custos(custos_mensais)
        pizza_trace = fig_pizza.data[0]

        # Verificar que a soma dos valores da pizza corresponde ao total
        soma_pizza = sum(pizza_trace.values)
        assert (
            abs(soma_pizza - custo_total_esperado) < 0.01
        ), f"Soma do gráfico de pizza ({soma_pizza}) não corresponde ao total esperado ({custo_total_esperado})"

    def test_visualizacao_custos_dados_vazios(self):
        """
        Testa o comportamento da visualização quando não há dados de custos
        """
        # DataFrame vazio
        custos_vazios = pd.DataFrame(
            columns=[
                "data",
                "custo_ingredientes_mensal",
                "custo_mao_obra_mensal",
                "custo_energia_mensal",
                "custo_logistica_mensal",
                "custo_total_mensal",
            ]
        )

        # Testar que os métodos não falham com dados vazios
        fig_categoria = self.dashboard._criar_grafico_custos_categoria(
            custos_vazios, None, False
        )
        assert (
            fig_categoria is not None
        ), "Gráfico deve ser criado mesmo com dados vazios"

        fig_pizza = self.dashboard._criar_grafico_pizza_custos(custos_vazios)
        assert (
            fig_pizza is not None
        ), "Gráfico de pizza deve ser criado mesmo com dados vazios"

        fig_barras = self.dashboard._criar_grafico_barras_custos(custos_vazios)
        assert (
            fig_barras is not None
        ), "Gráfico de barras deve ser criado mesmo com dados vazios"

    def test_visualizacao_custos_categoria_unica(self):
        """
        Testa visualização quando apenas uma categoria tem custos
        """
        # Criar dados onde apenas ingredientes tem custo
        custos_mensais = pd.DataFrame(
            {
                "data": [datetime(2020, 1, 1)],
                "custo_ingredientes_mensal": [1000.0],
                "custo_mao_obra_mensal": [0.0],
                "custo_energia_mensal": [0.0],
                "custo_logistica_mensal": [0.0],
                "custo_total_mensal": [1000.0],
                "custo_ingredientes_participacao_percentual": [100.0],
                "custo_mao_obra_participacao_percentual": [0.0],
                "custo_energia_participacao_percentual": [0.0],
                "custo_logistica_participacao_percentual": [0.0],
            }
        )

        # Testar gráfico de pizza
        fig_pizza = self.dashboard._criar_grafico_pizza_custos(custos_mensais)
        pizza_trace = fig_pizza.data[0]

        # Verificar que todas as categorias estão presentes, mesmo as com valor zero
        assert (
            len(pizza_trace.labels) == 4
        ), "Todas as 4 categorias devem estar presentes"
        assert (
            "Ingredientes" in pizza_trace.labels
        ), "Categoria Ingredientes deve estar presente"

        # Verificar que o valor total está correto
        soma_pizza = sum(pizza_trace.values)
        assert abs(soma_pizza - 1000.0) < 0.01, "Soma deve ser 1000.0"


if __name__ == "__main__":
    # Executar testes
    test_class = TestVisualizacaoCustosPorCategoria()
    test_class.setup_method()

    print(
        "🧪 Executando testes de propriedade para visualização de custos por categoria..."
    )

    try:
        # Teste com dados vazios
        test_class.test_visualizacao_custos_dados_vazios()
        print("✅ Teste com dados vazios: OK")

        # Teste com categoria única
        test_class.test_visualizacao_custos_categoria_unica()
        print("✅ Teste com categoria única: OK")

        print("✅ Todos os testes básicos passaram!")
        print("🔄 Executando testes de propriedade com Hypothesis...")

        # Os testes de propriedade serão executados pelo pytest

    except Exception as e:
        print(f"❌ Erro nos testes: {str(e)}")
        raise
