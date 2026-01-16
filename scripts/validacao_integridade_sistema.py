#!/usr/bin/env python3
"""
Script de Validação de Integridade do Sistema - POC Fábrica de Bolos ML

Este script executa validação completa da integridade do sistema:
- Verifica estrutura de pastas e arquivos essenciais
- Valida integridade de dados nas camadas Bronze/Silver/Gold
- Testa conectividade e funcionamento de módulos principais
- Verifica consistência de modelos e configurações
- Gera relatório detalhado de saúde do sistema

Requisitos: 6.4, 6.5

Uso:
    python scripts/validacao_integridade_sistema.py [--completa] [--rapida] [--modulos LISTA]
"""

import argparse
import sys
import os
import importlib
import traceback
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Optional, Tuple, Any

# Adicionar o diretório raiz ao path para importar módulos
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from utils.logging_utils import (
    configurar_logging_script,
    log_inicio_operacao,
    log_fim_operacao,
    log_erro_com_contexto,
)


class ValidadorIntegridade:
    """Classe principal para validação de integridade do sistema."""

    def __init__(self):
        self.logger = configurar_logging_script(__name__)
        self.resultados = {
            "inicio": datetime.now(),
            "validacoes_executadas": 0,
            "validacoes_aprovadas": 0,
            "validacoes_falharam": 0,
            "avisos": 0,
            "erros_criticos": 0,
            "detalhes": {},
            "erros": [],
        }

    def validar_estrutura_pastas(self) -> Dict:
        """
        Valida a estrutura de pastas do projeto.

        Returns:
            Dicionário com resultados da validação
        """
        self.logger.info("Validando estrutura de pastas")

        # Pastas obrigatórias
        pastas_obrigatorias = [
            "dados",
            "dados/bronze",
            "dados/silver",
            "dados/gold",
            "scripts",
            "modelos",
            "app",
            "utils",
            "logs",
        ]

        # Pastas opcionais mas recomendadas
        pastas_opcionais = [
            "modelos/backups",
            "modelos/versoes",
            "modelos/metadados",
            "modelos/checksums",
            ".kiro",
            ".kiro/specs",
        ]

        resultado = {
            "status": "aprovado",
            "pastas_obrigatorias_ok": 0,
            "pastas_obrigatorias_faltando": [],
            "pastas_opcionais_ok": 0,
            "pastas_opcionais_faltando": [],
            "detalhes": [],
        }

        # Verificar pastas obrigatórias
        for pasta in pastas_obrigatorias:
            caminho = Path(pasta)
            if caminho.exists() and caminho.is_dir():
                resultado["pastas_obrigatorias_ok"] += 1
                resultado["detalhes"].append(f"✓ {pasta}")
            else:
                resultado["pastas_obrigatorias_faltando"].append(pasta)
                resultado["detalhes"].append(f"✗ {pasta} (OBRIGATÓRIA)")
                resultado["status"] = "falhou"

        # Verificar pastas opcionais
        for pasta in pastas_opcionais:
            caminho = Path(pasta)
            if caminho.exists() and caminho.is_dir():
                resultado["pastas_opcionais_ok"] += 1
                resultado["detalhes"].append(f"✓ {pasta} (opcional)")
            else:
                resultado["pastas_opcionais_faltando"].append(pasta)
                resultado["detalhes"].append(f"- {pasta} (opcional, não encontrada)")

        return resultado

    def validar_arquivos_essenciais(self) -> Dict:
        """
        Valida presença de arquivos essenciais do sistema.

        Returns:
            Dicionário com resultados da validação
        """
        self.logger.info("Validando arquivos essenciais")

        # Arquivos obrigatórios
        arquivos_obrigatorios = [
            "requirements.txt",
            "config.py",
            "main.py",
            "utils/logging_utils.py",
            "utils/sistema_logging.py",
        ]

        # Arquivos opcionais mas importantes
        arquivos_opcionais = [
            "README.md",
            ".gitignore",
            "utils/configuracao.py",
            "utils/feriados_brasileiros.py",
        ]

        resultado = {
            "status": "aprovado",
            "arquivos_obrigatorios_ok": 0,
            "arquivos_obrigatorios_faltando": [],
            "arquivos_opcionais_ok": 0,
            "arquivos_opcionais_faltando": [],
            "detalhes": [],
        }

        # Verificar arquivos obrigatórios
        for arquivo in arquivos_obrigatorios:
            caminho = Path(arquivo)
            if caminho.exists() and caminho.is_file():
                resultado["arquivos_obrigatorios_ok"] += 1
                resultado["detalhes"].append(f"✓ {arquivo}")
            else:
                resultado["arquivos_obrigatorios_faltando"].append(arquivo)
                resultado["detalhes"].append(f"✗ {arquivo} (OBRIGATÓRIO)")
                resultado["status"] = "falhou"

        # Verificar arquivos opcionais
        for arquivo in arquivos_opcionais:
            caminho = Path(arquivo)
            if caminho.exists() and caminho.is_file():
                resultado["arquivos_opcionais_ok"] += 1
                resultado["detalhes"].append(f"✓ {arquivo} (opcional)")
            else:
                resultado["arquivos_opcionais_faltando"].append(arquivo)
                resultado["detalhes"].append(f"- {arquivo} (opcional, não encontrado)")

        return resultado

    def validar_integridade_dados(self) -> Dict:
        """
        Valida integridade dos dados nas camadas Bronze/Silver/Gold.

        Returns:
            Dicionário com resultados da validação
        """
        self.logger.info("Validando integridade dos dados")

        resultado = {
            "status": "aprovado",
            "camadas_validadas": 0,
            "arquivos_dados_encontrados": 0,
            "arquivos_corrompidos": [],
            "camadas_vazias": [],
            "detalhes": [],
        }

        camadas = ["dados/bronze", "dados/silver", "dados/gold"]

        for camada in camadas:
            caminho_camada = Path(camada)

            if not caminho_camada.exists():
                resultado["camadas_vazias"].append(camada)
                resultado["detalhes"].append(f"⚠ {camada} não existe")
                continue

            # Contar arquivos de dados na camada
            arquivos_dados = list(caminho_camada.glob("*.csv")) + list(
                caminho_camada.glob("*.json")
            )

            if not arquivos_dados:
                resultado["camadas_vazias"].append(camada)
                resultado["detalhes"].append(f"⚠ {camada} está vazia")
            else:
                resultado["arquivos_dados_encontrados"] += len(arquivos_dados)
                resultado["detalhes"].append(
                    f"✓ {camada}: {len(arquivos_dados)} arquivos"
                )

                # Verificar integridade básica dos arquivos
                for arquivo in arquivos_dados:
                    try:
                        # Tentar ler o arquivo para verificar se não está corrompido
                        if arquivo.suffix == ".csv":
                            import pandas as pd

                            df = pd.read_csv(
                                arquivo, nrows=1
                            )  # Ler apenas primeira linha
                        elif arquivo.suffix == ".json":
                            import json

                            with open(arquivo, "r", encoding="utf-8") as f:
                                json.load(f)
                    except Exception as e:
                        resultado["arquivos_corrompidos"].append(str(arquivo))
                        resultado["detalhes"].append(f"✗ {arquivo}: corrompido ({e})")
                        resultado["status"] = "falhou"

            resultado["camadas_validadas"] += 1

        return resultado

    def validar_modulos_sistema(
        self, modulos_especificos: Optional[List[str]] = None
    ) -> Dict:
        """
        Valida importação e funcionamento básico dos módulos do sistema.

        Args:
            modulos_especificos: Lista de módulos específicos para testar

        Returns:
            Dicionário com resultados da validação
        """
        self.logger.info("Validando módulos do sistema")

        # Módulos principais para testar
        modulos_principais = [
            "utils.logging_utils",
            "utils.sistema_logging",
            "utils.configuracao",
            "utils.feriados_brasileiros",
            "config",
        ]

        # Scripts principais para testar importação
        scripts_principais = [
            "scripts.gerador_dados_principal",
            "scripts.processamento_bronze_silver",
            "scripts.processamento_silver_gold",
            "scripts.treinamento_modelo",
            "scripts.calculo_custos",
        ]

        if modulos_especificos:
            modulos_para_testar = modulos_especificos
        else:
            modulos_para_testar = modulos_principais + scripts_principais

        resultado = {
            "status": "aprovado",
            "modulos_testados": 0,
            "modulos_ok": 0,
            "modulos_falharam": [],
            "detalhes": [],
        }

        for modulo in modulos_para_testar:
            try:
                # Tentar importar o módulo
                importlib.import_module(modulo)
                resultado["modulos_ok"] += 1
                resultado["detalhes"].append(f"✓ {modulo}")

            except ImportError as e:
                resultado["modulos_falharam"].append(modulo)
                resultado["detalhes"].append(f"✗ {modulo}: ImportError - {e}")
                resultado["status"] = "falhou"

            except Exception as e:
                resultado["modulos_falharam"].append(modulo)
                resultado["detalhes"].append(f"✗ {modulo}: {type(e).__name__} - {e}")
                resultado["status"] = "falhou"

            resultado["modulos_testados"] += 1

        return resultado

    def validar_modelos_ml(self) -> Dict:
        """
        Valida integridade dos modelos de machine learning.

        Returns:
            Dicionário com resultados da validação
        """
        self.logger.info("Validando modelos de machine learning")

        resultado = {
            "status": "aprovado",
            "modelos_encontrados": 0,
            "modelos_validos": 0,
            "modelos_corrompidos": [],
            "detalhes": [],
        }

        diretorio_modelos = Path("modelos")

        if not diretorio_modelos.exists():
            resultado["detalhes"].append("⚠ Diretório de modelos não existe")
            return resultado

        # Procurar arquivos de modelo
        extensoes_modelo = [".pkl", ".joblib", ".h5", ".pb", ".onnx"]
        modelos = []

        for extensao in extensoes_modelo:
            modelos.extend(diretorio_modelos.glob(f"*{extensao}"))

        resultado["modelos_encontrados"] = len(modelos)

        if not modelos:
            resultado["detalhes"].append("⚠ Nenhum modelo encontrado")
            return resultado

        # Validar cada modelo
        for modelo in modelos:
            try:
                # Verificar se o arquivo não está vazio
                if modelo.stat().st_size == 0:
                    resultado["modelos_corrompidos"].append(str(modelo))
                    resultado["detalhes"].append(f"✗ {modelo.name}: arquivo vazio")
                    continue

                # Tentar carregar o modelo baseado na extensão
                if modelo.suffix == ".pkl":
                    import pickle

                    with open(modelo, "rb") as f:
                        pickle.load(f)
                elif modelo.suffix == ".joblib":
                    import joblib

                    joblib.load(modelo)

                resultado["modelos_validos"] += 1
                resultado["detalhes"].append(f"✓ {modelo.name}")

            except Exception as e:
                resultado["modelos_corrompidos"].append(str(modelo))
                resultado["detalhes"].append(
                    f"✗ {modelo.name}: {type(e).__name__} - {e}"
                )
                resultado["status"] = "falhou"

        return resultado

    def validar_configuracoes(self) -> Dict:
        """
        Valida configurações do sistema.

        Returns:
            Dicionário com resultados da validação
        """
        self.logger.info("Validando configurações do sistema")

        resultado = {
            "status": "aprovado",
            "configuracoes_testadas": 0,
            "configuracoes_ok": 0,
            "configuracoes_falharam": [],
            "detalhes": [],
        }

        # Testar carregamento do arquivo de configuração principal
        try:
            import config

            resultado["configuracoes_ok"] += 1
            resultado["detalhes"].append("✓ config.py carregado")
        except Exception as e:
            resultado["configuracoes_falharam"].append("config.py")
            resultado["detalhes"].append(f"✗ config.py: {e}")
            resultado["status"] = "falhou"

        resultado["configuracoes_testadas"] += 1

        # Testar configuração de logging
        try:
            from utils.sistema_logging import inicializar_logging

            inicializar_logging(nivel="INFO")
            resultado["configuracoes_ok"] += 1
            resultado["detalhes"].append("✓ Sistema de logging inicializado")
        except Exception as e:
            resultado["configuracoes_falharam"].append("sistema_logging")
            resultado["detalhes"].append(f"✗ Sistema de logging: {e}")
            resultado["status"] = "falhou"

        resultado["configuracoes_testadas"] += 1

        return resultado

    def executar_validacao_completa(
        self,
        validacao_rapida: bool = False,
        modulos_especificos: Optional[List[str]] = None,
    ) -> Dict:
        """
        Executa validação completa do sistema.

        Args:
            validacao_rapida: Se True, pula validações mais demoradas
            modulos_especificos: Lista de módulos específicos para testar

        Returns:
            Dicionário com resultados completos da validação
        """
        log_inicio_operacao(
            self.logger,
            "validação de integridade do sistema",
            validacao_rapida=validacao_rapida,
        )

        try:
            # 1. Validar estrutura de pastas
            self.logger.info("=== Validando estrutura de pastas ===")
            resultado_pastas = self.validar_estrutura_pastas()
            self.resultados["detalhes"]["estrutura_pastas"] = resultado_pastas
            self._atualizar_contadores(resultado_pastas)

            # 2. Validar arquivos essenciais
            self.logger.info("=== Validando arquivos essenciais ===")
            resultado_arquivos = self.validar_arquivos_essenciais()
            self.resultados["detalhes"]["arquivos_essenciais"] = resultado_arquivos
            self._atualizar_contadores(resultado_arquivos)

            # 3. Validar integridade dos dados
            if not validacao_rapida:
                self.logger.info("=== Validando integridade dos dados ===")
                resultado_dados = self.validar_integridade_dados()
                self.resultados["detalhes"]["integridade_dados"] = resultado_dados
                self._atualizar_contadores(resultado_dados)

            # 4. Validar módulos do sistema
            self.logger.info("=== Validando módulos do sistema ===")
            resultado_modulos = self.validar_modulos_sistema(modulos_especificos)
            self.resultados["detalhes"]["modulos_sistema"] = resultado_modulos
            self._atualizar_contadores(resultado_modulos)

            # 5. Validar modelos ML
            if not validacao_rapida:
                self.logger.info("=== Validando modelos de ML ===")
                resultado_modelos = self.validar_modelos_ml()
                self.resultados["detalhes"]["modelos_ml"] = resultado_modelos
                self._atualizar_contadores(resultado_modelos)

            # 6. Validar configurações
            self.logger.info("=== Validando configurações ===")
            resultado_config = self.validar_configuracoes()
            self.resultados["detalhes"]["configuracoes"] = resultado_config
            self._atualizar_contadores(resultado_config)

            # Finalizar
            self.resultados["fim"] = datetime.now()
            self.resultados["duracao_segundos"] = (
                self.resultados["fim"] - self.resultados["inicio"]
            ).total_seconds()

            # Determinar status geral
            if self.resultados["erros_criticos"] > 0:
                self.resultados["status_geral"] = "crítico"
            elif self.resultados["validacoes_falharam"] > 0:
                self.resultados["status_geral"] = "falhou"
            elif self.resultados["avisos"] > 0:
                self.resultados["status_geral"] = "aprovado_com_avisos"
            else:
                self.resultados["status_geral"] = "aprovado"

            log_fim_operacao(
                self.logger,
                "validação de integridade do sistema",
                sucesso=self.resultados["status_geral"]
                in ["aprovado", "aprovado_com_avisos"],
                detalhes=f"Status: {self.resultados['status_geral']}, "
                f"{self.resultados['validacoes_aprovadas']}/{self.resultados['validacoes_executadas']} aprovadas",
                duracao_segundos=self.resultados["duracao_segundos"],
            )

        except Exception as e:
            self.resultados["erros"].append(str(e))
            self.resultados["status_geral"] = "erro_fatal"
            log_erro_com_contexto(self.logger, e, "validação de integridade do sistema")

        return self.resultados

    def _atualizar_contadores(self, resultado_validacao: Dict) -> None:
        """
        Atualiza contadores baseado no resultado de uma validação.

        Args:
            resultado_validacao: Resultado de uma validação específica
        """
        self.resultados["validacoes_executadas"] += 1

        status = resultado_validacao.get("status", "falhou")

        if status == "aprovado":
            self.resultados["validacoes_aprovadas"] += 1
        elif status == "falhou":
            self.resultados["validacoes_falharam"] += 1
        elif status == "critico":
            self.resultados["erros_criticos"] += 1
        elif status == "aviso":
            self.resultados["avisos"] += 1


