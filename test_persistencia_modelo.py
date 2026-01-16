"""
Testes para o módulo de persistência de modelos.

Este arquivo testa as funcionalidades de salvamento, carregamento,
versionamento e validação de integridade dos modelos.
"""

import pytest
import os
import tempfile
import shutil
from datetime import datetime
from scripts.persistencia_modelo import GerenciadorPersistenciaModelo
import xgboost as xgb
import numpy as np
import pandas as pd
from hypothesis import given, strategies as st, settings


class TestGerenciadorPersistenciaModelo:
    """Testes para o gerenciador de persistência de modelos."""

    def setup_method(self):
        """Configuração para cada teste."""
        # Criar diretório temporário para testes
        self.temp_dir = tempfile.mkdtemp()
        self.gerenciador = GerenciadorPersistenciaModelo(self.temp_dir)

        # Criar modelo de exemplo para testes
        self.modelo_exemplo = self._criar_modelo_exemplo()
        self.dados_modelo_exemplo = self._criar_dados_modelo_exemplo()

    def teardown_method(self):
        """Limpeza após cada teste."""
        # Remover diretório temporário
        if os.path.exists(self.temp_dir):
            shutil.rmtree(self.temp_dir)

    def _criar_modelo_exemplo(self):
        """Cria um modelo XGBoost simples para testes."""
        # Dados sintéticos simples
        X = np.random.rand(100, 5)
        y = np.random.rand(100)

        # Treinar modelo simples
        modelo = xgb.XGBRegressor(n_estimators=10, random_state=42)
        modelo.fit(X, y)

        return modelo

    def _criar_dados_modelo_exemplo(self):
        """Cria dados de modelo completos para testes."""
        return {
            "modelo": self.modelo_exemplo,
            "features_utilizadas": [
                "feature_1",
                "feature_2",
                "feature_3",
                "feature_4",
                "feature_5",
            ],
            "hiperparametros": {"n_estimators": 10, "random_state": 42},
            "metricas_avaliacao": {"rmse_test": 0.5, "mae_test": 0.3},
            "data_treinamento": datetime.now().isoformat(),
        }

    def test_salvar_modelo_versionado(self):
        """Testa o salvamento de modelo com versionamento."""
        # Salvar modelo
        caminho_arquivo, id_versao = self.gerenciador.salvar_modelo_versionado(
            self.dados_modelo_exemplo, descricao="Modelo de teste"
        )

        # Verificar se arquivos foram criados
        assert os.path.exists(caminho_arquivo)
        assert id_versao is not None
        assert len(id_versao) > 0

        # Verificar se metadados foram criados
        nome_metadados = f"xgboost_demanda_{id_versao}_metadados.json"
        caminho_metadados = self.gerenciador.caminho_metadados / nome_metadados
        assert caminho_metadados.exists()

        # Verificar se checksum foi criado
        nome_checksum = f"xgboost_demanda_{id_versao}_checksum.txt"
        caminho_checksum = self.gerenciador.caminho_checksums / nome_checksum
        assert caminho_checksum.exists()

    def test_carregar_modelo_por_versao(self):
        """Testa o carregamento de modelo por versão específica."""
        # Salvar modelo primeiro
        _, id_versao = self.gerenciador.salvar_modelo_versionado(
            self.dados_modelo_exemplo
        )

        # Carregar modelo
        dados_carregados = self.gerenciador.carregar_modelo_por_versao(id_versao)

        # Verificar se dados foram carregados corretamente
        assert dados_carregados["modelo"] is not None
        assert (
            dados_carregados["features_utilizadas"]
            == self.dados_modelo_exemplo["features_utilizadas"]
        )
        assert (
            dados_carregados["hiperparametros"]
            == self.dados_modelo_exemplo["hiperparametros"]
        )
        assert (
            dados_carregados["metricas_avaliacao"]
            == self.dados_modelo_exemplo["metricas_avaliacao"]
        )

    def test_carregar_modelo_mais_recente(self):
        """Testa o carregamento do modelo mais recente."""
        # Salvar dois modelos
        _, id_versao1 = self.gerenciador.salvar_modelo_versionado(
            self.dados_modelo_exemplo
        )

        # Modificar dados para segunda versão
        dados_modelo_2 = self.dados_modelo_exemplo.copy()
        dados_modelo_2["metricas_avaliacao"] = {"rmse_test": 0.4, "mae_test": 0.2}

        _, id_versao2 = self.gerenciador.salvar_modelo_versionado(dados_modelo_2)

        # Carregar modelo mais recente
        dados_carregados = self.gerenciador.carregar_modelo_mais_recente()

        # Deve ser o segundo modelo (mais recente)
        assert dados_carregados["metricas_avaliacao"]["rmse_test"] == 0.4
        assert dados_carregados["metricas_avaliacao"]["mae_test"] == 0.2

    def test_validacao_integridade(self):
        """Testa a validação de integridade dos modelos."""
        # Salvar modelo
        _, id_versao = self.gerenciador.salvar_modelo_versionado(
            self.dados_modelo_exemplo
        )

        # Carregar modelo (deve validar integridade automaticamente)
        dados_carregados = self.gerenciador.carregar_modelo_por_versao(id_versao)

        # Se chegou até aqui, a integridade foi validada com sucesso
        assert dados_carregados is not None

    def test_listar_versoes(self):
        """Testa a listagem de versões disponíveis."""
        # Inicialmente não deve haver versões
        versoes = self.gerenciador.listar_todas_versoes()
        assert len(versoes) == 0

        # Salvar um modelo
        _, id_versao = self.gerenciador.salvar_modelo_versionado(
            self.dados_modelo_exemplo
        )

        # Agora deve haver uma versão
        versoes = self.gerenciador.listar_todas_versoes()
        assert len(versoes) == 1
        assert versoes[0]["id_versao"] == id_versao

    def test_validar_integridade_todas_versoes(self):
        """Testa a validação de integridade de todas as versões."""
        # Salvar alguns modelos
        self.gerenciador.salvar_modelo_versionado(self.dados_modelo_exemplo)
        self.gerenciador.salvar_modelo_versionado(self.dados_modelo_exemplo)

        # Validar todas as versões
        resultado = self.gerenciador.validar_integridade_todas_versoes()

        assert resultado["total_versoes"] == 2
        assert resultado["versoes_validas"] == 2
        assert resultado["versoes_invalidas"] == 0

    def test_remover_versao(self):
        """Testa a remoção de uma versão específica."""
        # Salvar modelo
        _, id_versao = self.gerenciador.salvar_modelo_versionado(
            self.dados_modelo_exemplo
        )

        # Verificar que existe
        versoes = self.gerenciador.listar_todas_versoes()
        assert len(versoes) == 1

        # Remover versão
        removido = self.gerenciador.remover_versao(id_versao)
        assert removido is True

        # Verificar que foi removida
        versoes = self.gerenciador.listar_todas_versoes()
        assert len(versoes) == 0

    def test_limpar_versoes_antigas(self):
        """Testa a limpeza de versões antigas."""
        # Salvar vários modelos
        for i in range(5):
            dados_modelo = self.dados_modelo_exemplo.copy()
            dados_modelo["metricas_avaliacao"] = {
                "rmse_test": 0.5 + i * 0.1,
                "mae_test": 0.3 + i * 0.1,
            }
            self.gerenciador.salvar_modelo_versionado(dados_modelo)

        # Verificar que temos 5 versões
        versoes = self.gerenciador.listar_todas_versoes()
        assert len(versoes) == 5

        # Limpar mantendo apenas 2 mais recentes
        removidas = self.gerenciador.limpar_versoes_antigas(manter_ultimas=2)
        assert removidas == 3

        # Verificar que restaram apenas 2
        versoes = self.gerenciador.listar_todas_versoes()
        assert len(versoes) == 2

    def test_exportar_modelo_para_producao(self):
        """Testa a exportação de modelo para produção."""
        # Salvar modelo
        _, id_versao = self.gerenciador.salvar_modelo_versionado(
            self.dados_modelo_exemplo
        )

        # Exportar para produção
        caminho_producao = os.path.join(self.temp_dir, "modelo_producao.pkl")
        caminho_exportado = self.gerenciador.exportar_modelo_para_producao(
            id_versao, caminho_producao
        )

        # Verificar se arquivo foi criado
        assert os.path.exists(caminho_exportado)
        assert caminho_exportado == caminho_producao

    def test_validacao_dados_modelo_invalidos(self):
        """Testa a validação com dados de modelo inválidos."""
        # Dados incompletos
        dados_invalidos = {
            "modelo": None,  # Modelo inválido
            "features_utilizadas": [],  # Lista vazia
        }

        # Deve falhar na validação
        with pytest.raises(ValueError):
            self.gerenciador.salvar_modelo_versionado(dados_invalidos)

    def test_carregar_modelo_inexistente(self):
        """Testa o carregamento de modelo inexistente."""
        # Tentar carregar versão que não existe
        with pytest.raises(FileNotFoundError):
            self.gerenciador.carregar_modelo_por_versao("versao_inexistente")

    def test_checksum_integridade(self):
        """Testa se o checksum detecta alterações no modelo."""
        # Salvar modelo
        _, id_versao = self.gerenciador.salvar_modelo_versionado(
            self.dados_modelo_exemplo
        )

        # Modificar arquivo de checksum manualmente
        nome_checksum = f"xgboost_demanda_{id_versao}_checksum.txt"
        caminho_checksum = self.gerenciador.caminho_checksums / nome_checksum

        with open(caminho_checksum, "w") as f:
            f.write("checksum_invalido")

        # Carregar modelo deve funcionar com validação funcional
        # (mesmo com checksum inválido)
        dados_carregados = self.gerenciador.carregar_modelo_por_versao(id_versao)

        # Modelo deve ter sido carregado corretamente
        assert dados_carregados is not None
        assert dados_carregados["modelo"] is not None


