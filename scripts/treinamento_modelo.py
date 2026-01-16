"""
Módulo de treinamento do modelo XGBoost para previsão de demanda.

Este módulo implementa o carregamento de dados da camada Gold,
configuração de hiperparâmetros do XGBoost e divisão dos dados
em conjuntos de treino, validação e teste.
"""

import pandas as pd
import numpy as np
import xgboost as xgb
from sklearn.model_selection import train_test_split, TimeSeriesSplit, cross_val_score
from sklearn.metrics import mean_squared_error, mean_absolute_error, r2_score
import pickle
import os
from datetime import datetime
import logging
import json
from scripts.persistencia_modelo import GerenciadorPersistenciaModelo

# Configurar logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class TreinadorModeloXGBoost:
    """
    Classe responsável pelo treinamento do modelo XGBoost para previsão de demanda.
    """

    def __init__(self, caminho_dados_gold="dados/gold", caminho_modelos="modelos"):
        """
        Inicializa o treinador do modelo.

        Args:
            caminho_dados_gold (str): Caminho para a pasta de dados Gold
            caminho_modelos (str): Caminho para salvar os modelos treinados
        """
        self.caminho_dados_gold = caminho_dados_gold
        self.caminho_modelos = caminho_modelos
        self.modelo = None
        self.features_utilizadas = None
        self.metricas_avaliacao = {}

        # Inicializar gerenciador de persistência
        self.gerenciador_persistencia = GerenciadorPersistenciaModelo(caminho_modelos)

        # Criar pasta de modelos se não existir
        os.makedirs(caminho_modelos, exist_ok=True)

        # Configuração de hiperparâmetros do XGBoost
        self.hiperparametros = {
            "objective": "reg:squarederror",
            "max_depth": 6,
            "learning_rate": 0.1,
            "n_estimators": 100,
            "subsample": 0.8,
            "colsample_bytree": 0.8,
            "random_state": 42,
            "n_jobs": -1,
            "verbosity": 1,
        }

    def carregar_dados_gold(self, arquivo_features="ml_features_completo.csv"):
        """
        Carrega os dados da camada Gold para treinamento.

        Args:
            arquivo_features (str): Nome do arquivo de features na camada Gold

        Returns:
            pd.DataFrame: DataFrame com os dados carregados
        """
        caminho_arquivo = os.path.join(self.caminho_dados_gold, arquivo_features)

        if not os.path.exists(caminho_arquivo):
            raise FileNotFoundError(f"Arquivo não encontrado: {caminho_arquivo}")

        logger.info(f"Carregando dados de: {caminho_arquivo}")
        dados = pd.read_csv(caminho_arquivo)

        # Converter coluna de data para datetime
        dados["data"] = pd.to_datetime(dados["data"])

        # Ordenar por data para garantir ordem cronológica
        dados = dados.sort_values("data").reset_index(drop=True)

        logger.info(
            f"Dados carregados: {len(dados)} registros, {len(dados.columns)} colunas"
        )

        return dados

    def preparar_features_target(self, dados, target_col="demanda_total"):
        """
        Prepara as features e variável target para treinamento.

        Args:
            dados (pd.DataFrame): DataFrame com os dados
            target_col (str): Nome da coluna target

        Returns:
            tuple: (X, y) onde X são as features e y é o target
        """
        # Colunas que não devem ser usadas como features
        colunas_excluir = [
            "data",  # Data não deve ser feature direta
            target_col,  # Variável target
            "receita_total",  # Derivada da demanda
            "margem",  # Derivada da demanda e custos
            "margem_percentual",  # Derivada da demanda e custos
        ]

        # Remover colunas que contêm informação futura (lag negativo)
        colunas_excluir.extend([col for col in dados.columns if "lag_-" in col])

        # Selecionar features
        features_disponiveis = [
            col for col in dados.columns if col not in colunas_excluir
        ]

        # Remover linhas com valores NaN (principalmente devido aos lags)
        dados_limpos = dados.dropna()

        X = dados_limpos[features_disponiveis]
        y = dados_limpos[target_col]

        self.features_utilizadas = features_disponiveis

        logger.info(f"Features preparadas: {len(features_disponiveis)} features")
        logger.info(f"Registros após limpeza: {len(dados_limpos)}")

        return X, y

    def dividir_dados_temporais(self, X, y, test_size=0.2, val_size=0.2):
        """
        Divide os dados em treino, validação e teste respeitando a ordem temporal.

        Args:
            X (pd.DataFrame): Features
            y (pd.Series): Target
            test_size (float): Proporção dos dados para teste
            val_size (float): Proporção dos dados de treino para validação

        Returns:
            tuple: (X_train, X_val, X_test, y_train, y_val, y_test)
        """
        n_total = len(X)
        n_test = int(n_total * test_size)
        n_train_val = n_total - n_test
        n_val = int(n_train_val * val_size)
        n_train = n_train_val - n_val

        # Divisão temporal: treino -> validação -> teste
        X_train = X.iloc[:n_train]
        y_train = y.iloc[:n_train]

        X_val = X.iloc[n_train : n_train + n_val]
        y_val = y.iloc[n_train : n_train + n_val]

        X_test = X.iloc[n_train + n_val :]
        y_test = y.iloc[n_train + n_val :]

        logger.info(f"Divisão dos dados:")
        logger.info(
            f"  Treino: {len(X_train)} registros ({len(X_train)/n_total*100:.1f}%)"
        )
        logger.info(
            f"  Validação: {len(X_val)} registros ({len(X_val)/n_total*100:.1f}%)"
        )
        logger.info(
            f"  Teste: {len(X_test)} registros ({len(X_test)/n_total*100:.1f}%)"
        )

        return X_train, X_val, X_test, y_train, y_val, y_test

    def treinar_modelo(self, X_train, y_train, X_val=None, y_val=None):
        """
        Treina o modelo XGBoost.

        Args:
            X_train (pd.DataFrame): Features de treino
            y_train (pd.Series): Target de treino
            X_val (pd.DataFrame, optional): Features de validação
            y_val (pd.Series, optional): Target de validação

        Returns:
            xgb.XGBRegressor: Modelo treinado
        """
        logger.info("Iniciando treinamento do modelo XGBoost")

        # Criar modelo com hiperparâmetros configurados
        self.modelo = xgb.XGBRegressor(**self.hiperparametros)

        # Configurar early stopping se dados de validação estiverem disponíveis
        eval_set = None
        if X_val is not None and y_val is not None:
            eval_set = [(X_train, y_train), (X_val, y_val)]

        # Treinar modelo
        if eval_set:
            # Para versões mais recentes do XGBoost
            self.modelo.fit(
                X_train,
                y_train,
                eval_set=eval_set,
                verbose=False,
            )
        else:
            self.modelo.fit(X_train, y_train, verbose=False)

        logger.info("Treinamento concluído")

        return self.modelo

    def calcular_rmse(self, y_true, y_pred):
        """
        Calcula o Root Mean Square Error (RMSE).

        Args:
            y_true (array-like): Valores reais
            y_pred (array-like): Valores preditos

        Returns:
            float: Valor do RMSE
        """
        return np.sqrt(mean_squared_error(y_true, y_pred))

    def calcular_mae(self, y_true, y_pred):
        """
        Calcula o Mean Absolute Error (MAE).

        Args:
            y_true (array-like): Valores reais
            y_pred (array-like): Valores preditos

        Returns:
            float: Valor do MAE
        """
        return mean_absolute_error(y_true, y_pred)

    def calcular_metricas_completas(self, y_true, y_pred):
        """
        Calcula um conjunto completo de métricas de avaliação.

        Args:
            y_true (array-like): Valores reais
            y_pred (array-like): Valores preditos

        Returns:
            dict: Dicionário com todas as métricas calculadas
        """
        metricas = {
            "rmse": float(self.calcular_rmse(y_true, y_pred)),
            "mae": float(self.calcular_mae(y_true, y_pred)),
            "r2": float(r2_score(y_true, y_pred)),
            "mse": float(mean_squared_error(y_true, y_pred)),
            "mape": float(
                np.mean(np.abs((y_true - y_pred) / y_true)) * 100
            ),  # Mean Absolute Percentage Error
            "media_residuos": float(np.mean(y_true - y_pred)),
            "std_residuos": float(np.std(y_true - y_pred)),
        }
        return metricas

    def validacao_cruzada_temporal(self, X, y, n_splits=5):
        """
        Implementa validação cruzada respeitando a ordem temporal dos dados.

        Args:
            X (pd.DataFrame): Features
            y (pd.Series): Target
            n_splits (int): Número de divisões para validação cruzada

        Returns:
            dict: Resultados da validação cruzada
        """
        logger.info(f"Iniciando validação cruzada temporal com {n_splits} divisões")

        # Usar TimeSeriesSplit para manter ordem temporal
        tscv = TimeSeriesSplit(n_splits=n_splits)

        # Listas para armazenar métricas de cada fold
        rmse_scores = []
        mae_scores = []
        r2_scores = []

        fold_results = []

        for fold, (train_idx, val_idx) in enumerate(tscv.split(X)):
            logger.info(f"Processando fold {fold + 1}/{n_splits}")

            # Dividir dados
            X_train_fold = X.iloc[train_idx]
            y_train_fold = y.iloc[train_idx]
            X_val_fold = X.iloc[val_idx]
            y_val_fold = y.iloc[val_idx]

            # Treinar modelo temporário para este fold
            modelo_fold = xgb.XGBRegressor(**self.hiperparametros)
            modelo_fold.fit(X_train_fold, y_train_fold, verbose=False)

            # Fazer previsões
            y_pred_fold = modelo_fold.predict(X_val_fold)

            # Calcular métricas
            metricas_fold = self.calcular_metricas_completas(y_val_fold, y_pred_fold)

            # Armazenar resultados
            rmse_scores.append(metricas_fold["rmse"])
            mae_scores.append(metricas_fold["mae"])
            r2_scores.append(metricas_fold["r2"])

            fold_results.append(
                {
                    "fold": fold + 1,
                    "train_size": len(X_train_fold),
                    "val_size": len(X_val_fold),
                    "metricas": metricas_fold,
                }
            )

        # Calcular estatísticas da validação cruzada
        resultados_cv = {
            "n_splits": n_splits,
            "rmse_mean": float(np.mean(rmse_scores)),
            "rmse_std": float(np.std(rmse_scores)),
            "mae_mean": float(np.mean(mae_scores)),
            "mae_std": float(np.std(mae_scores)),
            "r2_mean": float(np.mean(r2_scores)),
            "r2_std": float(np.std(r2_scores)),
            "fold_results": fold_results,
        }

        logger.info("Validação cruzada concluída:")
        logger.info(
            f"  RMSE: {resultados_cv['rmse_mean']:.2f} ± {resultados_cv['rmse_std']:.2f}"
        )
        logger.info(
            f"  MAE: {resultados_cv['mae_mean']:.2f} ± {resultados_cv['mae_std']:.2f}"
        )
        logger.info(
            f"  R²: {resultados_cv['r2_mean']:.3f} ± {resultados_cv['r2_std']:.3f}"
        )

        return resultados_cv

    def gerar_relatorio_performance(
        self,
        X_test,
        y_test,
        X_val=None,
        y_val=None,
        resultados_cv=None,
        salvar_arquivo=True,
    ):
        """
        Gera um relatório completo de performance do modelo.

        Args:
            X_test (pd.DataFrame): Features de teste
            y_test (pd.Series): Target de teste
            X_val (pd.DataFrame, optional): Features de validação
            y_val (pd.Series, optional): Target de validação
            resultados_cv (dict, optional): Resultados da validação cruzada
            salvar_arquivo (bool): Se deve salvar o relatório em arquivo

        Returns:
            dict: Relatório completo de performance
        """
        if self.modelo is None:
            raise ValueError("Modelo não foi treinado ainda")

        logger.info("Gerando relatório de performance do modelo")

        # Previsões no conjunto de teste
        y_pred_test = self.modelo.predict(X_test)
        metricas_teste = self.calcular_metricas_completas(y_test, y_pred_test)

        # Estrutura do relatório
        relatorio = {
            "informacoes_modelo": {
                "algoritmo": "XGBoost",
                "hiperparametros": self.hiperparametros,
                "features_utilizadas": self.features_utilizadas,
                "num_features": (
                    len(self.features_utilizadas) if self.features_utilizadas else 0
                ),
                "data_treinamento": datetime.now().isoformat(),
            },
            "dados_treinamento": {"tamanho_teste": len(X_test)},
            "metricas_teste": metricas_teste,
        }

        # Adicionar métricas de validação se disponível
        if X_val is not None and y_val is not None:
            y_pred_val = self.modelo.predict(X_val)
            metricas_val = self.calcular_metricas_completas(y_val, y_pred_val)
            relatorio["metricas_validacao"] = metricas_val
            relatorio["dados_treinamento"]["tamanho_validacao"] = len(X_val)

        # Adicionar resultados da validação cruzada se disponível
        if resultados_cv is not None:
            relatorio["validacao_cruzada"] = resultados_cv

        # Análise de importância das features
        if hasattr(self.modelo, "feature_importances_"):
            importancias = dict(
                zip(
                    self.features_utilizadas,
                    [float(x) for x in self.modelo.feature_importances_],
                )
            )
            # Ordenar por importância
            importancias_ordenadas = dict(
                sorted(importancias.items(), key=lambda x: x[1], reverse=True)
            )
            relatorio["importancia_features"] = importancias_ordenadas

        # Análise de resíduos
        residuos_teste = y_test - y_pred_test
        relatorio["analise_residuos"] = {
            "media_residuos": float(np.mean(residuos_teste)),
            "std_residuos": float(np.std(residuos_teste)),
            "min_residuo": float(np.min(residuos_teste)),
            "max_residuo": float(np.max(residuos_teste)),
            "percentil_25": float(np.percentile(residuos_teste, 25)),
            "percentil_75": float(np.percentile(residuos_teste, 75)),
        }

        # Salvar relatório em arquivo se solicitado
        if salvar_arquivo:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            nome_arquivo = f"relatorio_performance_{timestamp}.json"
            caminho_arquivo = os.path.join(self.caminho_modelos, nome_arquivo)

            with open(caminho_arquivo, "w", encoding="utf-8") as f:
                json.dump(relatorio, f, indent=2, ensure_ascii=False)

            logger.info(f"Relatório salvo em: {caminho_arquivo}")
            relatorio["caminho_relatorio"] = caminho_arquivo

        # Log das principais métricas
        logger.info("=== RELATÓRIO DE PERFORMANCE ===")
        logger.info(f"Métricas de Teste:")
        logger.info(f"  RMSE: {metricas_teste['rmse']:.2f}")
        logger.info(f"  MAE: {metricas_teste['mae']:.2f}")
        logger.info(f"  R²: {metricas_teste['r2']:.3f}")
        logger.info(f"  MAPE: {metricas_teste['mape']:.2f}%")

        if resultados_cv:
            logger.info(f"Validação Cruzada:")
            logger.info(
                f"  RMSE: {resultados_cv['rmse_mean']:.2f} ± {resultados_cv['rmse_std']:.2f}"
            )
            logger.info(
                f"  MAE: {resultados_cv['mae_mean']:.2f} ± {resultados_cv['mae_std']:.2f}"
            )

        return relatorio

    def avaliar_modelo(self, X_test, y_test, X_val=None, y_val=None):
        """
        Avalia o modelo calculando métricas RMSE e MAE.

        Args:
            X_test (pd.DataFrame): Features de teste
            y_test (pd.Series): Target de teste
            X_val (pd.DataFrame, optional): Features de validação
            y_val (pd.Series, optional): Target de validação

        Returns:
            dict: Dicionário com as métricas calculadas
        """
        if self.modelo is None:
            raise ValueError("Modelo não foi treinado ainda")

        # Previsões no conjunto de teste
        y_pred_test = self.modelo.predict(X_test)

        # Calcular métricas de teste usando as novas funções
        rmse_test = self.calcular_rmse(y_test, y_pred_test)
        mae_test = self.calcular_mae(y_test, y_pred_test)

        self.metricas_avaliacao = {"rmse_test": rmse_test, "mae_test": mae_test}

        # Calcular métricas de validação se disponível
        if X_val is not None and y_val is not None:
            y_pred_val = self.modelo.predict(X_val)
            rmse_val = self.calcular_rmse(y_val, y_pred_val)
            mae_val = self.calcular_mae(y_val, y_pred_val)

            self.metricas_avaliacao.update({"rmse_val": rmse_val, "mae_val": mae_val})

        logger.info("Métricas de avaliação:")
        for metrica, valor in self.metricas_avaliacao.items():
            logger.info(f"  {metrica.upper()}: {valor:.2f}")

        return self.metricas_avaliacao

    def salvar_modelo_versionado(self, descricao=None):
        """
        Salva o modelo treinado usando o sistema de versionamento.

        Args:
            descricao (str, optional): Descrição da versão do modelo

        Returns:
            tuple: (caminho_arquivo, id_versao)
        """
        if self.modelo is None:
            raise ValueError("Modelo não foi treinado ainda")

        # Preparar dados do modelo
        dados_modelo = {
            "modelo": self.modelo,
            "features_utilizadas": self.features_utilizadas,
            "hiperparametros": self.hiperparametros,
            "metricas_avaliacao": self.metricas_avaliacao,
            "data_treinamento": datetime.now().isoformat(),
        }

        # Salvar usando o gerenciador de persistência
        caminho_arquivo, id_versao = (
            self.gerenciador_persistencia.salvar_modelo_versionado(
                dados_modelo, descricao=descricao
            )
        )

        logger.info(f"Modelo salvo com versionamento:")
        logger.info(f"  Versão: {id_versao}")
        logger.info(f"  Arquivo: {caminho_arquivo}")

        return caminho_arquivo, id_versao

    def carregar_modelo_versionado(self, id_versao=None):
        """
        Carrega um modelo usando o sistema de versionamento.

        Args:
            id_versao (str, optional): ID da versão específica. Se None, carrega a mais recente.

        Returns:
            dict: Dados do modelo carregado
        """
        if id_versao is None:
            dados_modelo = self.gerenciador_persistencia.carregar_modelo_mais_recente()
        else:
            dados_modelo = self.gerenciador_persistencia.carregar_modelo_por_versao(
                id_versao
            )

        # Atualizar atributos da classe
        self.modelo = dados_modelo["modelo"]
        self.features_utilizadas = dados_modelo["features_utilizadas"]
        self.hiperparametros = dados_modelo["hiperparametros"]
        self.metricas_avaliacao = dados_modelo["metricas_avaliacao"]

        logger.info("Modelo carregado com sistema de versionamento")

        return dados_modelo

    def listar_versoes_modelo(self):
        """
        Lista todas as versões disponíveis do modelo.

        Returns:
            List[Dict]: Lista de informações das versões
        """
        return self.gerenciador_persistencia.listar_todas_versoes()

    def validar_integridade_modelos(self):
        """
        Valida a integridade de todos os modelos salvos.

        Returns:
            Dict: Resultado da validação
        """
        return self.gerenciador_persistencia.validar_integridade_todas_versoes()

    def salvar_modelo(self, nome_arquivo=None):
        """
        Salva o modelo treinado em arquivo (método legado - mantido para compatibilidade).

        Args:
            nome_arquivo (str, optional): Nome do arquivo. Se None, usa timestamp.

        Returns:
            str: Caminho do arquivo salvo
        """
        logger.warning(
            "Método salvar_modelo() é legado. Use salvar_modelo_versionado() para melhor controle."
        )

        if self.modelo is None:
            raise ValueError("Modelo não foi treinado ainda")

        if nome_arquivo is None:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            nome_arquivo = f"xgboost_demanda_{timestamp}.pkl"

        caminho_arquivo = os.path.join(self.caminho_modelos, nome_arquivo)

        # Salvar modelo e metadados
        dados_modelo = {
            "modelo": self.modelo,
            "features_utilizadas": self.features_utilizadas,
            "hiperparametros": self.hiperparametros,
            "metricas_avaliacao": self.metricas_avaliacao,
            "data_treinamento": datetime.now().isoformat(),
        }

        with open(caminho_arquivo, "wb") as f:
            pickle.dump(dados_modelo, f)

        logger.info(f"Modelo salvo em: {caminho_arquivo}")

        return caminho_arquivo

    def carregar_modelo(self, caminho_arquivo):
        """
        Carrega um modelo salvo anteriormente.

        Args:
            caminho_arquivo (str): Caminho para o arquivo do modelo

        Returns:
            dict: Dados do modelo carregado
        """
        if not os.path.exists(caminho_arquivo):
            raise FileNotFoundError(f"Arquivo não encontrado: {caminho_arquivo}")

        with open(caminho_arquivo, "rb") as f:
            dados_modelo = pickle.load(f)

        self.modelo = dados_modelo["modelo"]
        self.features_utilizadas = dados_modelo["features_utilizadas"]
        self.hiperparametros = dados_modelo["hiperparametros"]
        self.metricas_avaliacao = dados_modelo["metricas_avaliacao"]

        logger.info(f"Modelo carregado de: {caminho_arquivo}")

        return dados_modelo

    def pipeline_treinamento_completo(
        self,
        arquivo_features="ml_features_completo.csv",
        incluir_validacao_cruzada=True,
    ):
        """
        Executa o pipeline completo de treinamento com avaliação avançada.

        Args:
            arquivo_features (str): Nome do arquivo de features
            incluir_validacao_cruzada (bool): Se deve executar validação cruzada

        Returns:
            dict: Resultados do treinamento
        """
        logger.info("=== Iniciando Pipeline de Treinamento Completo ===")

        # 1. Carregar dados
        dados = self.carregar_dados_gold(arquivo_features)

        # 2. Preparar features e target
        X, y = self.preparar_features_target(dados)

        # 3. Dividir dados
        X_train, X_val, X_test, y_train, y_val, y_test = self.dividir_dados_temporais(
            X, y
        )

        # 4. Executar validação cruzada se solicitado
        resultados_cv = None
        if incluir_validacao_cruzada:
            # Usar apenas dados de treino + validação para CV
            X_train_cv = pd.concat([X_train, X_val])
            y_train_cv = pd.concat([y_train, y_val])
            resultados_cv = self.validacao_cruzada_temporal(X_train_cv, y_train_cv)

        # 5. Treinar modelo final
        self.treinar_modelo(X_train, y_train, X_val, y_val)

        # 6. Avaliar modelo
        metricas = self.avaliar_modelo(X_test, y_test, X_val, y_val)

        # 7. Gerar relatório de performance completo
        relatorio_performance = self.gerar_relatorio_performance(
            X_test, y_test, X_val, y_val, resultados_cv
        )

        # 8. Salvar modelo com versionamento
        caminho_modelo, id_versao = self.salvar_modelo_versionado(
            descricao="Modelo treinado via pipeline completo"
        )

        resultados = {
            "modelo_treinado": self.modelo,
            "metricas": metricas,
            "relatorio_performance": relatorio_performance,
            "validacao_cruzada": resultados_cv,
            "caminho_modelo": caminho_modelo,
            "id_versao": id_versao,
            "features_utilizadas": self.features_utilizadas,
            "tamanho_dados": {
                "treino": len(X_train),
                "validacao": len(X_val),
                "teste": len(X_test),
            },
        }

        logger.info("=== Pipeline de Treinamento Concluído ===")

        return resultados


