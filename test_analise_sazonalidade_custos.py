"""
Testes para análise de sazonalidade nos custos.

Este módulo testa as funcionalidades implementadas na tarefa 7.7:
- Detecção de padrões sazonais em custos
- Identificação de períodos de alto custo
- Comparação com médias históricas
"""

import pytest
import pandas as pd
import numpy as np
from datetime import datetime, date
from hypothesis import given, strategies as st, settings
from scripts.calculo_custos import CalculadorCustos


class TestAnaliseSazonalidadeCustos:
    """Testes para análise de sazonalidade nos custos."""

    def setup_method(self):
        """Configuração inicial para cada teste."""
        self.calculador = CalculadorCustos()

        # Criar dados de teste com padrão sazonal
        dates = pd.date_range(start="2019-01-01", end="2023-12-01", freq="MS")

        # Simular custos com sazonalidade (dezembro mais alto)
        custos_base = 75000
        custos_mensais = []

        for date in dates:
            if date.month == 12:  # Dezembro - custos altos
                custo = custos_base * 1.8  # 80% mais alto
            elif date.month in [10, 11]:  # Outubro/Novembro - custos médio-altos
                custo = custos_base * 1.1  # 10% mais alto
            elif date.month in [1, 2]:  # Janeiro/Fevereiro - custos baixos
                custo = custos_base * 0.8  # 20% mais baixo
            else:
                custo = custos_base

            # Adicionar variação aleatória
            custo += np.random.normal(0, custos_base * 0.05)
            custos_mensais.append(custo)

        self.df_custos_mensais = pd.DataFrame(
            {
                "data": dates,
                "custo_total_mensal": custos_mensais,
                "mes": dates.month,
                "ano": dates.year,
                "trimestre": dates.quarter,
            }
        )

    def test_analisar_sazonalidade_custos_estrutura_basica(self):
        """Testa se a análise de sazonalidade retorna a estrutura esperada."""
        resultado = self.calculador.analisar_sazonalidade_custos(self.df_custos_mensais)

        # Verificar estrutura principal
        assert "periodo_analise" in resultado
        assert "padroes_mensais" in resultado
        assert "padroes_trimestrais" in resultado
        assert "padroes_anuais" in resultado
        assert "deteccao_sazonalidade" in resultado

        # Verificar período de análise
        assert resultado["periodo_analise"]["total_meses"] == len(
            self.df_custos_mensais
        )
        assert resultado["periodo_analise"]["anos_completos"] == 5

        # Verificar padrões mensais (deve ter 12 meses)
        assert len(resultado["padroes_mensais"]) == 12

        # Verificar padrões trimestrais (deve ter 4 trimestres)
        assert len(resultado["padroes_trimestrais"]) == 4

    def test_deteccao_sazonalidade_dezembro_alto_custo(self):
        """Testa se dezembro é detectado como período de alto custo."""
        resultado = self.calculador.analisar_sazonalidade_custos(self.df_custos_mensais)

        # Dezembro deve ser identificado como período de alto custo
        dezembro = resultado["padroes_mensais"]["mes_12"]
        assert dezembro["nome_mes"] == "Dezembro"
        assert dezembro["eh_periodo_alto_custo"] == True
        assert dezembro["variacao_vs_media_geral"] > 50  # Deve estar bem acima da média

        # Janeiro deve ser identificado como período de baixo custo
        janeiro = resultado["padroes_mensais"]["mes_01"]
        assert janeiro["nome_mes"] == "Janeiro"
        assert janeiro["eh_periodo_baixo_custo"] == True
        assert janeiro["variacao_vs_media_geral"] < -10  # Deve estar abaixo da média

    def test_identificar_periodos_alto_custo(self):
        """Testa a identificação de períodos de alto custo."""
        resultado = self.calculador.identificar_periodos_alto_custo(
            self.df_custos_mensais
        )

        # Verificar estrutura do resultado
        assert "criterios_identificacao" in resultado
        assert "estatisticas_gerais" in resultado
        assert "padroes_identificados" in resultado
        assert "periodos_detalhados" in resultado

        # Deve identificar pelo menos alguns períodos de alto custo
        assert resultado["estatisticas_gerais"]["meses_alto_custo"] > 0

        # Dezembro deve aparecer frequentemente nos períodos de alto custo
        if resultado["estatisticas_gerais"]["meses_alto_custo"] > 0:
            meses_frequentes = resultado["padroes_identificados"][
                "meses_mais_frequentes"
            ]
            # Dezembro (mês 12) deve estar entre os mais frequentes
            assert 12 in meses_frequentes

    def test_comparar_com_medias_historicas(self):
        """Testa a comparação com médias históricas."""
        resultado = self.calculador.comparar_com_medias_historicas(
            self.df_custos_mensais
        )

        # Verificar estrutura do resultado
        assert "parametros_analise" in resultado
        assert "periodo_historico" in resultado
        assert "periodo_recente" in resultado
        assert "comparacao_geral" in resultado
        assert "tendencias_identificadas" in resultado

        # Verificar parâmetros
        assert resultado["parametros_analise"]["janela_comparacao_meses"] == 12
        assert resultado["parametros_analise"]["total_meses_disponiveis"] == len(
            self.df_custos_mensais
        )

        # Deve ter dados históricos e recentes
        assert resultado["parametros_analise"]["meses_periodo_historico"] > 0
        assert resultado["parametros_analise"]["meses_periodo_recente"] == 12

    def test_analise_completa_sazonalidade(self):
        """Testa se a análise completa funciona sem erros."""
        # Salvar dados temporários para teste
        caminho_temp = "dados/gold/teste_custos_mensais.csv"
        self.df_custos_mensais.to_csv(caminho_temp, index=False)

        try:
            from scripts.calculo_custos import processar_analise_sazonalidade_custos

            # Executar análise completa
            resultado = processar_analise_sazonalidade_custos(
                caminho_custos_mensais=caminho_temp, salvar_resultado=False
            )

            # Verificar estrutura do resultado completo
            assert "analise_sazonalidade" in resultado
            assert "periodos_alto_custo" in resultado
            assert "comparacao_historica" in resultado
            assert "resumo_executivo" in resultado

            # Verificar resumo executivo
            resumo = resultado["resumo_executivo"]
            assert "periodo_analisado" in resumo
            assert "sazonalidade_detectada" in resumo
            assert "periodos_alto_custo_identificados" in resumo

        finally:
            # Limpar arquivo temporário
            import os

            if os.path.exists(caminho_temp):
                os.remove(caminho_temp)

    def test_dados_insuficientes(self):
        """Testa comportamento com dados insuficientes."""
        # Criar dataset pequeno (menos de 12 meses)
        df_pequeno = self.df_custos_mensais.head(6)

        # Deve funcionar mas com avisos
        resultado = self.calculador.analisar_sazonalidade_custos(df_pequeno)

        # Deve retornar estrutura básica mesmo com poucos dados
        assert "periodo_analise" in resultado
        assert resultado["periodo_analise"]["total_meses"] == 6

        # Não deve ter detecção de sazonalidade robusta
        assert (
            "deteccao_sazonalidade" not in resultado
            or not resultado["deteccao_sazonalidade"]
        )

    def test_validacao_entrada_coluna_inexistente(self):
        """Testa validação de entrada com coluna inexistente."""
        df_sem_data = self.df_custos_mensais.drop("data", axis=1)

        with pytest.raises(ValueError, match="Coluna data não encontrada"):
            self.calculador.analisar_sazonalidade_custos(df_sem_data)

    @given(
        st.lists(
            st.tuples(
                st.integers(min_value=1, max_value=12),  # mês
                st.integers(min_value=2020, max_value=2024),  # ano
                st.floats(min_value=10000.0, max_value=200000.0),  # custo base
                st.floats(min_value=0.5, max_value=3.0),  # multiplicador sazonal
            ),
            min_size=24,  # Pelo menos 2 anos de dados
            max_size=60,  # Máximo 5 anos
        )
    )
    @settings(max_examples=100)
    def test_propriedade_deteccao_sazonalidade_custos(self, dados_custos):
        """
        **Feature: fabrica-bolos-ml, Property 17: Detecção de sazonalidade nos custos**

        Para qualquer análise sazonal, períodos como dezembro devem ser identificados
        como diferentes da média anual quando há variação sazonal significativa.

        **Valida: Requisitos 4.4**
        """
        # Criar DataFrame com dados de custos mensais
        df_custos = []

        for mes, ano, custo_base, multiplicador in dados_custos:
            # Aplicar sazonalidade: dezembro tem custos mais altos
            if mes == 12:
                custo_final = custo_base * max(
                    multiplicador, 1.2
                )  # Pelo menos 20% maior
            elif mes in [10, 11]:  # Outubro/Novembro também mais altos
                custo_final = custo_base * max(
                    multiplicador * 0.9, 1.1
                )  # Pelo menos 10% maior
            elif mes in [1, 2]:  # Janeiro/Fevereiro mais baixos
                custo_final = custo_base * min(
                    multiplicador * 0.8, 0.9
                )  # Pelo menos 10% menor
            else:
                custo_final = custo_base * multiplicador

            # Criar data do primeiro dia do mês
            data = datetime(ano, mes, 1)

            df_custos.append(
                {
                    "data": data,
                    "custo_total_mensal": custo_final,
                    "mes": mes,
                    "ano": ano,
                    "trimestre": (mes - 1) // 3 + 1,
                }
            )

        # Remover duplicatas (mesmo mês/ano) mantendo o primeiro
        df_custos_unique = []
        seen_mes_ano = set()

        for registro in df_custos:
            chave = (registro["mes"], registro["ano"])
            if chave not in seen_mes_ano:
                df_custos_unique.append(registro)
                seen_mes_ano.add(chave)

        # Garantir que temos pelo menos 24 registros únicos
        if len(df_custos_unique) < 24:
            return  # Skip este teste se não temos dados suficientes

        df_custos_mensais = pd.DataFrame(df_custos_unique)
        df_custos_mensais = df_custos_mensais.sort_values(["ano", "mes"])

        # Executar análise de sazonalidade
        resultado = self.calculador.analisar_sazonalidade_custos(df_custos_mensais)

        # Propriedade 1: A análise deve detectar sazonalidade quando há variação significativa
        assert (
            "deteccao_sazonalidade" in resultado
        ), "Análise deve incluir detecção de sazonalidade"

        # Propriedade 2: Dezembro deve ser identificado como diferente da média quando há sazonalidade
        if "padroes_mensais" in resultado and "mes_12" in resultado["padroes_mensais"]:
            dezembro = resultado["padroes_mensais"]["mes_12"]

            # Verificar se dezembro tem dados
            if dezembro["ocorrencias"] > 0:
                # Dezembro deve ter variação significativa vs média geral
                variacao_dezembro = abs(dezembro["variacao_vs_media_geral"])

                # Se temos dados sazonais (dezembro forçadamente mais alto),
                # a variação deve ser detectada
                dados_dezembro = df_custos_mensais[df_custos_mensais["mes"] == 12]
                dados_outros_meses = df_custos_mensais[df_custos_mensais["mes"] != 12]

                if len(dados_dezembro) > 0 and len(dados_outros_meses) > 0:
                    media_dezembro = dados_dezembro["custo_total_mensal"].mean()
                    media_outros = dados_outros_meses["custo_total_mensal"].mean()

                    # Se dezembro é realmente diferente (>15% de diferença)
                    if abs(media_dezembro - media_outros) / media_outros > 0.15:
                        # Então a análise deve detectar essa diferença
                        assert variacao_dezembro > 5, (
                            f"Dezembro deveria ser detectado como diferente da média. "
                            f"Variação detectada: {variacao_dezembro}%, "
                            f"Média dezembro: {media_dezembro}, Média outros: {media_outros}"
                        )

        # Propriedade 3: Padrões mensais devem estar completos
        assert "padroes_mensais" in resultado, "Análise deve incluir padrões mensais"

        # Verificar que todos os meses presentes nos dados estão na análise
        meses_nos_dados = set(df_custos_mensais["mes"].unique())
        meses_na_analise = set()

        for chave in resultado["padroes_mensais"].keys():
            if chave.startswith("mes_"):
                mes_num = int(chave.split("_")[1])
                meses_na_analise.add(mes_num)

        assert meses_nos_dados.issubset(meses_na_analise), (
            f"Todos os meses dos dados devem estar na análise. "
            f"Dados: {meses_nos_dados}, Análise: {meses_na_analise}"
        )

        # Propriedade 4: Padrões trimestrais devem ser consistentes
        assert (
            "padroes_trimestrais" in resultado
        ), "Análise deve incluir padrões trimestrais"

        # Verificar que trimestres presentes nos dados estão na análise
        trimestres_nos_dados = set(df_custos_mensais["trimestre"].unique())
        trimestres_na_analise = set()

        for chave in resultado["padroes_trimestrais"].keys():
            if chave.startswith("trimestre_"):
                trim_num = int(chave.split("_")[1])
                trimestres_na_analise.add(trim_num)

        assert trimestres_nos_dados.issubset(trimestres_na_analise), (
            f"Todos os trimestres dos dados devem estar na análise. "
            f"Dados: {trimestres_nos_dados}, Análise: {trimestres_na_analise}"
        )

        # Propriedade 5: Período de análise deve ser consistente com os dados
        assert "periodo_analise" in resultado, "Análise deve incluir período de análise"

        periodo = resultado["periodo_analise"]
        assert periodo["total_meses"] == len(df_custos_mensais), (
            f"Total de meses deve corresponder aos dados. "
            f"Esperado: {len(df_custos_mensais)}, Obtido: {periodo['total_meses']}"
        )

        # Propriedade 6: Se há dados suficientes, deve haver detecção estatística
        if len(df_custos_mensais) >= 24:
            assert (
                "deteccao_sazonalidade" in resultado
            ), "Com 24+ meses de dados, deve haver detecção estatística de sazonalidade"

            deteccao = resultado["deteccao_sazonalidade"]
            assert (
                "coeficiente_variacao_sazonal" in deteccao
            ), "Deve calcular coeficiente de variação sazonal"
            assert "eh_sazonal" in deteccao, "Deve determinar se há sazonalidade"
            assert (
                "intensidade_sazonalidade" in deteccao
            ), "Deve classificar intensidade da sazonalidade"

            # Coeficiente deve ser um número válido
            coef = deteccao["coeficiente_variacao_sazonal"]
            assert (
                isinstance(coef, (int, float)) and coef >= 0
            ), f"Coeficiente de variação deve ser número não-negativo, obtido: {coef}"

        # Propriedade 7: Valores numéricos devem ser válidos
        for mes_key, mes_data in resultado["padroes_mensais"].items():
            assert isinstance(
                mes_data["custo_medio"], (int, float)
            ), f"Custo médio deve ser numérico para {mes_key}"
            assert (
                mes_data["custo_medio"] > 0
            ), f"Custo médio deve ser positivo para {mes_key}"
            assert isinstance(
                mes_data["variacao_vs_media_geral"], (int, float)
            ), f"Variação vs média deve ser numérica para {mes_key}"
            assert (
                mes_data["ocorrencias"] > 0
            ), f"Deve haver pelo menos uma ocorrência para {mes_key}"


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