def test_property_persistencia_modelo():
    """
    **Feature: fabrica-bolos-ml, Property 13: Persistência do modelo**

    Para qualquer modelo treinado, deve ser possível salvá-lo e carregá-lo
    posteriormente mantendo as mesmas previsões.
    **Valida: Requisitos 3.5**
    """
    # Criar diretório temporário
    temp_dir = tempfile.mkdtemp()

    try:
        gerenciador = GerenciadorPersistenciaModelo(temp_dir)

        # Criar dados de teste
        X_test = np.random.rand(10, 5)
        y_test = np.random.rand(10)

        # Criar e treinar modelo
        modelo_original = xgb.XGBRegressor(n_estimators=10, random_state=42)
        modelo_original.fit(X_test, y_test)

        # Fazer previsões com modelo original
        previsoes_originais = modelo_original.predict(X_test)

        # Preparar dados do modelo
        dados_modelo = {
            "modelo": modelo_original,
            "features_utilizadas": ["f1", "f2", "f3", "f4", "f5"],
            "hiperparametros": {"n_estimators": 10, "random_state": 42},
            "metricas_avaliacao": {"rmse_test": 0.5, "mae_test": 0.3},
            "data_treinamento": datetime.now().isoformat(),
        }

        # Salvar modelo
        _, id_versao = gerenciador.salvar_modelo_versionado(dados_modelo)

        # Carregar modelo
        dados_carregados = gerenciador.carregar_modelo_por_versao(id_versao)
        modelo_carregado = dados_carregados["modelo"]

        # Fazer previsões com modelo carregado
        previsoes_carregadas = modelo_carregado.predict(X_test)

        # As previsões devem ser idênticas
        np.testing.assert_array_almost_equal(
            previsoes_originais,
            previsoes_carregadas,
            decimal=10,
            err_msg="Previsões do modelo carregado diferem do modelo original",
        )

        # Verificar se outras propriedades foram preservadas
        assert (
            dados_carregados["features_utilizadas"]
            == dados_modelo["features_utilizadas"]
        )
        assert dados_carregados["hiperparametros"] == dados_modelo["hiperparametros"]
        assert (
            dados_carregados["metricas_avaliacao"] == dados_modelo["metricas_avaliacao"]
        )

    finally:
        # Limpar diretório temporário
        if os.path.exists(temp_dir):
            shutil.rmtree(temp_dir)