def main():
    """
    Função principal para executar o treinamento do modelo.
    """
    try:
        # Criar instância do treinador
        treinador = TreinadorModeloXGBoost()

        # Executar pipeline completo
        resultados = treinador.pipeline_treinamento_completo()

        print("\n=== RESULTADOS DO TREINAMENTO ===")
        print(f"Modelo salvo em: {resultados['caminho_modelo']}")
        print(f"Features utilizadas: {len(resultados['features_utilizadas'])}")

        print("\nMétricas de avaliação:")
        for metrica, valor in resultados["metricas"].items():
            print(f"  {metrica.upper()}: {valor:.2f}")

        # Mostrar resultados da validação cruzada se disponível
        if resultados.get("validacao_cruzada"):
            cv = resultados["validacao_cruzada"]
            print(f"\nValidação Cruzada ({cv['n_splits']} folds):")
            print(f"  RMSE: {cv['rmse_mean']:.2f} ± {cv['rmse_std']:.2f}")
            print(f"  MAE: {cv['mae_mean']:.2f} ± {cv['mae_std']:.2f}")
            print(f"  R²: {cv['r2_mean']:.3f} ± {cv['r2_std']:.3f}")

        print("\nTamanho dos conjuntos:")
        for conjunto, tamanho in resultados["tamanho_dados"].items():
            print(f"  {conjunto.capitalize()}: {tamanho} registros")

        # Mostrar informações do relatório de performance
        if "relatorio_performance" in resultados:
            relatorio = resultados["relatorio_performance"]
            if "caminho_relatorio" in relatorio:
                print(
                    f"\nRelatório de performance salvo em: {relatorio['caminho_relatorio']}"
                )

    except Exception as e:
        logger.error(f"Erro durante o treinamento: {str(e)}")
        raise


if __name__ == "__main__":
    main()
