"""
Testes para o módulo de limpeza de dados.
"""

import pytest
import pandas as pd
import numpy as np
from scripts.limpeza_dados import LimpadorDados
import tempfile
import os


class TestLimpadorDados:
    """Testes para a classe LimpadorDados."""

    def setup_method(self):
        """Configuração executada antes de cada teste."""
        self.limpador = LimpadorDados()

    def test_detectar_valores_ausentes_sem_nulos(self):
        """Testa detecção de valores ausentes em dataset sem nulos."""
        df = pd.DataFrame({"data": ["2019-01-01", "2019-01-02"], "valor": [100, 200]})

        resultado = self.limpador.detectar_valores_ausentes(df)

        assert resultado["data"] == 0
        assert resultado["valor"] == 0

    def test_detectar_valores_ausentes_com_nulos(self):
        """Testa detecção de valores ausentes em dataset com nulos."""
        df = pd.DataFrame({"data": ["2019-01-01", None], "valor": [100, np.nan]})

        resultado = self.limpador.detectar_valores_ausentes(df)

        assert resultado["data"] == 1
        assert resultado["valor"] == 1

    def test_tratar_valores_ausentes_remover(self):
        """Testa tratamento de valores ausentes removendo linhas."""
        df = pd.DataFrame(
            {"data": ["2019-01-01", None, "2019-01-03"], "valor": [100, 200, np.nan]}
        )

        resultado = self.limpador.tratar_valores_ausentes(df, estrategia="remover")

        assert len(resultado) == 1  # Apenas uma linha sem valores ausentes
        assert resultado.iloc[0]["data"] == "2019-01-01"
        assert resultado.iloc[0]["valor"] == 100

    def test_tratar_valores_ausentes_media(self):
        """Testa tratamento de valores ausentes com média."""
        df = pd.DataFrame({"valor": [100, 200, np.nan]})

        resultado = self.limpador.tratar_valores_ausentes(df, estrategia="media")

        assert not resultado["valor"].isnull().any()
        assert resultado.iloc[2]["valor"] == 150  # Média de 100 e 200

    def test_validar_tipos_dados_vendas_valido(self):
        """Testa validação de tipos para dataset de vendas válido."""
        df = pd.DataFrame(
            {
                "data": ["2019-01-01", "2019-01-02"],
                "tipo_bolo": ["chocolate", "baunilha"],
                "quantidade_vendida": [100, 150],
                "preco_unitario": [15.0, 20.0],
            }
        )

        eh_valido, erros = self.limpador.validar_tipos_dados(df, "vendas")

        assert eh_valido
        assert len(erros) == 0

    def test_validar_tipos_dados_vendas_invalido(self):
        """Testa validação de tipos para dataset de vendas inválido."""
        df = pd.DataFrame(
            {
                "data": ["2019-01-01"],
                "tipo_bolo": ["chocolate"],
                "quantidade_vendida": ["abc"],  # Deveria ser numérico
                "preco_unitario": [15.0],
            }
        )

        eh_valido, erros = self.limpador.validar_tipos_dados(df, "vendas")

        assert not eh_valido
        assert any("quantidade_vendida" in erro for erro in erros)

    def test_validar_tipos_dados_custos_valido(self):
        """Testa validação de tipos para dataset de custos válido."""
        df = pd.DataFrame(
            {
                "data": ["2019-01-01", "2019-01-02"],
                "custo_ingredientes": [500.0, 600.0],
                "custo_mao_obra": [300.0, 400.0],
                "custo_energia": [100.0, 150.0],
                "custo_logistica": [200.0, 250.0],
            }
        )

        eh_valido, erros = self.limpador.validar_tipos_dados(df, "custos")

        assert eh_valido
        assert len(erros) == 0

    def test_validar_ranges_valores_vendas(self):
        """Testa validação de ranges para vendas."""
        df = pd.DataFrame(
            {
                "quantidade_vendida": [50, 100, 3000],  # 3000 está fora do range
                "preco_unitario": [15.0, 20.0, 100.0],  # 100.0 está fora do range
            }
        )

        eh_valido, erros = self.limpador.validar_ranges_valores(df, "vendas")

        assert not eh_valido
        assert len(erros) == 2  # Dois erros de range

    def test_detectar_outliers_iqr(self):
        """Testa detecção de outliers usando IQR."""
        # Dados com outlier óbvio
        df = pd.DataFrame(
            {"valor": [10, 12, 11, 13, 12, 11, 10, 1000]}  # 1000 é outlier
        )

        outliers = self.limpador.detectar_outliers_iqr(df, "valor")

        assert outliers.sum() == 1  # Apenas um outlier
        assert outliers.iloc[-1]  # O último valor (1000) é outlier

    def test_tratar_outliers_remover(self):
        """Testa tratamento de outliers removendo linhas."""
        df = pd.DataFrame({"valor": [10, 12, 11, 13, 12, 11, 10, 1000]})

        resultado = self.limpador.tratar_outliers(df, "valor", metodo="remover")

        assert len(resultado) == 7  # Uma linha removida
        assert 1000 not in resultado["valor"].values

    def test_tratar_outliers_winsorizar(self):
        """Testa tratamento de outliers por winsorização."""
        df = pd.DataFrame({"valor": [10, 12, 11, 13, 12, 11, 10, 1000]})

        resultado = self.limpador.tratar_outliers(df, "valor", metodo="winsorizar")

        assert len(resultado) == 8  # Nenhuma linha removida
        assert 1000 not in resultado["valor"].values  # Valor foi winsorizado
        assert resultado["valor"].max() < 1000  # Valor máximo foi limitado

    def test_limpar_dataset_vendas_completo(self):
        """Testa limpeza completa de dataset de vendas."""
        # Criar dataset com mais pontos para detecção de outliers funcionar
        df = pd.DataFrame(
            {
                "data": [
                    "2019-01-01",
                    "2019-01-02",
                    "2019-01-03",
                    "2019-01-04",
                    "2019-01-05",
                    "2019-01-06",
                    "2019-01-07",
                    "2019-01-08",
                    "2019-01-09",
                    "2019-01-10",
                ],
                "tipo_bolo": ["chocolate"] * 10,
                "quantidade_vendida": [
                    100,
                    110,
                    120,
                    105,
                    115,
                    108,
                    112,
                    3000,
                    109,
                    111,
                ],  # 3000 é outlier
                "preco_unitario": [
                    15.0,
                    16.0,
                    17.0,
                    15.5,
                    16.5,
                    15.8,
                    16.2,
                    17.5,
                    15.9,
                    16.1,
                ],
            }
        )

        resultado = self.limpador.limpar_dataset_vendas(df)

        # Verificar que o resultado tem as colunas corretas
        assert "data" in resultado.columns
        assert "tipo_bolo" in resultado.columns
        assert "quantidade_vendida" in resultado.columns
        assert "preco_unitario" in resultado.columns

        # Verificar que a data foi convertida para datetime
        assert pd.api.types.is_datetime64_any_dtype(resultado["data"])

        # Verificar que outliers foram tratados (winsorização limita o valor)
        assert resultado["quantidade_vendida"].max() < 3000

    def test_limpar_dataset_custos_completo(self):
        """Testa limpeza completa de dataset de custos."""
        # Criar dataset com mais pontos para detecção de outliers funcionar
        df = pd.DataFrame(
            {
                "data": [
                    "2019-01-01",
                    "2019-01-02",
                    "2019-01-03",
                    "2019-01-04",
                    "2019-01-05",
                    "2019-01-06",
                    "2019-01-07",
                    "2019-01-08",
                    "2019-01-09",
                    "2019-01-10",
                ],
                "custo_ingredientes": [
                    500.0,
                    600.0,
                    550.0,
                    580.0,
                    520.0,
                    590.0,
                    560.0,
                    20000.0,
                    570.0,
                    540.0,
                ],  # 20000 é outlier
                "custo_mao_obra": [
                    300.0,
                    400.0,
                    350.0,
                    380.0,
                    320.0,
                    390.0,
                    360.0,
                    370.0,
                    340.0,
                    330.0,
                ],
                "custo_energia": [
                    100.0,
                    150.0,
                    120.0,
                    140.0,
                    110.0,
                    145.0,
                    125.0,
                    135.0,
                    115.0,
                    105.0,
                ],
                "custo_logistica": [
                    200.0,
                    250.0,
                    220.0,
                    240.0,
                    210.0,
                    245.0,
                    225.0,
                    235.0,
                    215.0,
                    205.0,
                ],
            }
        )

        resultado = self.limpador.limpar_dataset_custos(df)

        # Verificar que o resultado tem as colunas corretas
        colunas_esperadas = [
            "data",
            "custo_ingredientes",
            "custo_mao_obra",
            "custo_energia",
            "custo_logistica",
        ]
        for coluna in colunas_esperadas:
            assert coluna in resultado.columns

        # Verificar que a data foi convertida para datetime
        assert pd.api.types.is_datetime64_any_dtype(resultado["data"])

        # Verificar que outliers foram tratados (winsorização limita o valor)
        assert resultado["custo_ingredientes"].max() < 20000

    def test_gerar_relatorio_qualidade(self):
        """Testa geração de relatório de qualidade."""
        df_original = pd.DataFrame(
            {"data": ["2019-01-01", "2019-01-02", None], "valor": [100, 200, np.nan]}
        )

        df_limpo = pd.DataFrame(
            {"data": ["2019-01-01", "2019-01-02"], "valor": [100, 200]}
        )

        relatorio = self.limpador.gerar_relatorio_qualidade(
            df_original, df_limpo, "teste"
        )

        assert relatorio["tipo_dataset"] == "teste"
        assert relatorio["registros_originais"] == 3
        assert relatorio["registros_finais"] == 2
        assert relatorio["registros_removidos"] == 1
        assert (
            abs(relatorio["percentual_retido"] - 66.66666666666667) < 0.0001
        )  # Usar tolerância para float
        assert relatorio["valores_ausentes_original"] == 2
        assert relatorio["valores_ausentes_final"] == 0


