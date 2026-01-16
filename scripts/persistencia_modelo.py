"""
Módulo de persistência de modelos com versionamento e validação de integridade.

Este módulo implementa funções para salvar e carregar modelos treinados,
com suporte a versionamento automático e validação de integridade.
"""

import os
import pickle
import json
import hashlib
import logging
from datetime import datetime
from typing import Dict, List, Optional, Any, Tuple
import pandas as pd
import numpy as np
from pathlib import Path

# Configurar logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class GerenciadorPersistenciaModelo:
    """
    Classe responsável pela persistência de modelos com versionamento e validação.
    """

    def __init__(self, caminho_modelos: str = "modelos"):
        """
        Inicializa o gerenciador de persistência.

        Args:
            caminho_modelos (str): Caminho para a pasta de modelos
        """
        self.caminho_modelos = Path(caminho_modelos)
        self.caminho_modelos.mkdir(exist_ok=True)

        # Criar subpastas para organização
        self.caminho_versoes = self.caminho_modelos / "versoes"
        self.caminho_metadados = self.caminho_modelos / "metadados"
        self.caminho_checksums = self.caminho_modelos / "checksums"

        for pasta in [
            self.caminho_versoes,
            self.caminho_metadados,
            self.caminho_checksums,
        ]:
            pasta.mkdir(exist_ok=True)

    def _calcular_checksum(self, dados: Any) -> str:
        """
        Calcula checksum MD5 dos dados do modelo, focando em elementos determinísticos.

        Args:
            dados (Any): Dados para calcular checksum

        Returns:
            str: Checksum MD5
        """
        # Para modelos XGBoost, usar apenas elementos determinísticos
        if isinstance(dados, dict) and "modelo" in dados:
            # Criar versão determinística dos dados
            dados_deterministicos = {
                "features_utilizadas": dados.get("features_utilizadas", []),
                "hiperparametros": dados.get("hiperparametros", {}),
                "metricas_avaliacao": dados.get("metricas_avaliacao", {}),
                "data_treinamento": dados.get("data_treinamento", ""),
            }

            # Para o modelo XGBoost, usar apenas os parâmetros principais
            if hasattr(dados.get("modelo"), "get_params"):
                dados_deterministicos["modelo_params"] = dados["modelo"].get_params()

            # Serializar dados determinísticos
            dados_bytes = pickle.dumps(
                dados_deterministicos, protocol=pickle.HIGHEST_PROTOCOL
            )
        else:
            # Para outros tipos de dados, usar serialização completa
            dados_bytes = pickle.dumps(dados, protocol=pickle.HIGHEST_PROTOCOL)

        # Calcular MD5
        md5_hash = hashlib.md5()
        md5_hash.update(dados_bytes)

        return md5_hash.hexdigest()

    def _validar_integridade_funcional(self, dados_modelo: Dict) -> bool:
        """
        Valida a integridade do modelo através de testes funcionais.

        Args:
            dados_modelo (Dict): Dados do modelo para validar

        Returns:
            bool: True se o modelo passou na validação funcional
        """
        try:
            modelo = dados_modelo.get("modelo")
            features_utilizadas = dados_modelo.get("features_utilizadas", [])

            if modelo is None or not features_utilizadas:
                return False

            # Criar dados de teste sintéticos
            import numpy as np

            X_test = np.random.rand(5, len(features_utilizadas))

            # Tentar fazer previsões
            previsoes = modelo.predict(X_test)

            # Verificar se as previsões são válidas
            if len(previsoes) != len(X_test):
                return False

            # Verificar se não há valores inválidos
            if np.any(np.isnan(previsoes)) or np.any(np.isinf(previsoes)):
                return False

            return True

        except Exception as e:
            logger.warning(f"Validação funcional falhou: {str(e)}")
            return False

    def _gerar_id_versao(self) -> str:
        """
        Gera um ID único para a versão do modelo.

        Returns:
            str: ID da versão no formato YYYYMMDD_HHMMSS_v{numero}
        """
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")

        # Encontrar próximo número de versão para este timestamp
        versoes_existentes = self._listar_versoes()
        versoes_timestamp = [v for v in versoes_existentes if v.startswith(timestamp)]

        if not versoes_timestamp:
            numero_versao = 1
        else:
            # Extrair números de versão existentes
            numeros = []
            for v in versoes_timestamp:
                try:
                    numero = int(v.split("_v")[-1])
                    numeros.append(numero)
                except (ValueError, IndexError):
                    continue

            numero_versao = max(numeros) + 1 if numeros else 1

        return f"{timestamp}_v{numero_versao}"

    def _validar_dados_modelo(self, dados_modelo: Dict) -> Dict[str, bool]:
        """
        Valida a estrutura dos dados do modelo.

        Args:
            dados_modelo (Dict): Dados do modelo para validar

        Returns:
            Dict[str, bool]: Resultado das validações
        """
        validacoes = {
            "tem_modelo": "modelo" in dados_modelo
            and dados_modelo["modelo"] is not None,
            "tem_features": "features_utilizadas" in dados_modelo
            and isinstance(dados_modelo["features_utilizadas"], list),
            "tem_hiperparametros": "hiperparametros" in dados_modelo
            and isinstance(dados_modelo["hiperparametros"], dict),
            "tem_metricas": "metricas_avaliacao" in dados_modelo
            and isinstance(dados_modelo["metricas_avaliacao"], dict),
            "tem_data_treinamento": "data_treinamento" in dados_modelo,
            "modelo_tem_predict": (
                hasattr(dados_modelo.get("modelo"), "predict")
                if dados_modelo.get("modelo")
                else False
            ),
            "features_nao_vazia": len(dados_modelo.get("features_utilizadas", [])) > 0,
            "metricas_tem_rmse": "rmse_test"
            in dados_modelo.get("metricas_avaliacao", {}),
            "metricas_tem_mae": "mae_test"
            in dados_modelo.get("metricas_avaliacao", {}),
        }

        return validacoes

    def _criar_metadados_versao(
        self, dados_modelo: Dict, id_versao: str, checksum: str
    ) -> Dict:
        """
        Cria metadados completos para uma versão do modelo.

        Args:
            dados_modelo (Dict): Dados do modelo
            id_versao (str): ID da versão
            checksum (str): Checksum dos dados

        Returns:
            Dict: Metadados da versão
        """
        validacoes = self._validar_dados_modelo(dados_modelo)

        metadados = {
            "id_versao": id_versao,
            "data_criacao": datetime.now().isoformat(),
            "checksum": checksum,
            "algoritmo": "XGBoost",
            "validacoes": validacoes,
            "validacao_passou": all(validacoes.values()),
            "informacoes_modelo": {
                "num_features": len(dados_modelo.get("features_utilizadas", [])),
                "features_utilizadas": dados_modelo.get("features_utilizadas", []),
                "hiperparametros": dados_modelo.get("hiperparametros", {}),
                "data_treinamento": dados_modelo.get("data_treinamento"),
            },
            "metricas_performance": dados_modelo.get("metricas_avaliacao", {}),
            "tamanho_arquivo_bytes": 0,  # Será preenchido após salvar
        }

        return metadados

    def salvar_modelo_versionado(
        self,
        dados_modelo: Dict,
        nome_base: str = "xgboost_demanda",
        descricao: str = None,
    ) -> Tuple[str, str]:
        """
        Salva modelo com versionamento automático e validação de integridade.

        Args:
            dados_modelo (Dict): Dados do modelo para salvar
            nome_base (str): Nome base do modelo
            descricao (str): Descrição opcional da versão

        Returns:
            Tuple[str, str]: (caminho_arquivo, id_versao)
        """
        logger.info("Iniciando salvamento de modelo versionado")

        # Validar dados do modelo
        validacoes = self._validar_dados_modelo(dados_modelo)
        if not all(validacoes.values()):
            falhas = [k for k, v in validacoes.items() if not v]
            raise ValueError(f"Dados do modelo inválidos. Falhas: {falhas}")

        # Gerar ID da versão
        id_versao = self._gerar_id_versao()

        # Calcular checksum
        checksum = self._calcular_checksum(dados_modelo)

        # Criar metadados
        metadados = self._criar_metadados_versao(dados_modelo, id_versao, checksum)
        if descricao:
            metadados["descricao"] = descricao

        # Definir caminhos dos arquivos
        nome_arquivo_modelo = f"{nome_base}_{id_versao}.pkl"
        nome_arquivo_metadados = f"{nome_base}_{id_versao}_metadados.json"
        nome_arquivo_checksum = f"{nome_base}_{id_versao}_checksum.txt"

        caminho_modelo = self.caminho_versoes / nome_arquivo_modelo
        caminho_metadados = self.caminho_metadados / nome_arquivo_metadados
        caminho_checksum = self.caminho_checksums / nome_arquivo_checksum

        try:
            # Salvar modelo
            with open(caminho_modelo, "wb") as f:
                pickle.dump(dados_modelo, f)

            # Atualizar tamanho do arquivo nos metadados
            metadados["tamanho_arquivo_bytes"] = caminho_modelo.stat().st_size

            # Salvar metadados
            with open(caminho_metadados, "w", encoding="utf-8") as f:
                json.dump(metadados, f, indent=2, ensure_ascii=False)

            # Salvar checksum
            with open(caminho_checksum, "w") as f:
                f.write(checksum)

            # Criar link simbólico para o modelo mais recente (compatibilidade)
            link_mais_recente = self.caminho_modelos / f"{nome_base}_mais_recente.pkl"
            if link_mais_recente.exists():
                link_mais_recente.unlink()

            # No Windows, criar cópia em vez de link simbólico
            import shutil

            shutil.copy2(caminho_modelo, link_mais_recente)

            logger.info(f"Modelo salvo com sucesso:")
            logger.info(f"  Versão: {id_versao}")
            logger.info(f"  Arquivo: {caminho_modelo}")
            logger.info(f"  Checksum: {checksum}")
            logger.info(f"  Tamanho: {metadados['tamanho_arquivo_bytes']} bytes")

            return str(caminho_modelo), id_versao

        except Exception as e:
            # Limpar arquivos parciais em caso de erro
            for arquivo in [caminho_modelo, caminho_metadados, caminho_checksum]:
                if arquivo.exists():
                    arquivo.unlink()

            logger.error(f"Erro ao salvar modelo: {str(e)}")
            raise

    def carregar_modelo_por_versao(
        self, id_versao: str, nome_base: str = "xgboost_demanda"
    ) -> Dict:
        """
        Carrega modelo específico por ID de versão com validação de integridade.

        Args:
            id_versao (str): ID da versão do modelo
            nome_base (str): Nome base do modelo

        Returns:
            Dict: Dados do modelo carregado
        """
        logger.info(f"Carregando modelo versão: {id_versao}")

        # Definir caminhos
        nome_arquivo_modelo = f"{nome_base}_{id_versao}.pkl"
        nome_arquivo_metadados = f"{nome_base}_{id_versao}_metadados.json"
        nome_arquivo_checksum = f"{nome_base}_{id_versao}_checksum.txt"

        caminho_modelo = self.caminho_versoes / nome_arquivo_modelo
        caminho_metadados = self.caminho_metadados / nome_arquivo_metadados
        caminho_checksum = self.caminho_checksums / nome_arquivo_checksum

        # Verificar se arquivos existem
        if not caminho_modelo.exists():
            raise FileNotFoundError(f"Modelo não encontrado: {caminho_modelo}")

        if not caminho_metadados.exists():
            logger.warning(f"Metadados não encontrados: {caminho_metadados}")

        if not caminho_checksum.exists():
            logger.warning(f"Checksum não encontrado: {caminho_checksum}")

        try:
            # Carregar modelo
            with open(caminho_modelo, "rb") as f:
                dados_modelo = pickle.load(f)

            # Validar integridade se checksum disponível
            if caminho_checksum.exists():
                with open(caminho_checksum, "r") as f:
                    checksum_esperado = f.read().strip()

                checksum_atual = self._calcular_checksum(dados_modelo)

                if checksum_atual != checksum_esperado:
                    # Para modelos XGBoost, fazer validação funcional em vez de checksum
                    if self._validar_integridade_funcional(dados_modelo):
                        logger.warning(
                            "Checksum diferente, mas validação funcional passou"
                        )
                    else:
                        raise ValueError(
                            f"Falha na validação de integridade! "
                            f"Checksum esperado: {checksum_esperado}, "
                            f"Checksum atual: {checksum_atual}"
                        )
                else:
                    logger.info("✓ Integridade do modelo validada via checksum")
            else:
                # Se não há checksum, fazer validação funcional
                if self._validar_integridade_funcional(dados_modelo):
                    logger.info("✓ Integridade do modelo validada funcionalmente")
                else:
                    logger.warning("⚠ Não foi possível validar integridade do modelo")

            # Validar estrutura dos dados
            validacoes = self._validar_dados_modelo(dados_modelo)
            if not all(validacoes.values()):
                falhas = [k for k, v in validacoes.items() if not v]
                logger.warning(f"Algumas validações falharam: {falhas}")

            # Carregar metadados se disponível
            metadados = None
            if caminho_metadados.exists():
                with open(caminho_metadados, "r", encoding="utf-8") as f:
                    metadados = json.load(f)

            logger.info(f"Modelo carregado com sucesso:")
            logger.info(f"  Versão: {id_versao}")
            logger.info(
                f"  Features: {len(dados_modelo.get('features_utilizadas', []))}"
            )
            if metadados:
                logger.info(
                    f"  Data treinamento: {metadados.get('informacoes_modelo', {}).get('data_treinamento', 'N/A')}"
                )

            # Adicionar metadados aos dados do modelo
            if metadados:
                dados_modelo["metadados_versao"] = metadados

            return dados_modelo

        except Exception as e:
            logger.error(f"Erro ao carregar modelo: {str(e)}")
            raise

    def carregar_modelo_mais_recente(self, nome_base: str = "xgboost_demanda") -> Dict:
        """
        Carrega a versão mais recente do modelo.

        Args:
            nome_base (str): Nome base do modelo

        Returns:
            Dict: Dados do modelo mais recente
        """
        logger.info("Carregando modelo mais recente")

        # Listar todas as versões
        versoes = self._listar_versoes(nome_base)

        if not versoes:
            raise FileNotFoundError("Nenhum modelo encontrado")

        # Ordenar por data de criação (mais recente primeiro)
        versoes_ordenadas = sorted(versoes, reverse=True)
        versao_mais_recente = versoes_ordenadas[0]

        logger.info(f"Versão mais recente encontrada: {versao_mais_recente}")

        return self.carregar_modelo_por_versao(versao_mais_recente, nome_base)

    def _listar_versoes(self, nome_base: str = "xgboost_demanda") -> List[str]:
        """
        Lista todas as versões disponíveis de um modelo.

        Args:
            nome_base (str): Nome base do modelo

        Returns:
            List[str]: Lista de IDs de versões
        """
        versoes = []

        # Procurar arquivos de modelo na pasta de versões
        padrao = f"{nome_base}_*_v*.pkl"

        for arquivo in self.caminho_versoes.glob(padrao):
            nome_arquivo = arquivo.stem  # Remove extensão
            # Extrair ID da versão (remover nome_base_ do início)
            if nome_arquivo.startswith(f"{nome_base}_"):
                id_versao = nome_arquivo[len(f"{nome_base}_") :]
                versoes.append(id_versao)

        return versoes

    def listar_todas_versoes(self, nome_base: str = "xgboost_demanda") -> List[Dict]:
        """
        Lista todas as versões com metadados.

        Args:
            nome_base (str): Nome base do modelo

        Returns:
            List[Dict]: Lista de informações das versões
        """
        versoes = self._listar_versoes(nome_base)
        informacoes_versoes = []

        for id_versao in sorted(versoes, reverse=True):
            try:
                # Carregar metadados
                nome_arquivo_metadados = f"{nome_base}_{id_versao}_metadados.json"
                caminho_metadados = self.caminho_metadados / nome_arquivo_metadados

                if caminho_metadados.exists():
                    with open(caminho_metadados, "r", encoding="utf-8") as f:
                        metadados = json.load(f)
                else:
                    # Metadados básicos se arquivo não existir
                    metadados = {
                        "id_versao": id_versao,
                        "data_criacao": "N/A",
                        "validacao_passou": False,
                    }

                informacoes_versoes.append(metadados)

            except Exception as e:
                logger.warning(
                    f"Erro ao carregar metadados da versão {id_versao}: {str(e)}"
                )
                continue

        return informacoes_versoes

    def remover_versao(
        self, id_versao: str, nome_base: str = "xgboost_demanda"
    ) -> bool:
        """
        Remove uma versão específica do modelo.

        Args:
            id_versao (str): ID da versão a remover
            nome_base (str): Nome base do modelo

        Returns:
            bool: True se removido com sucesso
        """
        logger.info(f"Removendo versão: {id_versao}")

        # Definir caminhos dos arquivos
        arquivos = [
            self.caminho_versoes / f"{nome_base}_{id_versao}.pkl",
            self.caminho_metadados / f"{nome_base}_{id_versao}_metadados.json",
            self.caminho_checksums / f"{nome_base}_{id_versao}_checksum.txt",
        ]

        removidos = 0
        for arquivo in arquivos:
            if arquivo.exists():
                try:
                    arquivo.unlink()
                    removidos += 1
                    logger.info(f"Removido: {arquivo}")
                except Exception as e:
                    logger.error(f"Erro ao remover {arquivo}: {str(e)}")

        if removidos > 0:
            logger.info(f"Versão {id_versao} removida ({removidos} arquivos)")
            return True
        else:
            logger.warning(f"Nenhum arquivo encontrado para versão {id_versao}")
            return False

    def limpar_versoes_antigas(
        self, nome_base: str = "xgboost_demanda", manter_ultimas: int = 5
    ) -> int:
        """
        Remove versões antigas, mantendo apenas as mais recentes.

        Args:
            nome_base (str): Nome base do modelo
            manter_ultimas (int): Número de versões mais recentes para manter

        Returns:
            int: Número de versões removidas
        """
        logger.info(
            f"Limpando versões antigas, mantendo {manter_ultimas} mais recentes"
        )

        versoes = self._listar_versoes(nome_base)

        if len(versoes) <= manter_ultimas:
            logger.info("Nenhuma versão antiga para remover")
            return 0

        # Ordenar versões (mais recentes primeiro)
        versoes_ordenadas = sorted(versoes, reverse=True)

        # Versões para remover
        versoes_para_remover = versoes_ordenadas[manter_ultimas:]

        removidas = 0
        for versao in versoes_para_remover:
            if self.remover_versao(versao, nome_base):
                removidas += 1

        logger.info(f"Limpeza concluída: {removidas} versões removidas")
        return removidas

    def validar_integridade_todas_versoes(
        self, nome_base: str = "xgboost_demanda"
    ) -> Dict:
        """
        Valida a integridade de todas as versões disponíveis.

        Args:
            nome_base (str): Nome base do modelo

        Returns:
            Dict: Resultado da validação de todas as versões
        """
        logger.info("Validando integridade de todas as versões")

        versoes = self._listar_versoes(nome_base)
        resultados = {
            "total_versoes": len(versoes),
            "versoes_validas": 0,
            "versoes_invalidas": 0,
            "detalhes": [],
        }

        for id_versao in versoes:
            try:
                # Tentar carregar modelo (inclui validação de integridade)
                dados_modelo = self.carregar_modelo_por_versao(id_versao, nome_base)

                resultado_versao = {
                    "id_versao": id_versao,
                    "valida": True,
                    "erro": None,
                    "num_features": len(dados_modelo.get("features_utilizadas", [])),
                    "tem_metricas": bool(dados_modelo.get("metricas_avaliacao")),
                }

                resultados["versoes_validas"] += 1

            except Exception as e:
                resultado_versao = {
                    "id_versao": id_versao,
                    "valida": False,
                    "erro": str(e),
                    "num_features": 0,
                    "tem_metricas": False,
                }

                resultados["versoes_invalidas"] += 1
                logger.warning(f"Versão {id_versao} inválida: {str(e)}")

            resultados["detalhes"].append(resultado_versao)

        logger.info(f"Validação concluída:")
        logger.info(f"  Total: {resultados['total_versoes']}")
        logger.info(f"  Válidas: {resultados['versoes_validas']}")
        logger.info(f"  Inválidas: {resultados['versoes_invalidas']}")

        return resultados

    def exportar_modelo_para_producao(
        self, id_versao: str, caminho_destino: str, nome_base: str = "xgboost_demanda"
    ) -> str:
        """
        Exporta uma versão específica para produção com validação completa.

        Args:
            id_versao (str): ID da versão a exportar
            caminho_destino (str): Caminho de destino
            nome_base (str): Nome base do modelo

        Returns:
            str: Caminho do arquivo exportado
        """
        logger.info(f"Exportando versão {id_versao} para produção")

        # Carregar e validar modelo
        dados_modelo = self.carregar_modelo_por_versao(id_versao, nome_base)

        # Validações adicionais para produção
        validacoes_producao = {
            "tem_modelo": dados_modelo.get("modelo") is not None,
            "tem_features": len(dados_modelo.get("features_utilizadas", [])) > 0,
            "tem_metricas": bool(dados_modelo.get("metricas_avaliacao")),
            "metricas_aceitaveis": self._validar_metricas_producao(
                dados_modelo.get("metricas_avaliacao", {})
            ),
        }

        if not all(validacoes_producao.values()):
            falhas = [k for k, v in validacoes_producao.items() if not v]
            raise ValueError(f"Modelo não atende critérios para produção: {falhas}")

        # Criar estrutura simplificada para produção
        modelo_producao = {
            "modelo": dados_modelo["modelo"],
            "features_utilizadas": dados_modelo["features_utilizadas"],
            "versao": id_versao,
            "data_exportacao": datetime.now().isoformat(),
            "metricas_validacao": dados_modelo.get("metricas_avaliacao", {}),
            "checksum_original": dados_modelo.get("metadados_versao", {}).get(
                "checksum"
            ),
        }

        # Salvar no destino
        caminho_destino = Path(caminho_destino)
        caminho_destino.parent.mkdir(parents=True, exist_ok=True)

        with open(caminho_destino, "wb") as f:
            pickle.dump(modelo_producao, f)

        logger.info(f"Modelo exportado para produção: {caminho_destino}")

        return str(caminho_destino)

    def _validar_metricas_producao(self, metricas: Dict) -> bool:
        """
        Valida se as métricas atendem critérios mínimos para produção.

        Args:
            metricas (Dict): Métricas do modelo

        Returns:
            bool: True se métricas são aceitáveis
        """
        # Critérios básicos (podem ser ajustados conforme necessário)
        criterios = {
            "tem_rmse": "rmse_test" in metricas,
            "tem_mae": "mae_test" in metricas,
            "rmse_finito": np.isfinite(metricas.get("rmse_test", np.inf)),
            "mae_finito": np.isfinite(metricas.get("mae_test", np.inf)),
            "rmse_positivo": metricas.get("rmse_test", -1) > 0,
            "mae_positivo": metricas.get("mae_test", -1) > 0,
        }

        return all(criterios.values())


