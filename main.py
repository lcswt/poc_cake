#!/usr/bin/env python3
"""
Script principal de execução completa - POC Fábrica de Bolos ML

Este script implementa o pipeline completo de execução:
- Geração de dados sintéticos → Processamento Bronze/Silver → Processamento Silver/Gold → Treinamento → Previsão
- Opções de execução parcial (apenas uma etapa)
- Validação de dependências entre etapas

Requisitos atendidos: 6.4, 6.5

Uso:
    python main.py                    # Execução completa
    python main.py --etapa geracao    # Apenas geração de dados
    python main.py --etapa bronze-silver  # Apenas processamento Bronze→Silver
    python main.py --etapa silver-gold    # Apenas processamento Silver→Gold
    python main.py --etapa treinamento    # Apenas treinamento do modelo
    python main.py --etapa previsao       # Apenas geração de previsões
    python main.py --validar-deps         # Apenas validar dependências
"""

import argparse
import os
import sys
import logging
from datetime import datetime
from typing import Dict, List, Optional, Tuple
import json

# Adicionar o diretório raiz ao path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

# Importar módulos do pipeline
from scripts.gerador_dados_principal import GeradorDadosPrincipal
from scripts.processamento_bronze_silver import ProcessadorBronzeSilver
from scripts.processamento_silver_gold import ProcessadorSilverGold
from scripts.treinamento_modelo import TreinadorModeloXGBoost
from scripts.gerador_previsoes import GeradorPrevisoes
from config import CAMINHOS, LOGGING_CONFIG
from utils.logging_utils import configurar_logging_script

# Configurar logging
logger = configurar_logging_script(__name__, console_output=True)