def test_processamento_dados_existentes():
    """
    Testa o processamento dos dados reais existentes no projeto.
    """
    # Verificar se os arquivos de dados existem
    assert os.path.exists("dados/bronze/vendas_diarias.csv")
    assert os.path.exists("dados/bronze/custos_producao.csv")

    # Carregar dados
    df_vendas = pd.read_csv("dados/bronze/vendas_diarias.csv")
    df_custos = pd.read_csv("dados/bronze/custos_producao.csv")

    # Verificar estrutura básica
    assert "data" in df_vendas.columns
    assert "tipo_bolo" in df_vendas.columns
    assert "quantidade_vendida" in df_vendas.columns
    assert "preco_unitario" in df_vendas.columns

    assert "data" in df_custos.columns
    assert "custo_ingredientes" in df_custos.columns
    assert "custo_mao_obra" in df_custos.columns
    assert "custo_energia" in df_custos.columns
    assert "custo_logistica" in df_custos.columns

    # Testar limpeza
    limpador = LimpadorDados()

    df_vendas_limpo = limpador.limpar_dataset_vendas(df_vendas)
    df_custos_limpo = limpador.limpar_dataset_custos(df_custos)

    # Verificar que os dados foram processados
    assert len(df_vendas_limpo) > 0
    assert len(df_custos_limpo) > 0

    # Verificar que não há valores ausentes
    assert df_vendas_limpo.isnull().sum().sum() == 0
    assert df_custos_limpo.isnull().sum().sum() == 0

    # Verificar que as datas foram convertidas
    assert pd.api.types.is_datetime64_any_dtype(df_vendas_limpo["data"])
    assert pd.api.types.is_datetime64_any_dtype(df_custos_limpo["data"])


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