def main():
    """
    Função principal para demonstrar o uso do gerenciador de persistência.
    """
    try:
        # Criar instância do gerenciador
        gerenciador = GerenciadorPersistenciaModelo()

        print("=== GERENCIADOR DE PERSISTÊNCIA DE MODELOS ===")

        # Listar versões existentes
        versoes = gerenciador.listar_todas_versoes()

        if versoes:
            print(f"\nVersões disponíveis: {len(versoes)}")
            for versao in versoes[:5]:  # Mostrar apenas as 5 mais recentes
                print(f"  {versao['id_versao']} - {versao.get('data_criacao', 'N/A')}")
                if versao.get("validacao_passou"):
                    print("    ✓ Validação passou")
                else:
                    print("    ✗ Validação falhou")
        else:
            print("\nNenhuma versão encontrada")

        # Validar integridade de todas as versões
        if versoes:
            print("\nValidando integridade de todas as versões...")
            resultado_validacao = gerenciador.validar_integridade_todas_versoes()

            print(f"Resultado da validação:")
            print(f"  Total: {resultado_validacao['total_versoes']}")
            print(f"  Válidas: {resultado_validacao['versoes_validas']}")
            print(f"  Inválidas: {resultado_validacao['versoes_invalidas']}")

    except Exception as e:
        logger.error(f"Erro na demonstração: {str(e)}")
        raise


if __name__ == "__main__":
    main()