def gerar_relatorio_integridade(resultados: Dict) -> str:
    """
    Gera relatório detalhado da validação de integridade.

    Args:
        resultados: Resultados da validação

    Returns:
        Relatório formatado como string
    """
    relatorio = []
    relatorio.append("=" * 70)
    relatorio.append("RELATÓRIO DE VALIDAÇÃO DE INTEGRIDADE DO SISTEMA")
    relatorio.append("=" * 70)

    # Informações gerais
    relatorio.append(f"Data/Hora: {resultados['inicio'].strftime('%Y-%m-%d %H:%M:%S')}")
    if "duracao_segundos" in resultados:
        relatorio.append(f"Duração: {resultados['duracao_segundos']:.2f} segundos")

    # Status geral
    status_geral = resultados.get("status_geral", "desconhecido")
    status_emoji = {
        "aprovado": "✅",
        "aprovado_com_avisos": "⚠️",
        "falhou": "❌",
        "crítico": "🚨",
        "erro_fatal": "💥",
    }

    relatorio.append(
        f"\nSTATUS GERAL: {status_emoji.get(status_geral, '❓')} {status_geral.upper()}"
    )

    # Resumo das validações
    relatorio.append("\nRESUMO DAS VALIDAÇÕES:")
    relatorio.append(f"  Total executadas: {resultados['validacoes_executadas']}")
    relatorio.append(f"  Aprovadas: {resultados['validacoes_aprovadas']}")
    relatorio.append(f"  Falharam: {resultados['validacoes_falharam']}")
    relatorio.append(f"  Avisos: {resultados['avisos']}")
    relatorio.append(f"  Erros críticos: {resultados['erros_criticos']}")

    # Detalhes por categoria
    if resultados.get("detalhes"):
        relatorio.append("\nDETALHES POR CATEGORIA:")
        relatorio.append("=" * 50)

        for categoria, detalhes in resultados["detalhes"].items():
            nome_categoria = categoria.replace("_", " ").title()
            status_cat = detalhes.get("status", "desconhecido")
            emoji_cat = "✅" if status_cat == "aprovado" else "❌"

            relatorio.append(f"\n{emoji_cat} {nome_categoria}")
            relatorio.append("-" * 30)

            # Exibir detalhes específicos da categoria
            if "detalhes" in detalhes:
                for detalhe in detalhes["detalhes"]:
                    relatorio.append(f"  {detalhe}")

            # Estatísticas específicas
            for chave, valor in detalhes.items():
                if chave not in ["status", "detalhes"] and isinstance(
                    valor, (int, float)
                ):
                    nome_metrica = chave.replace("_", " ").title()
                    relatorio.append(f"  {nome_metrica}: {valor}")

    # Erros gerais
    if resultados.get("erros"):
        relatorio.append("\nERROS GERAIS:")
        for erro in resultados["erros"]:
            relatorio.append(f"  - {erro}")

    # Recomendações
    relatorio.append("\nRECOMENDAÇÕES:")

    if status_geral == "aprovado":
        relatorio.append("  ✅ Sistema está funcionando corretamente")
    elif status_geral == "aprovado_com_avisos":
        relatorio.append("  ⚠️  Sistema funcional, mas há itens que precisam de atenção")
    elif status_geral == "falhou":
        relatorio.append("  ❌ Há problemas que precisam ser corrigidos")
        relatorio.append("  📋 Verifique os detalhes acima e corrija os itens falhando")
    elif status_geral == "crítico":
        relatorio.append("  🚨 Há problemas críticos que impedem o funcionamento")
        relatorio.append("  🔧 Correção imediata necessária")

    relatorio.append("\n" + "=" * 70)

    return "\n".join(relatorio)