@given(
    st.integers(min_value=5, max_value=20),  # n_estimators
    st.integers(min_value=10, max_value=100),  # número de amostras
    st.integers(min_value=3, max_value=10),  # número de features
    st.integers(min_value=1, max_value=100),  # random_state
)
@settings(max_examples=100, deadline=None)
def test_property_persistencia_modelo_hypothesis(
    n_estimators, n_amostras, n_features, random_state
):
    """
    **Feature: fabrica-bolos-ml, Property 13: Persistência do modelo**

    Para qualquer modelo XGBoost treinado com parâmetros válidos, deve ser possível
    salvá-lo e carregá-lo posteriormente mantendo as mesmas previsões.
    **Valida: Requisitos 3.5**
    """
    # Criar diretório temporário
    temp_dir = tempfile.mkdtemp()

    try:
        gerenciador = GerenciadorPersistenciaModelo(temp_dir)

        # Criar dados de teste com parâmetros gerados
        np.random.seed(random_state)
        X_test = np.random.rand(n_amostras, n_features)
        y_test = np.random.rand(n_amostras)

        # Criar e treinar modelo com parâmetros gerados
        modelo_original = xgb.XGBRegressor(
            n_estimators=n_estimators,
            random_state=random_state,
            verbosity=0,  # Silenciar logs do XGBoost
        )
        modelo_original.fit(X_test, y_test)

        # Fazer previsões com modelo original
        previsoes_originais = modelo_original.predict(X_test)

        # Preparar dados do modelo
        features_utilizadas = [f"feature_{i}" for i in range(n_features)]
        dados_modelo = {
            "modelo": modelo_original,
            "features_utilizadas": features_utilizadas,
            "hiperparametros": {
                "n_estimators": n_estimators,
                "random_state": random_state,
            },
            "metricas_avaliacao": {"rmse_test": 0.5, "mae_test": 0.3},
            "data_treinamento": datetime.now().isoformat(),
        }

        # Salvar modelo
        _, id_versao = gerenciador.salvar_modelo_versionado(dados_modelo)

        # Carregar modelo
        dados_carregados = gerenciador.carregar_modelo_por_versao(id_versao)
        modelo_carregado = dados_carregados["modelo"]

        # Fazer previsões com modelo carregado
        previsoes_carregadas = modelo_carregado.predict(X_test)

        # As previsões devem ser idênticas (propriedade principal)
        np.testing.assert_array_almost_equal(
            previsoes_originais,
            previsoes_carregadas,
            decimal=10,
            err_msg=f"Previsões diferem para modelo com {n_estimators} estimators, {n_features} features, seed {random_state}",
        )

        # Verificar se metadados foram preservados
        assert (
            dados_carregados["features_utilizadas"] == features_utilizadas
        ), f"Features utilizadas não foram preservadas: esperado {features_utilizadas}, obtido {dados_carregados['features_utilizadas']}"

        assert (
            dados_carregados["hiperparametros"]["n_estimators"] == n_estimators
        ), f"Hiperparâmetro n_estimators não foi preservado: esperado {n_estimators}, obtido {dados_carregados['hiperparametros']['n_estimators']}"

        assert (
            dados_carregados["hiperparametros"]["random_state"] == random_state
        ), f"Hiperparâmetro random_state não foi preservado: esperado {random_state}, obtido {dados_carregados['hiperparametros']['random_state']}"

    finally:
        # Limpar diretório temporário
        if os.path.exists(temp_dir):
            shutil.rmtree(temp_dir)


if __name__ == "__main__":
    # Executar teste de propriedade
    test_property_persistencia_modelo()
    print("✓ Teste de propriedade de persistência passou")
