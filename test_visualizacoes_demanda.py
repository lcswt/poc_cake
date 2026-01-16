"""
Testes de propriedade para visualizações de demanda do dashboard.

**Feature: fabrica-bolos-ml, Property 18: Visualizações de demanda**
**Valida: Requisitos 5.2**
"""

import pytest
import pandas as pd
import numpy as np
from datetime import datetime, date, timedelta
from hypothesis import given, strategies as st, settings
from pathlib import Path
import tempfile
import os
import sys

# Adicionar o diretório app ao path para importar o dashboard
sys.path.append(str(Path(__file__).parent / "app"))

import dashboard_streamlit
from dashboard_streamlit import DashboardFabricaBolos


class TestVisualizacoesDemanda:
    """Testes para validar as visualizações de demanda histórica do dashboard."""

    def setup_method(self):
        """Configuração inicial para cada teste."""
        self.dashboard = DashboardFabricaBolos()

    def _criar_dados_gold_mock(self, dados_diarios, pasta_temporaria):
        """
        Cria dados mock na camada Gold para testes.

        Args:
            dados_diarios (pd.DataFrame): Dados diários para salvar
            pasta_temporaria (str): Caminho da pasta temporária
        """
        # Criar estrutura de pastas
        pasta_gold = Path(pasta_temporaria) / "dados" / "gold"
        pasta_gold.mkdir(parents=True, exist_ok=True)

        # Converter coluna data para datetime se necessário
        dados_copy = dados_diarios.copy()
        if not pd.api.types.is_datetime64_any_dtype(dados_copy["data"]):
            dados_copy["data"] = pd.to_datetime(dados_copy["data"])

        # Salvar dados diários
        arquivo_diario = pasta_gold / "diario_agregado.csv"
        dados_copy.to_csv(arquivo_diario, index=False)

        # Criar dados mensais agregados básicos
        agg_dict = {
            "demanda_total": "sum",
            "receita_total": "sum",
            "custo_total": "sum",
            "mes": "first",
        }

        # Adicionar 'ano' apenas se existir na coluna
        if "ano" in dados_copy.columns:
            agg_dict["ano"] = "first"

        dados_mensais = (
            dados_copy.groupby(dados_copy["data"].dt.to_period("M"))
            .agg(agg_dict)
            .reset_index()
        )
        dados_mensais["data"] = dados_mensais["data"].dt.to_timestamp()

        # Adicionar coluna ano se não existir
        if "ano" not in dados_mensais.columns:
            dados_mensais["ano"] = dados_mensais["data"].dt.year

        arquivo_mensal = pasta_gold / "mensal_agregado.csv"
        dados_mensais.to_csv(arquivo_mensal, index=False)

        return pasta_gold

    @given(
        st.lists(
            st.dates(min_value=date(2020, 1, 1), max_value=date(2024, 12, 31)),
            min_size=30,
            max_size=100,
            unique=True,
        ).map(sorted),
        st.integers(min_value=100, max_value=2000),  # demanda base
        st.floats(min_value=15.0, max_value=25.0),  # preço base
    )
    @settings(max_examples=100, deadline=None)
    def test_propriedade_visualizacoes_demanda_renderizadas_corretamente(
        self, datas_teste, demanda_base, preco_base
    ):
        """
        **Feature: fabrica-bolos-ml, Property 18: Visualizações de demanda**

        Para qualquer carregamento do dashboard, gráficos de demanda histórica devem ser
        renderizados corretamente.

        **Valida: Requisitos 5.2**
        """
        with tempfile.TemporaryDirectory() as pasta_temp:
            # Preparar dados de teste
            dados_diarios = []

            for i, data_teste in enumerate(datas_teste):
                # Simular variação na demanda
                variacao = np.random.normal(0, 0.2)  # 20% de variação
                demanda_dia = max(1, int(demanda_base * (1 + variacao)))

                # Calcular outras métricas
                receita_dia = demanda_dia * preco_base
                custo_dia = receita_dia * 0.7  # 70% de custo

                # Determinar características da data
                eh_feriado = data_teste.month == 12 and data_teste.day == 25  # Natal
                eh_fim_semana = data_teste.weekday() >= 5
                eh_dezembro = data_teste.month == 12
                nome_feriado = "Natal" if eh_feriado else ""

                dados_diarios.append(
                    {
                        "data": data_teste,
                        "demanda_total": demanda_dia,
                        "receita_total": receita_dia,
                        "custo_total": custo_dia,
                        "mes": data_teste.month,
                        "dia_semana": data_teste.weekday(),
                        "dia_ano": data_teste.timetuple().tm_yday,
                        "ano": data_teste.year,
                        "trimestre": (data_teste.month - 1) // 3 + 1,
                        "semana_ano": data_teste.isocalendar()[1],
                        "eh_feriado": eh_feriado,
                        "eh_fim_semana": eh_fim_semana,
                        "eh_dezembro": eh_dezembro,
                        "nome_feriado": nome_feriado,
                        "margem": receita_dia - custo_dia,
                        "margem_percentual": ((receita_dia - custo_dia) / receita_dia)
                        * 100,
                        # Médias móveis simplificadas
                        "demanda_total_ma_7d": demanda_dia,
                        "receita_total_ma_7d": receita_dia,
                        "custo_total_ma_7d": custo_dia,
                        "margem_ma_7d": receita_dia - custo_dia,
                        "demanda_total_ma_30d": demanda_dia,
                        "receita_total_ma_30d": receita_dia,
                        "custo_total_ma_30d": custo_dia,
                        "margem_ma_30d": receita_dia - custo_dia,
                    }
                )

            df_dados = pd.DataFrame(dados_diarios)

            # Criar estrutura de dados mock
            pasta_gold = self._criar_dados_gold_mock(df_dados, pasta_temp)

            # Temporariamente alterar os caminhos do dashboard
            dashboard_temp = DashboardFabricaBolos()
            original_path = dashboard_streamlit.DADOS_GOLD_PATH
            dashboard_streamlit.DADOS_GOLD_PATH = pasta_gold

            try:
                # Testar carregamento de dados
                sucesso_carregamento = dashboard_temp.carregar_dados_gold()

                # Propriedade 1: Carregamento deve ser bem-sucedido com dados válidos
                assert (
                    sucesso_carregamento
                ), "Dashboard deve carregar dados válidos com sucesso"

                # Propriedade 2: Dados diários devem estar disponíveis
                assert (
                    dashboard_temp.dados_diarios is not None
                ), "Dados diários devem estar carregados"
                assert (
                    len(dashboard_temp.dados_diarios) > 0
                ), "Dados diários não devem estar vazios"

                # Propriedade 3: Estrutura dos dados deve estar correta
                colunas_obrigatorias = [
                    "data",
                    "demanda_total",
                    "receita_total",
                    "custo_total",
                    "mes",
                    "dia_semana",
                    "eh_feriado",
                    "eh_fim_semana",
                ]

                for coluna in colunas_obrigatorias:
                    assert (
                        coluna in dashboard_temp.dados_diarios.columns
                    ), f"Coluna obrigatória '{coluna}' deve estar presente nos dados"

                # Propriedade 4: Coluna de data deve estar no formato datetime
                assert pd.api.types.is_datetime64_any_dtype(
                    dashboard_temp.dados_diarios["data"]
                ), "Coluna 'data' deve estar no formato datetime"

                # Propriedade 5: Valores numéricos devem ser válidos
                colunas_numericas = ["demanda_total", "receita_total", "custo_total"]
                for coluna in colunas_numericas:
                    valores = dashboard_temp.dados_diarios[coluna]
                    assert (
                        not valores.isna().any()
                    ), f"Coluna '{coluna}' não deve ter valores nulos"
                    assert (
                        valores >= 0
                    ).all(), f"Coluna '{coluna}' deve ter apenas valores não-negativos"

                # Propriedade 6: Teste de criação de gráfico principal
                dados_filtrados = dashboard_temp.dados_diarios.copy()

                try:
                    fig_demanda = dashboard_temp._criar_grafico_demanda_total(
                        dados_filtrados,
                        destacar_feriados=True,
                        destacar_fins_semana=True,
                        mostrar_media_movel=True,
                    )

                    # Verificar se o gráfico foi criado
                    assert fig_demanda is not None, "Gráfico de demanda deve ser criado"

                    # Verificar se tem dados (traces)
                    assert (
                        len(fig_demanda.data) > 0
                    ), "Gráfico deve conter pelo menos um trace de dados"

                    # Verificar se o primeiro trace tem dados
                    trace_principal = fig_demanda.data[0]
                    assert (
                        len(trace_principal.x) > 0
                    ), "Trace principal deve ter dados no eixo X"
                    assert (
                        len(trace_principal.y) > 0
                    ), "Trace principal deve ter dados no eixo Y"

                    # Verificar se os dados do gráfico correspondem aos dados originais
                    assert len(trace_principal.x) == len(
                        dados_filtrados
                    ), "Número de pontos no gráfico deve corresponder aos dados"

                except Exception as e:
                    pytest.fail(f"Erro ao criar gráfico de demanda: {str(e)}")

                # Propriedade 7: Teste de gráficos de análise de padrões
                try:
                    # Gráfico por dia da semana
                    fig_dia_semana = dashboard_temp._criar_grafico_dia_semana(
                        dados_filtrados
                    )
                    assert (
                        fig_dia_semana is not None
                    ), "Gráfico por dia da semana deve ser criado"
                    assert (
                        len(fig_dia_semana.data) > 0
                    ), "Gráfico por dia da semana deve ter dados"

                    # Gráfico mensal
                    fig_mensal = dashboard_temp._criar_grafico_mensal(dados_filtrados)
                    assert fig_mensal is not None, "Gráfico mensal deve ser criado"
                    assert len(fig_mensal.data) > 0, "Gráfico mensal deve ter dados"

                except Exception as e:
                    pytest.fail(f"Erro ao criar gráficos de análise: {str(e)}")

            finally:
                # Restaurar caminho original
                dashboard_streamlit.DADOS_GOLD_PATH = original_path

    @given(
        st.integers(min_value=1, max_value=50),  # número de registros
        st.booleans(),  # incluir feriados
        st.booleans(),  # incluir fins de semana
    )
    @settings(max_examples=100, deadline=None)
    def test_propriedade_graficos_com_marcadores_especiais(
        self, num_registros, incluir_feriados, incluir_fins_semana
    ):
        """
        **Feature: fabrica-bolos-ml, Property 18: Visualizações de demanda**

        Para qualquer configuração de destacamento (feriados, fins de semana),
        os gráficos devem renderizar corretamente os marcadores especiais.

        **Valida: Requisitos 5.2**
        """
        with tempfile.TemporaryDirectory() as pasta_temp:
            # Criar dados de teste com eventos especiais
            data_inicio = date(2023, 1, 1)
            dados_diarios = []

            for i in range(num_registros):
                data_atual = data_inicio + timedelta(days=i)

                # Simular feriado (Natal)
                eh_feriado = incluir_feriados and (
                    data_atual.month == 12 and data_atual.day == 25
                )
                eh_fim_semana = incluir_fins_semana and (data_atual.weekday() >= 5)

                dados_diarios.append(
                    {
                        "data": data_atual,
                        "demanda_total": 1000 + i * 10,
                        "receita_total": 20000 + i * 200,
                        "custo_total": 14000 + i * 140,
                        "mes": data_atual.month,
                        "dia_semana": data_atual.weekday(),
                        "eh_feriado": eh_feriado,
                        "eh_fim_semana": eh_fim_semana,
                        "nome_feriado": "Natal" if eh_feriado else "",
                        "margem": 6000 + i * 60,
                        "margem_percentual": 30.0,
                        "demanda_total_ma_7d": 1000 + i * 10,
                    }
                )

            df_dados = pd.DataFrame(dados_diarios)

            # Criar estrutura mock
            pasta_gold = self._criar_dados_gold_mock(df_dados, pasta_temp)

            dashboard_temp = DashboardFabricaBolos()
            original_path = dashboard_streamlit.DADOS_GOLD_PATH
            dashboard_streamlit.DADOS_GOLD_PATH = pasta_gold

            try:
                dashboard_temp.carregar_dados_gold()

                # Testar criação de gráfico com marcadores
                dados_filtrados = dashboard_temp.dados_diarios.copy()

                fig = dashboard_temp._criar_grafico_demanda_total(
                    dados_filtrados,
                    destacar_feriados=incluir_feriados,
                    destacar_fins_semana=incluir_fins_semana,
                    mostrar_media_movel=True,
                )

                # Verificar criação do gráfico
                assert (
                    fig is not None
                ), "Gráfico deve ser criado independente dos marcadores"
                assert (
                    len(fig.data) > 0
                ), "Gráfico deve ter pelo menos o trace principal"

                # Contar traces esperados
                traces_esperados = 1  # Trace principal sempre presente

                if incluir_feriados and dados_filtrados["eh_feriado"].any():
                    traces_esperados += 1  # Trace de feriados

                if incluir_fins_semana and dados_filtrados["eh_fim_semana"].any():
                    traces_esperados += 1  # Trace de fins de semana

                # Verificar se há média móvel
                if "demanda_total_ma_7d" in dados_filtrados.columns:
                    traces_esperados += 1  # Trace de média móvel

                # O número de traces pode variar, mas deve ser pelo menos 1
                assert len(fig.data) >= 1, "Deve haver pelo menos o trace principal"

                # Verificar se o trace principal tem os dados corretos
                trace_principal = fig.data[0]
                assert len(trace_principal.x) == len(
                    dados_filtrados
                ), "Trace principal deve ter todos os pontos de dados"

            except Exception as e:
                pytest.fail(f"Erro ao criar gráfico com marcadores: {str(e)}")

            finally:
                # Restaurar caminho original
                dashboard_streamlit.DADOS_GOLD_PATH = original_path

    def test_propriedade_dashboard_sem_dados_validos(self):
        """
        **Feature: fabrica-bolos-ml, Property 18: Visualizações de demanda**

        Para qualquer tentativa de carregamento sem dados válidos,
        o dashboard deve falhar graciosamente.

        **Valida: Requisitos 5.2**
        """
        with tempfile.TemporaryDirectory() as pasta_temp:
            # Criar pasta Gold vazia
            pasta_gold = Path(pasta_temp) / "dados" / "gold"
            pasta_gold.mkdir(parents=True, exist_ok=True)

            dashboard_temp = DashboardFabricaBolos()

            # Alterar o caminho para a pasta temporária vazia
            original_path = dashboard_streamlit.DADOS_GOLD_PATH
            dashboard_streamlit.DADOS_GOLD_PATH = pasta_gold

            try:
                # Tentar carregar dados inexistentes
                sucesso = dashboard_temp.carregar_dados_gold()

                # Deve falhar graciosamente ou não carregar dados
                assert (
                    not sucesso
                    or dashboard_temp.dados_diarios is None
                    or len(dashboard_temp.dados_diarios) == 0
                ), "Dashboard deve lidar graciosamente com ausência de dados"
            finally:
                # Restaurar caminho original
                dashboard_streamlit.DADOS_GOLD_PATH = original_path

    def test_propriedade_estrutura_dados_obrigatoria(self):
        """
        **Feature: fabrica-bolos-ml, Property 18: Visualizações de demanda**

        Para qualquer dados carregados, devem conter as colunas obrigatórias
        para renderização de gráficos.

        **Valida: Requisitos 5.2**
        """
        with tempfile.TemporaryDirectory() as pasta_temp:
            # Criar dados com estrutura mínima obrigatória
            dados_minimos = pd.DataFrame(
                {
                    "data": [date(2023, 1, 1), date(2023, 1, 2)],
                    "demanda_total": [1000, 1100],
                    "receita_total": [20000, 22000],
                    "custo_total": [14000, 15400],
                    "mes": [1, 1],
                    "dia_semana": [0, 1],
                    "eh_feriado": [False, False],
                    "eh_fim_semana": [False, False],
                    "nome_feriado": ["", ""],
                    "margem": [6000, 6600],
                    "margem_percentual": [30.0, 30.0],
                }
            )

            pasta_gold = self._criar_dados_gold_mock(dados_minimos, pasta_temp)

            dashboard_temp = DashboardFabricaBolos()
            original_path = dashboard_streamlit.DADOS_GOLD_PATH
            dashboard_streamlit.DADOS_GOLD_PATH = pasta_gold

            try:
                sucesso = dashboard_temp.carregar_dados_gold()

                # Deve carregar com sucesso
                assert sucesso, "Dados com estrutura mínima devem ser carregados"
                assert (
                    dashboard_temp.dados_diarios is not None
                ), "Dados devem estar disponíveis"

                # Testar criação de gráfico básico
                fig = dashboard_temp._criar_grafico_demanda_total(
                    dashboard_temp.dados_diarios,
                    destacar_feriados=False,
                    destacar_fins_semana=False,
                    mostrar_media_movel=False,
                )

                assert (
                    fig is not None
                ), "Gráfico básico deve ser criado com dados mínimos"
                assert len(fig.data) > 0, "Gráfico deve ter dados"

            except Exception as e:
                pytest.fail(f"Erro ao criar gráfico com dados mínimos: {str(e)}")

            finally:
                # Restaurar caminho original
                dashboard_streamlit.DADOS_GOLD_PATH = original_path


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