class PipelineExecutor:
    """
    Classe principal para execução do pipeline completo da POC Fábrica de Bolos ML.

    Responsável por:
    - Coordenar execução de todas as etapas do pipeline
    - Validar dependências entre etapas
    - Permitir execução parcial de etapas específicas
    - Gerar relatórios de execução
    """

    def __init__(self):
        """Inicializa o executor do pipeline."""
        self.etapas_disponiveis = {
            "geracao": "Geração de dados sintéticos",
            "bronze-silver": "Processamento Bronze → Silver",
            "silver-gold": "Processamento Silver → Gold",
            "treinamento": "Treinamento do modelo XGBoost",
            "previsao": "Geração de previsões futuras",
        }

        self.dependencias = {
            "geracao": [],
            "bronze-silver": ["geracao"],
            "silver-gold": ["bronze-silver"],
            "treinamento": ["silver-gold"],
            "previsao": ["treinamento"],
        }

        self.resultados_execucao = {}

        logger.info("PipelineExecutor inicializado")

    def validar_dependencias_etapa(self, etapa: str) -> Tuple[bool, List[str]]:
        """
        Valida se as dependências de uma etapa estão satisfeitas.

        Args:
            etapa: Nome da etapa a validar

        Returns:
            Tupla (dependencias_ok, arquivos_faltando)
        """
        if etapa not in self.etapas_disponiveis:
            raise ValueError(f"Etapa '{etapa}' não reconhecida")

        logger.info(f"Validando dependências para etapa: {etapa}")

        arquivos_necessarios = self._obter_arquivos_necessarios(etapa)
        arquivos_faltando = []

        for arquivo in arquivos_necessarios:
            if not os.path.exists(arquivo):
                arquivos_faltando.append(arquivo)

        dependencias_ok = len(arquivos_faltando) == 0

        if dependencias_ok:
            logger.info(f"✓ Todas as dependências para '{etapa}' estão satisfeitas")
        else:
            logger.warning(
                f"⚠ Dependências faltando para '{etapa}': {arquivos_faltando}"
            )

        return dependencias_ok, arquivos_faltando

    def _obter_arquivos_necessarios(self, etapa: str) -> List[str]:
        """
        Obtém lista de arquivos necessários para uma etapa.

        Args:
            etapa: Nome da etapa

        Returns:
            Lista de caminhos de arquivos necessários
        """
        arquivos_por_etapa = {
            "geracao": [],  # Não precisa de arquivos de entrada
            "bronze-silver": [
                os.path.join(CAMINHOS["dados_bronze"], "vendas_diarias.csv"),
                os.path.join(CAMINHOS["dados_bronze"], "custos_producao.csv"),
            ],
            "silver-gold": [
                os.path.join(CAMINHOS["dados_silver"], "vendas_enriquecidas.csv"),
                os.path.join(CAMINHOS["dados_silver"], "custos_enriquecidos.csv"),
            ],
            "treinamento": [
                os.path.join(
                    CAMINHOS["dados_gold"], "ml_features_completo_agregado.csv"
                )
            ],
            "previsao": [
                os.path.join(
                    CAMINHOS["dados_gold"], "ml_features_completo_agregado.csv"
                )
            ],
        }

        return arquivos_por_etapa.get(etapa, [])

    def executar_etapa_geracao(self) -> Dict:
        """
        Executa a etapa de geração de dados sintéticos.

        Returns:
            Dicionário com resultados da execução
        """
        logger.info("=== EXECUTANDO ETAPA: GERAÇÃO DE DADOS ===")

        try:
            gerador = GeradorDadosPrincipal(seed=42)

            # Verificar se dados já existem
            dados_existentes = gerador.verificar_dados_existentes()

            if dados_existentes["vendas"] or dados_existentes["custos"]:
                logger.info("Dados existentes encontrados")
                resposta = input("Deseja regenerar os dados? (s/N): ").lower().strip()

                if resposta in ["s", "sim", "y", "yes"]:
                    gerador.limpar_dados_existentes()
                else:
                    logger.info("Usando dados existentes")
                    return {
                        "sucesso": True,
                        "acao": "dados_existentes_mantidos",
                        "arquivos": {
                            "vendas": dados_existentes["arquivo_vendas"],
                            "custos": dados_existentes["arquivo_custos"],
                        },
                    }

            # Gerar dados
            arquivo_vendas, arquivo_custos = gerador.gerar_dados_completos()

            return {
                "sucesso": True,
                "acao": "dados_gerados",
                "arquivos": {"vendas": arquivo_vendas, "custos": arquivo_custos},
            }

        except Exception as e:
            logger.error(f"Erro na etapa de geração: {str(e)}")
            return {"sucesso": False, "erro": str(e)}

    def executar_etapa_bronze_silver(self) -> Dict:
        """
        Executa a etapa de processamento Bronze → Silver.

        Returns:
            Dicionário com resultados da execução
        """
        logger.info("=== EXECUTANDO ETAPA: PROCESSAMENTO BRONZE → SILVER ===")

        try:
            processador = ProcessadorBronzeSilver()
            resultado = processador.executar_processamento_completo()

            return resultado

        except Exception as e:
            logger.error(f"Erro na etapa Bronze → Silver: {str(e)}")
            return {"sucesso": False, "erro": str(e)}

    def executar_etapa_silver_gold(self) -> Dict:
        """
        Executa a etapa de processamento Silver → Gold.

        Returns:
            Dicionário com resultados da execução
        """
        logger.info("=== EXECUTANDO ETAPA: PROCESSAMENTO SILVER → GOLD ===")

        try:
            processador = ProcessadorSilverGold()
            resultado = processador.executar_processamento_completo()

            return resultado

        except Exception as e:
            logger.error(f"Erro na etapa Silver → Gold: {str(e)}")
            return {"sucesso": False, "erro": str(e)}

    def executar_etapa_treinamento(self) -> Dict:
        """
        Executa a etapa de treinamento do modelo.

        Returns:
            Dicionário com resultados da execução
        """
        logger.info("=== EXECUTANDO ETAPA: TREINAMENTO DO MODELO ===")

        try:
            treinador = TreinadorModeloXGBoost()
            resultado = treinador.pipeline_treinamento_completo()

            return {
                "sucesso": True,
                "modelo_salvo": resultado["caminho_modelo"],
                "id_versao": resultado["id_versao"],
                "metricas": resultado["metricas"],
                "features_utilizadas": len(resultado["features_utilizadas"]),
            }

        except Exception as e:
            logger.error(f"Erro na etapa de treinamento: {str(e)}")
            return {"sucesso": False, "erro": str(e)}

    def executar_etapa_previsao(self) -> Dict:
        """
        Executa a etapa de geração de previsões.

        Returns:
            Dicionário com resultados da execução
        """
        logger.info("=== EXECUTANDO ETAPA: GERAÇÃO DE PREVISÕES ===")

        try:
            gerador = GeradorPrevisoes()
            resultado = gerador.pipeline_previsoes_completo()

            return {
                "sucesso": True,
                "arquivo_previsoes": resultado.get("caminho_arquivo"),
                "demanda_total_12_meses": resultado["resumo_estatistico"][
                    "demanda_total_12_meses"
                ],
                "validacao_passou": resultado["validacao"]["validacao_passou"],
            }

        except Exception as e:
            logger.error(f"Erro na etapa de previsão: {str(e)}")
            return {"sucesso": False, "erro": str(e)}

    def executar_etapa(self, etapa: str, validar_deps: bool = True) -> Dict:
        """
        Executa uma etapa específica do pipeline.

        Args:
            etapa: Nome da etapa a executar
            validar_deps: Se deve validar dependências antes da execução

        Returns:
            Dicionário com resultados da execução
        """
        if etapa not in self.etapas_disponiveis:
            raise ValueError(
                f"Etapa '{etapa}' não reconhecida. Disponíveis: {list(self.etapas_disponiveis.keys())}"
            )

        # Validar dependências se solicitado
        if validar_deps:
            deps_ok, arquivos_faltando = self.validar_dependencias_etapa(etapa)
            if not deps_ok:
                return {
                    "sucesso": False,
                    "erro": f"Dependências não satisfeitas: {arquivos_faltando}",
                    "arquivos_faltando": arquivos_faltando,
                }

        # Executar etapa específica
        executores = {
            "geracao": self.executar_etapa_geracao,
            "bronze-silver": self.executar_etapa_bronze_silver,
            "silver-gold": self.executar_etapa_silver_gold,
            "treinamento": self.executar_etapa_treinamento,
            "previsao": self.executar_etapa_previsao,
        }

        inicio = datetime.now()
        resultado = executores[etapa]()
        fim = datetime.now()

        # Adicionar informações de tempo
        resultado["tempo_execucao"] = (fim - inicio).total_seconds()
        resultado["inicio"] = inicio.isoformat()
        resultado["fim"] = fim.isoformat()

        # Armazenar resultado
        self.resultados_execucao[etapa] = resultado

        return resultado

    def executar_pipeline_completo(self, pular_existentes: bool = False) -> Dict:
        """
        Executa o pipeline completo em sequência.

        Args:
            pular_existentes: Se deve pular etapas cujos arquivos já existem

        Returns:
            Dicionário com resultados de todas as etapas
        """
        logger.info("=== INICIANDO EXECUÇÃO DO PIPELINE COMPLETO ===")

        inicio_pipeline = datetime.now()
        resultados_completos = {
            "inicio_pipeline": inicio_pipeline.isoformat(),
            "etapas_executadas": [],
            "etapas_puladas": [],
            "etapas_falharam": [],
            "resultados_por_etapa": {},
        }

        # Ordem de execução das etapas
        ordem_etapas = [
            "geracao",
            "bronze-silver",
            "silver-gold",
            "treinamento",
            "previsao",
        ]

        for etapa in ordem_etapas:
            logger.info(f"\n--- Processando etapa: {etapa} ---")

            # Verificar se deve pular etapa
            if pular_existentes:
                deps_ok, _ = self.validar_dependencias_etapa(etapa)
                if etapa != "geracao" and deps_ok:
                    # Verificar se arquivos de saída já existem
                    arquivos_saida = self._obter_arquivos_saida(etapa)
                    if all(os.path.exists(arquivo) for arquivo in arquivos_saida):
                        logger.info(f"⏭ Pulando etapa '{etapa}' - arquivos já existem")
                        resultados_completos["etapas_puladas"].append(etapa)
                        continue

            # Executar etapa
            resultado = self.executar_etapa(etapa, validar_deps=True)
            resultados_completos["resultados_por_etapa"][etapa] = resultado

            if resultado["sucesso"]:
                logger.info(f"✓ Etapa '{etapa}' concluída com sucesso")
                resultados_completos["etapas_executadas"].append(etapa)
            else:
                logger.error(f"✗ Etapa '{etapa}' falhou: {resultado['erro']}")
                resultados_completos["etapas_falharam"].append(etapa)

                # Decidir se deve continuar ou parar
                if etapa in ["geracao", "bronze-silver", "silver-gold"]:
                    logger.error("Etapa crítica falhou - interrompendo pipeline")
                    break
                else:
                    logger.warning("Etapa não-crítica falhou - continuando pipeline")

        # Finalizar pipeline
        fim_pipeline = datetime.now()
        resultados_completos["fim_pipeline"] = fim_pipeline.isoformat()
        resultados_completos["tempo_total"] = (
            fim_pipeline - inicio_pipeline
        ).total_seconds()
        resultados_completos["sucesso_geral"] = (
            len(resultados_completos["etapas_falharam"]) == 0
        )

        # Salvar relatório
        self._salvar_relatorio_pipeline(resultados_completos)

        logger.info("=== PIPELINE COMPLETO FINALIZADO ===")

        return resultados_completos

    def _obter_arquivos_saida(self, etapa: str) -> List[str]:
        """
        Obtém lista de arquivos de saída de uma etapa.

        Args:
            etapa: Nome da etapa

        Returns:
            Lista de caminhos de arquivos de saída
        """
        arquivos_por_etapa = {
            "geracao": [
                os.path.join(CAMINHOS["dados_bronze"], "vendas_diarias.csv"),
                os.path.join(CAMINHOS["dados_bronze"], "custos_producao.csv"),
            ],
            "bronze-silver": [
                os.path.join(CAMINHOS["dados_silver"], "vendas_enriquecidas.csv"),
                os.path.join(CAMINHOS["dados_silver"], "custos_enriquecidos.csv"),
            ],
            "silver-gold": [
                os.path.join(CAMINHOS["dados_gold"], "diario_agregado.csv"),
                os.path.join(
                    CAMINHOS["dados_gold"], "ml_features_completo_agregado.csv"
                ),
            ],
            "treinamento": [
                # Arquivos de modelo são criados com timestamp, difícil de prever
            ],
            "previsao": [
                # Arquivos de previsão são criados com timestamp, difícil de prever
            ],
        }

        return arquivos_por_etapa.get(etapa, [])

    def _salvar_relatorio_pipeline(self, resultados: Dict) -> str:
        """
        Salva relatório completo da execução do pipeline.

        Args:
            resultados: Dicionário com resultados da execução

        Returns:
            Caminho do arquivo de relatório salvo
        """
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        nome_arquivo = f"relatorio_pipeline_{timestamp}.json"
        caminho_arquivo = os.path.join(CAMINHOS["logs"], nome_arquivo)

        # Criar diretório se não existir
        os.makedirs(CAMINHOS["logs"], exist_ok=True)

        # Salvar relatório
        with open(caminho_arquivo, "w", encoding="utf-8") as f:
            json.dump(resultados, f, indent=2, ensure_ascii=False, default=str)

        logger.info(f"Relatório do pipeline salvo em: {caminho_arquivo}")

        return caminho_arquivo

    def imprimir_resumo_execucao(self, resultados: Dict) -> None:
        """
        Imprime resumo da execução do pipeline.

        Args:
            resultados: Dicionário com resultados da execução
        """
        print("\n" + "=" * 80)
        print("RESUMO DA EXECUÇÃO DO PIPELINE")
        print("=" * 80)

        print(f"\n⏱️  TEMPO TOTAL: {resultados['tempo_total']:.1f} segundos")
        print(f"📅 INÍCIO: {resultados['inicio_pipeline']}")
        print(f"🏁 FIM: {resultados['fim_pipeline']}")

        print(f"\n📊 ESTATÍSTICAS:")
        print(f"   ✅ Etapas executadas: {len(resultados['etapas_executadas'])}")
        print(f"   ⏭️  Etapas puladas: {len(resultados['etapas_puladas'])}")
        print(f"   ❌ Etapas falharam: {len(resultados['etapas_falharam'])}")

        if resultados["etapas_executadas"]:
            print(f"\n✅ ETAPAS EXECUTADAS:")
            for etapa in resultados["etapas_executadas"]:
                resultado = resultados["resultados_por_etapa"][etapa]
                tempo = resultado.get("tempo_execucao", 0)
                print(f"   - {etapa}: {tempo:.1f}s")

        if resultados["etapas_puladas"]:
            print(f"\n⏭️  ETAPAS PULADAS:")
            for etapa in resultados["etapas_puladas"]:
                print(f"   - {etapa}")

        if resultados["etapas_falharam"]:
            print(f"\n❌ ETAPAS QUE FALHARAM:")
            for etapa in resultados["etapas_falharam"]:
                resultado = resultados["resultados_por_etapa"][etapa]
                erro = resultado.get("erro", "Erro desconhecido")
                print(f"   - {etapa}: {erro}")

        # Status geral
        status = "✅ SUCESSO" if resultados["sucesso_geral"] else "❌ FALHOU"
        print(f"\n🎯 STATUS GERAL: {status}")

        print("=" * 80)

    def listar_etapas_disponiveis(self) -> None:
        """Imprime lista de etapas disponíveis."""
        print("\n📋 ETAPAS DISPONÍVEIS:")
        print("-" * 50)

        for etapa, descricao in self.etapas_disponiveis.items():
            deps = self.dependencias[etapa]
            deps_str = (
                f" (depende de: {', '.join(deps)})" if deps else " (sem dependências)"
            )
            print(f"  {etapa}: {descricao}{deps_str}")

        print("-" * 50)

    def validar_todas_dependencias(self) -> Dict:
        """
        Valida dependências de todas as etapas.

        Returns:
            Dicionário com status de validação de cada etapa
        """
        logger.info("Validando dependências de todas as etapas...")

        resultados = {}

        for etapa in self.etapas_disponiveis.keys():
            deps_ok, arquivos_faltando = self.validar_dependencias_etapa(etapa)
            resultados[etapa] = {
                "dependencias_ok": deps_ok,
                "arquivos_faltando": arquivos_faltando,
                "pode_executar": deps_ok,
            }

        return resultados


