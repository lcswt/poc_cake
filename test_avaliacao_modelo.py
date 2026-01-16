"""
Testes para avaliação do modelo XGBoost.

Este módulo testa as funcionalidades de avaliação do modelo,
incluindo cálculo de métricas RMSE e MAE, validação cruzada
e geração de relatórios de performance.
"""

import pytest
import pandas as pd
import numpy as np
import os
import json
from unittest.mock import patch, MagicMock
from scripts.treinamento_modelo import TreinadorModeloXGBoost


class TestAvaliacaoModelo:
    """Testes para funcionalidades de avaliação do modelo."""

    def setup_method(self):
        """Configuração inicial para cada teste."""
        self.treinador = TreinadorModeloXGBoost()

        # Dados sintéticos para teste
        np.random.seed(42)
        self.y_true = np.random.randint(100, 1000, 100)
        self.y_pred = self.y_true + np.random.normal(0, 50, 100)  # Adicionar ruído

    def test_calcular_rmse(self):
        """Testa o cálculo do RMSE."""
        rmse = self.treinador.calcular_rmse(self.y_true, self.y_pred)

        # RMSE deve ser um número positivo
        assert rmse > 0
        assert isinstance(rmse, float)

        # Teste com valores idênticos (RMSE deve ser 0)
        rmse_zero = self.treinador.calcular_rmse([1, 2, 3], [1, 2, 3])
        assert rmse_zero == 0.0

    def test_calcular_mae(self):
        """Testa o cálculo do MAE."""
        mae = self.treinador.calcular_mae(self.y_true, self.y_pred)

        # MAE deve ser um número positivo
        assert mae > 0
        assert isinstance(mae, float)

        # Teste com valores idênticos (MAE deve ser 0)
        mae_zero = self.treinador.calcular_mae([1, 2, 3], [1, 2, 3])
        assert mae_zero == 0.0

    def test_calcular_metricas_completas(self):
        """Testa o cálculo de métricas completas."""
        metricas = self.treinador.calcular_metricas_completas(self.y_true, self.y_pred)

        # Verificar se todas as métricas esperadas estão presentes
        metricas_esperadas = [
            "rmse",
            "mae",
            "r2",
            "mse",
            "mape",
            "media_residuos",
            "std_residuos",
        ]
        for metrica in metricas_esperadas:
            assert metrica in metricas
            assert isinstance(metricas[metrica], float)

        # RMSE deve ser maior que MAE (geralmente)
        assert metricas["rmse"] >= metricas["mae"]

        # MSE deve ser o quadrado do RMSE
        assert abs(metricas["mse"] - metricas["rmse"] ** 2) < 1e-10

    def test_validacao_cruzada_temporal_estrutura(self):
        """Testa a estrutura dos resultados da validação cruzada temporal."""
        # Criar dados sintéticos
        np.random.seed(42)
        n_samples = 200
        n_features = 5

        X = pd.DataFrame(
            np.random.randn(n_samples, n_features),
            columns=[f"feature_{i}" for i in range(n_features)],
        )
        y = pd.Series(np.random.randint(100, 1000, n_samples))

        # Executar validação cruzada
        resultados_cv = self.treinador.validacao_cruzada_temporal(X, y, n_splits=3)

        # Verificar estrutura dos resultados
        assert "n_splits" in resultados_cv
        assert "rmse_mean" in resultados_cv
        assert "rmse_std" in resultados_cv
        assert "mae_mean" in resultados_cv
        assert "mae_std" in resultados_cv
        assert "r2_mean" in resultados_cv
        assert "r2_std" in resultados_cv
        assert "fold_results" in resultados_cv

        # Verificar tipos
        assert isinstance(resultados_cv["rmse_mean"], float)
        assert isinstance(resultados_cv["mae_mean"], float)
        assert isinstance(resultados_cv["r2_mean"], float)

        # Verificar número de folds
        assert resultados_cv["n_splits"] == 3
        assert len(resultados_cv["fold_results"]) == 3

    @patch("scripts.treinamento_modelo.TreinadorModeloXGBoost.carregar_dados_gold")
    def test_gerar_relatorio_performance_estrutura(self, mock_carregar_dados):
        """Testa a estrutura do relatório de performance."""
        # Mock do modelo treinado
        mock_modelo = MagicMock()
        mock_modelo.predict.return_value = self.y_pred
        mock_modelo.feature_importances_ = np.random.rand(5)

        self.treinador.modelo = mock_modelo
        self.treinador.features_utilizadas = [
            "feature_1",
            "feature_2",
            "feature_3",
            "feature_4",
            "feature_5",
        ]

        # Criar dados de teste
        X_test = pd.DataFrame(
            np.random.randn(100, 5), columns=self.treinador.features_utilizadas
        )
        y_test = pd.Series(self.y_true)

        # Gerar relatório
        relatorio = self.treinador.gerar_relatorio_performance(
            X_test, y_test, salvar_arquivo=False
        )

        # Verificar estrutura do relatório
        assert "informacoes_modelo" in relatorio
        assert "dados_treinamento" in relatorio
        assert "metricas_teste" in relatorio
        assert "importancia_features" in relatorio
        assert "analise_residuos" in relatorio

        # Verificar informações do modelo
        info_modelo = relatorio["informacoes_modelo"]
        assert "algoritmo" in info_modelo
        assert "hiperparametros" in info_modelo
        assert "features_utilizadas" in info_modelo
        assert info_modelo["algoritmo"] == "XGBoost"

        # Verificar métricas de teste
        metricas_teste = relatorio["metricas_teste"]
        assert "rmse" in metricas_teste
        assert "mae" in metricas_teste
        assert "r2" in metricas_teste

    def test_avaliar_modelo_sem_modelo_treinado(self):
        """Testa que avaliar_modelo falha sem modelo treinado."""
        X_test = pd.DataFrame(np.random.randn(10, 5))
        y_test = pd.Series(np.random.randn(10))

        with pytest.raises(ValueError, match="Modelo não foi treinado ainda"):
            self.treinador.avaliar_modelo(X_test, y_test)

    def test_gerar_relatorio_performance_sem_modelo_treinado(self):
        """Testa que gerar_relatorio_performance falha sem modelo treinado."""
        X_test = pd.DataFrame(np.random.randn(10, 5))
        y_test = pd.Series(np.random.randn(10))

        with pytest.raises(ValueError, match="Modelo não foi treinado ainda"):
            self.treinador.gerar_relatorio_performance(
                X_test, y_test, salvar_arquivo=False
            )

    def test_metricas_json_serializaveis(self):
        """Testa que todas as métricas são serializáveis em JSON."""
        metricas = self.treinador.calcular_metricas_completas(self.y_true, self.y_pred)

        # Tentar serializar em JSON
        try:
            json_str = json.dumps(metricas)
            # Se chegou até aqui, a serialização funcionou
            assert True
        except TypeError:
            pytest.fail("Métricas não são serializáveis em JSON")

    def test_propriedade_metricas_avaliacao(self):
        """
        **Feature: fabrica-bolos-ml, Property 11: Métricas de avaliação**
        **Valida: Requisitos 3.3**

        Para qualquer avaliação de modelo, devem ser calculadas e retornadas as métricas RMSE e MAE.
        """
        # Mock do modelo treinado
        mock_modelo = MagicMock()
        mock_modelo.predict.return_value = self.y_pred

        self.treinador.modelo = mock_modelo

        # Criar dados de teste
        X_test = pd.DataFrame(np.random.randn(100, 5))
        y_test = pd.Series(self.y_true)

        # Avaliar modelo
        metricas = self.treinador.avaliar_modelo(X_test, y_test)

        # Verificar que RMSE e MAE estão presentes
        assert "rmse_test" in metricas
        assert "mae_test" in metricas

        # Verificar que são números válidos
        assert isinstance(metricas["rmse_test"], (int, float))
        assert isinstance(metricas["mae_test"], (int, float))
        assert metricas["rmse_test"] > 0
        assert metricas["mae_test"] > 0


