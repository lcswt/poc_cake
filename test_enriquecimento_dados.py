"""
Testes para o módulo de enriquecimento de dados.

Testa as funcionalidades de criação de features temporais,
indicadores de feriados e cálculo de receita total.
"""

import pytest
import pandas as pd
import numpy as np
from datetime import datetime, date
import sys
import os

# Adicionar o diretório scripts ao path
sys.path.append(os.path.join(os.path.dirname(__file__), "scripts"))

from enriquecimento_dados import EnriquecedorDados


class TestEnriquecedorDados:
    """Testes para a classe EnriquecedorDados."""

    def setup_method(self):
        """Configuração executada antes de cada teste."""
        self.enriquecedor = EnriquecedorDados()

    def test_criar_features_temporais(self):
        """Testa a criação de features temporais."""
        # Dados de teste
        df_teste = pd.DataFrame(
            {
                "data": ["2019-01-01", "2019-06-15", "2019-12-25"],
                "valor": [100, 200, 300],
            }
        )

        # Aplicar enriquecimento
        resultado = self.enriquecedor.criar_features_temporais(df_teste)

        # Verificações
        assert "mes" in resultado.columns
        assert "dia_semana" in resultado.columns
        assert "dia_ano" in resultado.columns
        assert "ano" in resultado.columns
        assert "trimestre" in resultado.columns
        assert "semana_ano" in resultado.columns

        # Verificar valores específicos
        assert resultado.iloc[0]["mes"] == 1  # Janeiro
        assert resultado.iloc[1]["mes"] == 6  # Junho
        assert resultado.iloc[2]["mes"] == 12  # Dezembro

        assert resultado.iloc[0]["trimestre"] == 1  # Q1
        assert resultado.iloc[1]["trimestre"] == 2  # Q2
        assert resultado.iloc[2]["trimestre"] == 4  # Q4

    def test_adicionar_indicadores_feriados_fins_semana(self):
        """Testa a adição de indicadores de feriados e fins de semana."""
        # Dados de teste com feriado conhecido e fim de semana
        df_teste = pd.DataFrame(
            {
                "data": [
                    "2019-01-01",
                    "2019-01-05",
                    "2019-01-06",
                    "2019-05-01",
                ],  # Terça, Sáb, Dom, Feriado
                "valor": [100, 200, 300, 400],
            }
        )

        # Aplicar enriquecimento
        resultado = self.enriquecedor.adicionar_indicadores_feriados_fins_semana(
            df_teste
        )

        # Verificações
        assert "eh_feriado" in resultado.columns
        assert "eh_fim_semana" in resultado.columns
        assert "eh_dezembro" in resultado.columns
        assert "nome_feriado" in resultado.columns

        # Verificar feriado (01/01 - Confraternização Universal)
        assert resultado.iloc[0]["eh_feriado"] == True
        assert resultado.iloc[0]["nome_feriado"] == "Confraternização Universal"

        # Verificar fim de semana (05/01/2019 era sábado, 06/01/2019 era domingo)
        assert resultado.iloc[1]["eh_fim_semana"] == True  # Sábado
        assert resultado.iloc[2]["eh_fim_semana"] == True  # Domingo

        # Verificar dia do trabalhador (01/05)
        assert resultado.iloc[3]["eh_feriado"] == True
        assert resultado.iloc[3]["nome_feriado"] == "Dia do Trabalhador"

    def test_calcular_receita_total(self):
        """Testa o cálculo de receita total."""
        # Dados de teste
        df_teste = pd.DataFrame(
            {
                "data": ["2019-01-01", "2019-01-02"],
                "quantidade_vendida": [10, 20],
                "preco_unitario": [15.50, 25.00],
            }
        )

        # Aplicar cálculo
        resultado = self.enriquecedor.calcular_receita_total(df_teste)

        # Verificações
        assert "receita_total" in resultado.columns
        assert resultado.iloc[0]["receita_total"] == 155.0  # 10 * 15.50
        assert resultado.iloc[1]["receita_total"] == 500.0  # 20 * 25.00

    def test_calcular_receita_total_colunas_inexistentes(self):
        """Testa erro quando colunas necessárias não existem."""
        df_teste = pd.DataFrame({"data": ["2019-01-01"], "valor": [100]})

        # Deve gerar erro por falta de colunas
        with pytest.raises(
            ValueError, match="Coluna 'quantidade_vendida' não encontrada"
        ):
            self.enriquecedor.calcular_receita_total(df_teste)

    def test_enriquecer_dados_vendas_completo(self):
        """Testa o enriquecimento completo de dados de vendas."""
        # Dados de teste
        df_teste = pd.DataFrame(
            {
                "data": ["2019-01-01", "2019-12-25"],
                "tipo_bolo": ["chocolate", "baunilha"],
                "quantidade_vendida": [10, 15],
                "preco_unitario": [20.0, 18.0],
            }
        )

        # Aplicar enriquecimento completo
        resultado = self.enriquecedor.enriquecer_dados_vendas(df_teste)

        # Verificar todas as colunas foram adicionadas
        colunas_esperadas = [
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
        ]

        for coluna in colunas_esperadas:
            assert coluna in resultado.columns

        # Verificar valores específicos
        assert resultado.iloc[0]["receita_total"] == 200.0  # 10 * 20.0
        assert resultado.iloc[1]["receita_total"] == 270.0  # 15 * 18.0
        assert resultado.iloc[0]["eh_feriado"] == True  # 01/01
        assert resultado.iloc[1]["eh_feriado"] == True  # 25/12
        assert resultado.iloc[1]["eh_dezembro"] == True  # Dezembro

    def test_enriquecer_dados_custos_completo(self):
        """Testa o enriquecimento completo de dados de custos."""
        # Dados de teste
        df_teste = pd.DataFrame(
            {
                "data": ["2019-01-01", "2019-06-15"],
                "custo_ingredientes": [100.0, 150.0],
                "custo_mao_obra": [200.0, 250.0],
                "custo_energia": [50.0, 75.0],
                "custo_logistica": [30.0, 45.0],
            }
        )

        # Aplicar enriquecimento completo
        resultado = self.enriquecedor.enriquecer_dados_custos(df_teste)

        # Verificar colunas foram adicionadas
        colunas_esperadas = [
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
            "custo_total",
        ]

        for coluna in colunas_esperadas:
            assert coluna in resultado.columns

        # Verificar cálculo de custo total
        assert resultado.iloc[0]["custo_total"] == 380.0  # 100+200+50+30
        assert resultado.iloc[1]["custo_total"] == 520.0  # 150+250+75+45

    def test_gerar_relatorio_enriquecimento(self):
        """Testa a geração de relatório de enriquecimento."""
        # Dados originais
        df_original = pd.DataFrame({"data": ["2019-01-01"], "valor": [100]})

        # Dados enriquecidos (simulados)
        df_enriquecido = df_original.copy()
        df_enriquecido["mes"] = 1
        df_enriquecido["eh_feriado"] = True
        df_enriquecido["receita_total"] = 200.0

        # Gerar relatório
        relatorio = self.enriquecedor.gerar_relatorio_enriquecimento(
            df_original, df_enriquecido, "vendas"
        )

        # Verificações
        assert relatorio["tipo_dataset"] == "vendas"
        assert relatorio["registros_originais"] == 1
        assert relatorio["registros_finais"] == 1
        assert relatorio["colunas_originais"] == 2
        assert relatorio["colunas_finais"] == 5
        assert "mes" in relatorio["colunas_adicionadas"]
        assert "eh_feriado" in relatorio["colunas_adicionadas"]
        assert "receita_total" in relatorio["colunas_adicionadas"]