def criar_parser() -> argparse.ArgumentParser:
    """
    Cria parser de argumentos da linha de comando.

    Returns:
        Parser configurado
    """
    parser = argparse.ArgumentParser(
        description="Pipeline completo da POC Fábrica de Bolos ML",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Exemplos de uso:
  python main.py                           # Execução completa
  python main.py --etapa geracao           # Apenas geração de dados
  python main.py --etapa bronze-silver    # Apenas processamento Bronze→Silver
  python main.py --etapa silver-gold      # Apenas processamento Silver→Gold
  python main.py --etapa treinamento      # Apenas treinamento do modelo
  python main.py --etapa previsao         # Apenas geração de previsões
  python main.py --validar-deps           # Apenas validar dependências
  python main.py --listar-etapas          # Listar etapas disponíveis
  python main.py --pular-existentes       # Pular etapas com arquivos existentes
        """,
    )

    parser.add_argument(
        "--etapa",
        choices=["geracao", "bronze-silver", "silver-gold", "treinamento", "previsao"],
        help="Executar apenas uma etapa específica",
    )

    parser.add_argument(
        "--validar-deps",
        action="store_true",
        help="Apenas validar dependências de todas as etapas",
    )

    parser.add_argument(
        "--listar-etapas",
        action="store_true",
        help="Listar todas as etapas disponíveis",
    )

    parser.add_argument(
        "--pular-existentes",
        action="store_true",
        help="Pular etapas cujos arquivos de saída já existem",
    )

    parser.add_argument(
        "--sem-validacao",
        action="store_true",
        help="Pular validação de dependências (usar com cuidado)",
    )

    parser.add_argument(
        "--verbose", "-v", action="store_true", help="Saída mais detalhada"
    )

    return parser


def main():
    """Função principal do script."""
    # Configurar logging básico
    if not os.path.exists(CAMINHOS["logs"]):
        os.makedirs(CAMINHOS["logs"], exist_ok=True)

    # Parser de argumentos
    parser = criar_parser()
    args = parser.parse_args()

    # Configurar nível de logging
    if args.verbose:
        logging.getLogger().setLevel(logging.DEBUG)

    # Criar executor do pipeline
    executor = PipelineExecutor()

    try:
        # Processar argumentos
        if args.listar_etapas:
            executor.listar_etapas_disponiveis()
            return 0

        if args.validar_deps:
            print("\n🔍 VALIDANDO DEPENDÊNCIAS DE TODAS AS ETAPAS...")
            resultados = executor.validar_todas_dependencias()

            print("\n📋 RESULTADO DA VALIDAÇÃO:")
            print("-" * 60)

            for etapa, resultado in resultados.items():
                status = "✅ OK" if resultado["dependencias_ok"] else "❌ FALTANDO"
                print(f"  {etapa}: {status}")

                if not resultado["dependencias_ok"]:
                    for arquivo in resultado["arquivos_faltando"]:
                        print(f"    - Faltando: {arquivo}")

            print("-" * 60)
            return 0

        if args.etapa:
            # Executar etapa específica
            print(f"\n🚀 EXECUTANDO ETAPA: {args.etapa}")

            resultado = executor.executar_etapa(
                args.etapa, validar_deps=not args.sem_validacao
            )

            if resultado["sucesso"]:
                print(f"✅ Etapa '{args.etapa}' concluída com sucesso!")
                print(
                    f"⏱️  Tempo de execução: {resultado['tempo_execucao']:.1f} segundos"
                )
            else:
                print(f"❌ Etapa '{args.etapa}' falhou: {resultado['erro']}")
                return 1

        else:
            # Executar pipeline completo
            print("\n🚀 EXECUTANDO PIPELINE COMPLETO...")

            resultados = executor.executar_pipeline_completo(
                pular_existentes=args.pular_existentes
            )

            # Imprimir resumo
            executor.imprimir_resumo_execucao(resultados)

            if not resultados["sucesso_geral"]:
                return 1

    except KeyboardInterrupt:
        print("\n\n⚠️  Execução interrompida pelo usuário")
        return 130

    except Exception as e:
        logger.error(f"Erro durante execução: {str(e)}")
        print(f"\n❌ Erro durante execução: {str(e)}")
        return 1

    return 0


if __name__ == "__main__":
    exit(main())