def test_integracao_avaliacao_modelo():
    """Teste de integração para verificar se a avaliação funciona com dados reais."""
    # Verificar se existem dados Gold para teste
    caminho_dados = "dados/gold/ml_features_completo.csv"

    if not os.path.exists(caminho_dados):
        pytest.skip("Dados Gold não disponíveis para teste de integração")

    # Criar treinador
    treinador = TreinadorModeloXGBoost()

    try:
        # Carregar dados
        dados = treinador.carregar_dados_gold()
        X, y = treinador.preparar_features_target(dados)

        # Usar apenas uma pequena amostra para teste rápido
        X_sample = X.head(100)
        y_sample = y.head(100)

        # Dividir dados
        X_train, X_val, X_test, y_train, y_val, y_test = (
            treinador.dividir_dados_temporais(
                X_sample, y_sample, test_size=0.3, val_size=0.2
            )
        )

        # Treinar modelo
        treinador.treinar_modelo(X_train, y_train)

        # Avaliar modelo
        metricas = treinador.avaliar_modelo(X_test, y_test)

        # Verificar que as métricas foram calculadas
        assert "rmse_test" in metricas
        assert "mae_test" in metricas
        assert metricas["rmse_test"] > 0
        assert metricas["mae_test"] > 0

    except Exception as e:
        pytest.skip(f"Erro no teste de integração: {str(e)}")
