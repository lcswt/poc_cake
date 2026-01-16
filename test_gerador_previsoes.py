"""
Testes para o módulo de geração de previsões.
"""

import pytest
import pandas as pd
import numpy as np
from datetime import datetime
from hypothesis import given, strategies as st, settings
from scripts.gerador_previsoes import GeradorPrevisoes


class TestGeradorPrevisoes:
    """Testes para a classe GeradorPrevisoes."""

    def setup_method(self):
        """Configuração inicial para cada teste."""
        self.gerador = GeradorPrevisoes()

    def test_carregar_modelo_mais_recente(self):
        """Testa o carregamento do modelo mais recente."""
        # Deve carregar um modelo sem erro
        caminho_modelo = self.gerador.carregar_modelo_mais_recente()

        assert caminho_modelo is not None
        assert self.gerador.modelo is not None
        assert self.gerador.features_utilizadas is not None
        assert len(self.gerador.features_utilizadas) > 0

    def test_carregar_dados_historicos(self):
        """Testa o carregamento dos dados históricos."""
        self.gerador.carregar_dados_historicos()

        assert self.gerador.dados_historicos is not None
        assert len(self.gerador.dados_historicos) > 0
        assert self.gerador.ultima_data_historica is not None
        assert "data" in self.gerador.dados_historicos.columns
        assert "demanda_total" in self.gerador.dados_historicos.columns

    def test_gerar_previsoes_12_meses_estrutura(self):
        """Testa se as previsões têm a estrutura correta."""
        # Carregar modelo e dados
        self.gerador.carregar_modelo_mais_recente()
        self.gerador.carregar_dados_historicos()

        # Gerar previsões
        resultados = self.gerador.gerar_previsoes_12_meses()

        # Verificar estrutura dos resultados
        assert "previsoes" in resultados
        assert "metadados" in resultados
        assert "validacao" in resultados
        assert "resumo_estatistico" in resultados

        # Verificar DataFrame de previsões
        previsoes_df = resultados["previsoes"]
        assert len(previsoes_df) == 12
        assert "data" in previsoes_df.columns
        assert "previsao_demanda" in previsoes_df.columns
        assert "mes" in previsoes_df.columns
        assert "ano" in previsoes_df.columns

    def test_validacao_previsoes_basica(self):
        """Testa validações básicas das previsões."""
        # Carregar modelo e dados
        self.gerador.carregar_modelo_mais_recente()
        self.gerador.carregar_dados_historicos()

        # Gerar previsões
        resultados = self.gerador.gerar_previsoes_12_meses()

        validacao = resultados["validacao"]
        previsoes_df = resultados["previsoes"]

        # Verificar validações básicas
        assert validacao["num_previsoes"] == 12
        assert validacao["todas_positivas"] == True
        assert validacao["sem_valores_nulos"] == True
        assert validacao["sem_valores_infinitos"] == True
        assert validacao["cobertura_12_meses"] == True
        assert validacao["datas_sequenciais"] == True

        # Verificar que todas as previsões são positivas
        assert (previsoes_df["previsao_demanda"] > 0).all()

    def test_intervalos_confianca(self):
        """Testa se os intervalos de confiança são calculados corretamente."""
        # Carregar modelo e dados
        self.gerador.carregar_modelo_mais_recente()
        self.gerador.carregar_dados_historicos()

        # Gerar previsões com intervalos de confiança
        resultados = self.gerador.gerar_previsoes_12_meses(
            incluir_intervalos_confianca=True
        )

        previsoes_df = resultados["previsoes"]

        # Verificar se colunas de intervalos existem
        assert "limite_inferior_95" in previsoes_df.columns
        assert "limite_superior_95" in previsoes_df.columns
        assert "limite_inferior_80" in previsoes_df.columns
        assert "limite_superior_80" in previsoes_df.columns

        # Verificar se intervalos fazem sentido
        for _, row in previsoes_df.iterrows():
            previsao = row["previsao_demanda"]
            inf_95 = row["limite_inferior_95"]
            sup_95 = row["limite_superior_95"]
            inf_80 = row["limite_inferior_80"]
            sup_80 = row["limite_superior_80"]

            # Intervalos devem estar ordenados corretamente
            assert inf_95 <= inf_80 <= previsao <= sup_80 <= sup_95

            # Limites inferiores não devem ser negativos
            assert inf_95 >= 0
            assert inf_80 >= 0

    def test_sazonalidade_dezembro(self):
        """Testa se dezembro tem demanda maior (sazonalidade)."""
        # Carregar modelo e dados
        self.gerador.carregar_modelo_mais_recente()
        self.gerador.carregar_dados_historicos()

        # Gerar previsões
        resultados = self.gerador.gerar_previsoes_12_meses()

        previsoes_df = resultados["previsoes"]

        # Encontrar previsão de dezembro
        dezembro_df = previsoes_df[previsoes_df["mes"] == 12]
        assert len(dezembro_df) == 1

        demanda_dezembro = dezembro_df["previsao_demanda"].iloc[0]
        demanda_media = previsoes_df["previsao_demanda"].mean()

        # Dezembro deve ter demanda significativamente maior
        assert demanda_dezembro > demanda_media * 1.1  # Pelo menos 10% maior

    def test_resumo_estatistico(self):
        """Testa se o resumo estatístico é calculado corretamente."""
        # Carregar modelo e dados
        self.gerador.carregar_modelo_mais_recente()
        self.gerador.carregar_dados_historicos()

        # Gerar previsões
        resultados = self.gerador.gerar_previsoes_12_meses()

        resumo = resultados["resumo_estatistico"]
        previsoes_df = resultados["previsoes"]

        # Verificar campos obrigatórios
        campos_obrigatorios = [
            "demanda_total_12_meses",
            "demanda_media_mensal",
            "demanda_mediana_mensal",
            "demanda_min_mensal",
            "demanda_max_mensal",
            "desvio_padrao_mensal",
            "coeficiente_variacao",
            "mes_maior_demanda",
            "mes_menor_demanda",
        ]

        for campo in campos_obrigatorios:
            assert campo in resumo

        # Verificar cálculos
        previsoes = previsoes_df["previsao_demanda"]
        assert abs(resumo["demanda_total_12_meses"] - previsoes.sum()) < 0.01
        assert abs(resumo["demanda_media_mensal"] - previsoes.mean()) < 0.01
        assert abs(resumo["demanda_mediana_mensal"] - previsoes.median()) < 0.01
        assert abs(resumo["demanda_min_mensal"] - previsoes.min()) < 0.01
        assert abs(resumo["demanda_max_mensal"] - previsoes.max()) < 0.01

    @given(st.booleans())
    @settings(max_examples=100, deadline=None)
    def test_propriedade_previsoes_12_meses(self, incluir_intervalos_confianca):
        """
        **Feature: fabrica-bolos-ml, Property 12: Previsões de 12 meses**
        **Valida: Requisitos 3.4**

        Para qualquer solicitação de previsão, devem ser gerados exatamente 12 valores mensais futuros.
        """
        # Carregar modelo e dados
        self.gerador.carregar_modelo_mais_recente()
        self.gerador.carregar_dados_historicos()

        # Gerar previsões
        resultados = self.gerador.gerar_previsoes_12_meses(
            incluir_intervalos_confianca=incluir_intervalos_confianca
        )

        # Verificar estrutura básica dos resultados
        assert "previsoes" in resultados, "Resultados devem conter chave 'previsoes'"
        assert "metadados" in resultados, "Resultados devem conter chave 'metadados'"
        assert "validacao" in resultados, "Resultados devem conter chave 'validacao'"
        assert (
            "resumo_estatistico" in resultados
        ), "Resultados devem conter chave 'resumo_estatistico'"

        previsoes_df = resultados["previsoes"]
        metadados = resultados["metadados"]
        validacao = resultados["validacao"]

        # Property 12: Exatamente 12 meses de previsões
        assert (
            len(previsoes_df) == 12
        ), f"Devem ser geradas exatamente 12 previsões, mas foram geradas {len(previsoes_df)}"
        assert (
            metadados["num_meses_previstos"] == 12
        ), f"Metadados devem indicar 12 meses previstos, mas indicam {metadados['num_meses_previstos']}"
        assert (
            validacao["num_previsoes"] == 12
        ), f"Validação deve confirmar 12 previsões, mas confirma {validacao['num_previsoes']}"
        assert (
            validacao["cobertura_12_meses"] == True
        ), "Validação deve confirmar cobertura de 12 meses"

        # Verificar colunas obrigatórias
        colunas_obrigatorias = ["data", "mes", "ano", "previsao_demanda"]
        for coluna in colunas_obrigatorias:
            assert (
                coluna in previsoes_df.columns
            ), f"Coluna obrigatória '{coluna}' não encontrada"

        # Verificar se intervalos de confiança estão presentes quando solicitados
        if incluir_intervalos_confianca:
            colunas_intervalos = [
                "limite_inferior_95",
                "limite_superior_95",
                "limite_inferior_80",
                "limite_superior_80",
            ]
            for coluna in colunas_intervalos:
                assert (
                    coluna in previsoes_df.columns
                ), f"Coluna de intervalo '{coluna}' não encontrada quando solicitada"

        # Verificar que as datas são sequenciais e mensais
        datas_ordenadas = previsoes_df["data"].sort_values()
        for i in range(1, len(datas_ordenadas)):
            data_anterior = datas_ordenadas.iloc[i - 1]
            data_atual = datas_ordenadas.iloc[i]

            # Calcular diferença em meses
            diferenca_meses = (data_atual.year - data_anterior.year) * 12 + (
                data_atual.month - data_anterior.month
            )
            assert (
                diferenca_meses == 1
            ), f"Datas devem ser sequenciais mensais, mas diferença entre {data_anterior} e {data_atual} é {diferenca_meses} meses"

        # Verificar que todos os meses são únicos (1-12)
        meses_unicos = set(previsoes_df["mes"])
        assert len(meses_unicos) == len(
            previsoes_df
        ), "Cada previsão deve ter um mês único"
        assert all(
            1 <= mes <= 12 for mes in meses_unicos
        ), "Todos os meses devem estar entre 1 e 12"

        # Verificar que todas as previsões são valores positivos
        assert (
            previsoes_df["previsao_demanda"] > 0
        ).all(), "Todas as previsões devem ser valores positivos"

        # Verificar que não há valores nulos ou infinitos
        assert (
            not previsoes_df["previsao_demanda"].isnull().any()
        ), "Não deve haver valores nulos nas previsões"
        assert not np.isinf(
            previsoes_df["previsao_demanda"]
        ).any(), "Não deve haver valores infinitos nas previsões"

        # Verificar que as datas são futuras em relação aos dados históricos
        ultima_data_historica = self.gerador.ultima_data_historica
        primeira_previsao = previsoes_df["data"].min()
        assert (
            primeira_previsao > ultima_data_historica
        ), f"Primeira previsão ({primeira_previsao}) deve ser posterior à última data histórica ({ultima_data_historica})"

        # Verificar resumo estatístico
        resumo = resultados["resumo_estatistico"]
        previsoes_valores = previsoes_df["previsao_demanda"]

        # Verificar cálculos do resumo
        assert (
            abs(resumo["demanda_total_12_meses"] - previsoes_valores.sum()) < 0.01
        ), "Soma total no resumo deve corresponder à soma das previsões"
        assert (
            abs(resumo["demanda_media_mensal"] - previsoes_valores.mean()) < 0.01
        ), "Média mensal no resumo deve corresponder à média das previsões"
        assert resumo["mes_maior_demanda"] in range(
            1, 13
        ), "Mês de maior demanda deve estar entre 1 e 12"
        assert resumo["mes_menor_demanda"] in range(
            1, 13
        ), "Mês de menor demanda deve estar entre 1 e 12"

    @given(st.booleans())
    @settings(max_examples=100, deadline=None)
    def test_propriedade_previsoes_com_incerteza(self, incluir_intervalos_confianca):
        """
        **Feature: fabrica-bolos-ml, Property 19: Previsões com incerteza**
        **Valida: Requisitos 5.3**

        Para qualquer previsão exibida, intervalos de confiança devem ser calculados e mostrados.
        """
        # Carregar modelo e dados
        self.gerador.carregar_modelo_mais_recente()
        self.gerador.carregar_dados_historicos()

        # Gerar previsões
        resultados = self.gerador.gerar_previsoes_12_meses(
            incluir_intervalos_confianca=incluir_intervalos_confianca
        )

        # Verificar estrutura básica dos resultados
        assert "previsoes" in resultados, "Resultados devem conter chave 'previsoes'"
        assert "metadados" in resultados, "Resultados devem conter chave 'metadados'"

        previsoes_df = resultados["previsoes"]
        metadados = resultados["metadados"]

        # Verificar que há previsões
        assert len(previsoes_df) > 0, "Deve haver pelo menos uma previsão"
        assert (
            "previsao_demanda" in previsoes_df.columns
        ), "Deve haver coluna de previsão"

        # Property 19: Intervalos de confiança devem ser calculados e mostrados quando solicitados
        if incluir_intervalos_confianca:
            # Quando intervalos são solicitados, devem estar presentes
            colunas_intervalos_obrigatorias = [
                "limite_inferior_95",
                "limite_superior_95",
                "limite_inferior_80",
                "limite_superior_80",
            ]

            for coluna in colunas_intervalos_obrigatorias:
                assert (
                    coluna in previsoes_df.columns
                ), f"Coluna de intervalo '{coluna}' deve estar presente quando intervalos são solicitados"

                # Verificar que não há valores nulos nos intervalos
                assert (
                    not previsoes_df[coluna].isnull().any()
                ), f"Coluna '{coluna}' não deve ter valores nulos"

                # Verificar que não há valores infinitos nos intervalos
                assert not np.isinf(
                    previsoes_df[coluna]
                ).any(), f"Coluna '{coluna}' não deve ter valores infinitos"

            # Verificar que os intervalos fazem sentido matematicamente
            for _, row in previsoes_df.iterrows():
                previsao = row["previsao_demanda"]
                inf_95 = row["limite_inferior_95"]
                sup_95 = row["limite_superior_95"]
                inf_80 = row["limite_inferior_80"]
                sup_80 = row["limite_superior_80"]

                # Intervalos devem estar ordenados corretamente
                assert (
                    inf_95 <= inf_80
                ), f"Limite inferior 95% ({inf_95}) deve ser <= limite inferior 80% ({inf_80})"
                assert (
                    inf_80 <= previsao
                ), f"Limite inferior 80% ({inf_80}) deve ser <= previsão ({previsao})"
                assert (
                    previsao <= sup_80
                ), f"Previsão ({previsao}) deve ser <= limite superior 80% ({sup_80})"
                assert (
                    sup_80 <= sup_95
                ), f"Limite superior 80% ({sup_80}) deve ser <= limite superior 95% ({sup_95})"

                # Limites inferiores não devem ser negativos (demanda não pode ser negativa)
                assert (
                    inf_95 >= 0
                ), f"Limite inferior 95% ({inf_95}) não deve ser negativo"
                assert (
                    inf_80 >= 0
                ), f"Limite inferior 80% ({inf_80}) não deve ser negativo"

                # Intervalos devem ter largura positiva
                largura_95 = sup_95 - inf_95
                largura_80 = sup_80 - inf_80
                assert (
                    largura_95 > 0
                ), f"Intervalo 95% deve ter largura positiva, mas tem {largura_95}"
                assert (
                    largura_80 > 0
                ), f"Intervalo 80% deve ter largura positiva, mas tem {largura_80}"

                # Intervalo 95% deve ser mais largo que 80%
                assert (
                    largura_95 >= largura_80
                ), f"Intervalo 95% ({largura_95}) deve ser >= intervalo 80% ({largura_80})"

            # Verificar que metadados indicam que intervalos foram incluídos
            assert (
                metadados["incluir_intervalos_confianca"] == True
            ), "Metadados devem indicar que intervalos foram incluídos"

        else:
            # Quando intervalos não são solicitados, não devem estar presentes
            colunas_intervalos = [
                "limite_inferior_95",
                "limite_superior_95",
                "limite_inferior_80",
                "limite_superior_80",
            ]

            for coluna in colunas_intervalos:
                assert (
                    coluna not in previsoes_df.columns
                ), f"Coluna de intervalo '{coluna}' não deve estar presente quando intervalos não são solicitados"

            # Verificar que metadados indicam que intervalos não foram incluídos
            assert (
                metadados["incluir_intervalos_confianca"] == False
            ), "Metadados devem indicar que intervalos não foram incluídos"

        # Verificar que todas as previsões são valores válidos (independente dos intervalos)
        assert (
            previsoes_df["previsao_demanda"] > 0
        ).all(), "Todas as previsões devem ser valores positivos"
        assert (
            not previsoes_df["previsao_demanda"].isnull().any()
        ), "Não deve haver valores nulos nas previsões"
        assert not np.isinf(
            previsoes_df["previsao_demanda"]
        ).any(), "Não deve haver valores infinitos nas previsões"


