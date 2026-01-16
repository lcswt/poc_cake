"""
Testes para o módulo de estimativa de custos futuros.
"""

import pytest
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import os
import sys
from hypothesis import given, strategies as st, settings

# Adicionar o diretório scripts ao path
sys.path.append("scripts")

from estimativa_custos_futuros import EstimadorCustosFuturos


class TestEstimadorCustosFuturos:
    """Testes para a classe EstimadorCustosFuturos."""

    def setup_method(self):
        """Configuração para cada teste."""
        self.estimador = EstimadorCustosFuturos()

        # Criar dados históricos de teste com correlação positiva entre demanda e custos
        dates = pd.date_range(start="2019-01-01", end="2023-12-31", freq="D")
        np.random.seed(42)

        # Gerar demanda base
        demanda_base = np.random.normal(100, 20, len(dates))

        # Criar custos correlacionados positivamente com a demanda
        # Adicionar ruído para tornar mais realista, mas manter correlação positiva
        noise_factor = 0.3  # 30% de ruído

        custo_ingredientes = demanda_base * 0.3 + np.random.normal(
            0, demanda_base * noise_factor * 0.3
        )
        custo_mao_obra = demanda_base * 0.25 + np.random.normal(
            0, demanda_base * noise_factor * 0.25
        )
        custo_energia = demanda_base * 0.15 + np.random.normal(
            0, demanda_base * noise_factor * 0.15
        )
        custo_logistica = demanda_base * 0.2 + np.random.normal(
            0, demanda_base * noise_factor * 0.2
        )

        # Garantir valores positivos
        custo_ingredientes = np.abs(custo_ingredientes)
        custo_mao_obra = np.abs(custo_mao_obra)
        custo_energia = np.abs(custo_energia)
        custo_logistica = np.abs(custo_logistica)

        custo_total = (
            custo_ingredientes + custo_mao_obra + custo_energia + custo_logistica
        )
        receita_total = demanda_base * 1.5 + np.random.normal(0, demanda_base * 0.2)
        margem = receita_total - custo_total

        self.dados_teste = pd.DataFrame(
            {
                "data": dates,
                "demanda_total": np.abs(demanda_base),  # Garantir valores positivos
                "custo_ingredientes": custo_ingredientes,
                "custo_mao_obra": custo_mao_obra,
                "custo_energia": custo_energia,
                "custo_logistica": custo_logistica,
                "custo_total": custo_total,
                "receita_total": np.abs(receita_total),
                "margem": margem,
                "mes": dates.month,
            }
        )

        # Simular dados históricos
        self.estimador.dados_historicos = self.dados_teste

    def test_analisar_correlacao_demanda_custo(self):
        """Testa a análise de correlação entre demanda e custos."""
        correlacoes = self.estimador.analisar_correlacao_demanda_custo()

        # Verificar estrutura do resultado
        assert "correlacao_pearson" in correlacoes
        assert "correlacao_spearman" in correlacoes
        assert "regressao_linear" in correlacoes
        assert "estatisticas_descritivas" in correlacoes

        # Verificar se todas as categorias foram analisadas
        categorias_esperadas = [
            "custo_ingredientes",
            "custo_mao_obra",
            "custo_energia",
            "custo_logistica",
            "custo_total",
        ]

        for categoria in categorias_esperadas:
            assert categoria in correlacoes["correlacao_pearson"]
            assert "coeficiente" in correlacoes["correlacao_pearson"][categoria]
            assert "p_value" in correlacoes["correlacao_pearson"][categoria]
            assert "significativo" in correlacoes["correlacao_pearson"][categoria]

    def test_projetar_custos_futuros(self):
        """Testa a projeção de custos futuros."""
        # Criar previsões de demanda de teste
        previsoes_demanda = pd.DataFrame(
            {
                "data": pd.date_range(start="2024-01-01", periods=12, freq="MS"),
                "previsao_demanda": np.random.normal(110, 15, 12),
                "mes": range(1, 13),
                "ano": [2024] * 12,
            }
        )

        # Primeiro analisar correlação
        self.estimador.analisar_correlacao_demanda_custo()

        # Projetar custos
        projecoes = self.estimador.projetar_custos_futuros(previsoes_demanda)

        # Verificar estrutura do resultado
        assert "metodo_utilizado" in projecoes
        assert "custos_projetados" in projecoes
        assert "estatisticas_projecao" in projecoes
        assert "validacao_projecao" in projecoes

        # Verificar se custos foram projetados para todas as categorias
        custos_projetados = projecoes["custos_projetados"]
        categorias_esperadas = [
            "custo_ingredientes_projetado",
            "custo_mao_obra_projetado",
            "custo_energia_projetado",
            "custo_logistica_projetado",
            "custo_total_projetado",
        ]

        for categoria in categorias_esperadas:
            assert categoria in custos_projetados.columns
            # Verificar que não há valores negativos
            assert (custos_projetados[categoria] >= 0).all()

    def test_analisar_sensibilidade_custos(self):
        """Testa a análise de sensibilidade de custos."""
        # Criar previsões de demanda de teste
        previsoes_demanda = pd.DataFrame(
            {
                "data": pd.date_range(start="2024-01-01", periods=12, freq="MS"),
                "previsao_demanda": np.random.normal(110, 15, 12),
                "mes": range(1, 13),
                "ano": [2024] * 12,
            }
        )

        # Primeiro analisar correlação
        self.estimador.analisar_correlacao_demanda_custo()

        # Analisar sensibilidade
        cenarios = [-0.1, 0.1, 0.2]
        sensibilidade = self.estimador.analisar_sensibilidade_custos(
            previsoes_demanda, cenarios
        )

        # Verificar estrutura do resultado
        assert "cenarios_analisados" in sensibilidade
        assert "resultados_por_cenario" in sensibilidade
        assert "resumo_sensibilidade" in sensibilidade
        assert "elasticidades_calculadas" in sensibilidade

        # Verificar se todos os cenários foram analisados
        assert len(sensibilidade["resultados_por_cenario"]) == len(cenarios)

        # Verificar se elasticidades foram calculadas
        categorias_esperadas = [
            "custo_ingredientes",
            "custo_mao_obra",
            "custo_energia",
            "custo_logistica",
            "custo_total",
        ]
        for categoria in categorias_esperadas:
            assert categoria in sensibilidade["elasticidades_calculadas"]

    def test_validacao_projecoes_custos(self):
        """Testa a validação das projeções de custos."""
        # Criar dados de custos projetados de teste
        custos_projetados = pd.DataFrame(
            {
                "custo_ingredientes_projetado": np.random.normal(35, 5, 12),
                "custo_mao_obra_projetado": np.random.normal(28, 4, 12),
                "custo_energia_projetado": np.random.normal(18, 3, 12),
                "custo_logistica_projetado": np.random.normal(22, 4, 12),
                "custo_total_projetado": np.random.normal(103, 12, 12),
            }
        )

        # Garantir valores positivos
        for col in custos_projetados.columns:
            custos_projetados[col] = np.abs(custos_projetados[col])

        validacao = self.estimador._validar_projecoes_custos(custos_projetados)

        # Verificar estrutura do resultado
        assert "todos_positivos" in validacao
        assert "sem_valores_nulos" in validacao
        assert "sem_valores_infinitos" in validacao
        assert "valores_razoaveis" in validacao
        assert "validacao_passou" in validacao
        assert "detalhes_validacao" in validacao

        # Com dados válidos, validação deve passar
        assert validacao["todos_positivos"] == True
        assert validacao["sem_valores_nulos"] == True
        assert validacao["sem_valores_infinitos"] == True

    def test_gerar_relatorio_completo(self):
        """Testa a geração do relatório completo."""
        # Criar previsões de demanda de teste
        previsoes_demanda = pd.DataFrame(
            {
                "data": pd.date_range(start="2024-01-01", periods=12, freq="MS"),
                "previsao_demanda": np.random.normal(110, 15, 12),
                "mes": range(1, 13),
                "ano": [2024] * 12,
            }
        )

        relatorio = self.estimador.gerar_relatorio_completo(previsoes_demanda)

        # Verificar estrutura do relatório
        assert "data_geracao" in relatorio
        assert "periodo_previsao" in relatorio
        assert "analise_correlacao" in relatorio
        assert "projecoes_custos" in relatorio
        assert "analise_sensibilidade" in relatorio
        assert "recomendacoes" in relatorio

        # Verificar se recomendações foram geradas
        assert isinstance(relatorio["recomendacoes"], list)
        assert len(relatorio["recomendacoes"]) > 0

    @given(
        st.lists(
            st.floats(
                min_value=50.0, max_value=200.0, allow_nan=False, allow_infinity=False
            ),
            min_size=6,
            max_size=24,
        )
    )
    @settings(max_examples=100, deadline=None)
    def test_propriedade_correlacao_demanda_custo(self, demandas_previstas):
        """
        **Feature: fabrica-bolos-ml, Property 16: Correlação demanda-custo**
        **Valida: Requisitos 4.3**

        Para qualquer estimativa futura, deve haver correlação positiva entre demanda prevista e custos estimados.
        """
        # Criar previsões de demanda com os valores gerados
        num_meses = len(demandas_previstas)
        previsoes_demanda = pd.DataFrame(
            {
                "data": pd.date_range(start="2024-01-01", periods=num_meses, freq="MS"),
                "previsao_demanda": demandas_previstas,
                "mes": [(i % 12) + 1 for i in range(num_meses)],
                "ano": [2024 + (i // 12) for i in range(num_meses)],
            }
        )

        # Analisar correlação e projetar custos
        self.estimador.analisar_correlacao_demanda_custo()
        projecoes = self.estimador.projetar_custos_futuros(previsoes_demanda)

        custos_projetados = projecoes["custos_projetados"]

        # Verificar correlação positiva entre demanda prevista e custos projetados
        for categoria in [
            "custo_ingredientes_projetado",
            "custo_mao_obra_projetado",
            "custo_energia_projetado",
            "custo_logistica_projetado",
            "custo_total_projetado",
        ]:
            if categoria in custos_projetados.columns:
                # Calcular correlação de Pearson
                correlacao = np.corrcoef(
                    previsoes_demanda["previsao_demanda"], custos_projetados[categoria]
                )[0, 1]

                # Verificar se a correlação não é NaN (pode acontecer se todos os valores forem iguais)
                if not np.isnan(correlacao):
                    # Correlação deve ser positiva (maior que 0)
                    assert (
                        correlacao > 0
                    ), f"Correlação negativa encontrada para {categoria}: {correlacao:.4f} com demandas {demandas_previstas}"


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