def main():
    """Função principal do script de validação."""
    parser = argparse.ArgumentParser(
        description="Validação de integridade do sistema POC Fábrica de Bolos ML"
    )

    parser.add_argument(
        "--completa",
        action="store_true",
        help="Executar validação completa (padrão)",
    )

    parser.add_argument(
        "--rapida",
        action="store_true",
        help="Executar validação rápida (pula validações demoradas)",
    )

    parser.add_argument(
        "--modulos",
        nargs="+",
        help="Lista específica de módulos para testar",
    )

    parser.add_argument(
        "--salvar-relatorio",
        action="store_true",
        help="Salvar relatório em arquivo",
    )

    args = parser.parse_args()

    print("=== Validação de Integridade do Sistema - POC Fábrica de Bolos ML ===")
    print(f"Iniciando validação em {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")

    if args.rapida:
        print("Modo: Validação rápida")
    else:
        print("Modo: Validação completa")

    # Executar validação
    validador = ValidadorIntegridade()
    resultados = validador.executar_validacao_completa(
        validacao_rapida=args.rapida,
        modulos_especificos=args.modulos,
    )

    # Exibir resultados
    status_geral = resultados.get("status_geral", "desconhecido")
    print(f"\nValidação concluída - Status: {status_geral.upper()}")
    print(f"  Validações executadas: {resultados['validacoes_executadas']}")
    print(f"  Aprovadas: {resultados['validacoes_aprovadas']}")
    print(f"  Falharam: {resultados['validacoes_falharam']}")

    # Gerar e exibir relatório
    relatorio = gerar_relatorio_integridade(resultados)

    if args.salvar_relatorio:
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        nome_arquivo = f"relatorio_integridade_sistema_{timestamp}.txt"
        caminho_arquivo = Path("logs") / nome_arquivo

        try:
            with open(caminho_arquivo, "w", encoding="utf-8") as f:
                f.write(relatorio)
            print(f"\nRelatório salvo em: {caminho_arquivo}")
        except Exception as e:
            print(f"Erro ao salvar relatório: {e}")
    else:
        print("\n" + relatorio)

    # Código de saída baseado no status
    if status_geral in ["aprovado", "aprovado_com_avisos"]:
        return 0
    else:
        return 1


if __name__ == "__main__":
    exit_code = main()
    sys.exit(exit_code)