def test_processamento_enriquecimento_dados_existentes():
    """
    Testa se o processamento de enriquecimento funciona com dados reais existentes.
    """
    # Verificar se os arquivos de dados limpos existem
    vendas_path = "dados/silver/vendas_limpas.csv"
    custos_path = "dados/silver/custos_limpos.csv"

    if not (os.path.exists(vendas_path) and os.path.exists(custos_path)):
        pytest.skip("Arquivos de dados limpos não encontrados")

    # Importar e executar função principal
    from enriquecimento_dados import processar_enriquecimento_bronze_para_silver

    # Executar processamento
    resultado = processar_enriquecimento_bronze_para_silver()

    # Verificações básicas
    assert "vendas_enriquecidas" in resultado
    assert "custos_enriquecidos" in resultado
    assert "relatorio_vendas" in resultado
    assert "relatorio_custos" in resultado

    # Verificar se dados enriquecidos têm mais colunas
    vendas_enriquecidas = resultado["vendas_enriquecidas"]
    custos_enriquecidos = resultado["custos_enriquecidos"]

    # Verificar colunas essenciais de enriquecimento
    colunas_temporais = [
        "mes",
        "dia_semana",
        "dia_ano",
        "ano",
        "trimestre",
        "semana_ano",
    ]
    colunas_indicadores = ["eh_feriado", "eh_fim_semana", "eh_dezembro", "nome_feriado"]

    for coluna in colunas_temporais + colunas_indicadores:
        assert coluna in vendas_enriquecidas.columns
        assert coluna in custos_enriquecidos.columns

    # Verificar colunas específicas
    assert "receita_total" in vendas_enriquecidas.columns
    assert "custo_total" in custos_enriquecidos.columns

    # Verificar que não há valores nulos nas colunas críticas
    assert vendas_enriquecidas["receita_total"].isnull().sum() == 0
    assert custos_enriquecidos["custo_total"].isnull().sum() == 0


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