def test_integracao_pipeline_previsoes():
    """Teste de integração do pipeline completo de previsões."""
    gerador = GeradorPrevisoes()

    # Executar pipeline completo
    resultados = gerador.pipeline_previsoes_completo(salvar_resultados=False)

    # Verificar estrutura completa
    assert "previsoes" in resultados
    assert "metadados" in resultados
    assert "validacao" in resultados
    assert "resumo_estatistico" in resultados

    # Verificar que previsões foram geradas
    previsoes_df = resultados["previsoes"]
    assert len(previsoes_df) == 12
    assert (previsoes_df["previsao_demanda"] > 0).all()

    # Verificar metadados
    metadados = resultados["metadados"]
    assert metadados["num_meses_previstos"] == 12
    assert metadados["modelo_utilizado"] == "XGBoost"
    assert metadados["features_utilizadas"] > 0

    print("✓ Pipeline de previsões executado com sucesso")
    print(
        f"✓ Demanda total prevista: {resultados['resumo_estatistico']['demanda_total_12_meses']:.2f}"
    )
    print(
        f"✓ Demanda média mensal: {resultados['resumo_estatistico']['demanda_media_mensal']:.2f}"
    )


if __name__ == "__main__":
    # Executar teste de integração
    test_integracao_pipeline_previsoes()
