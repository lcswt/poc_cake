"""
Configuração para validação de nomenclatura.

Este módulo permite personalizar as regras de validação de nomenclatura
para adaptar às necessidades específicas do projeto.
"""

import json
import os
from typing import Dict, List, Set, Any
from dataclasses import dataclass, field


@dataclass
class ConfiguracaoNomenclatura:
    """
    Configurações para validação de nomenclatura em português brasileiro.

    Permite personalizar regras, padrões e exceções para o projeto.
    """

    # Configurações básicas de validação
    tamanho_min_nome: int = 2
    tamanho_max_nome: int = 50
    permitir_underscores: bool = True
    permitir_numeros: bool = True
    exigir_snake_case: bool = True
    verificar_termos_ingles: bool = True

    # Termos em inglês permitidos (exceções)
    termos_ingles_permitidos: Set[str] = field(
        default_factory=lambda: {
            "id",
            "url",
            "api",
            "http",
            "json",
            "xml",
            "csv",
            "sql",
            "html",
            "css",
            "pdf",
            "zip",
            "log",
            "debug",
            "info",
            "warning",
            "error",
            "ok",
            "status",
        }
    )

    # Prefixos e sufixos aceitos para classes
    prefixos_classes_aceitos: List[str] = field(
        default_factory=lambda: [
            "Gerador",
            "Validador",
            "Processador",
            "Calculadora",
            "Analisador",
            "Gerenciador",
            "Configuracao",
            "Sistema",
            "Modulo",
            "Servico",
        ]
    )

    sufixos_classes_aceitos: List[str] = field(
        default_factory=lambda: [
            "Brasileiros",
            "Configuracao",
            "Logging",
            "Dados",
            "Custos",
            "Vendas",
            "Modelo",
            "Dashboard",
            "Relatorio",
            "Validacao",
        ]
    )

    # Prefixos aceitos para funções
    prefixos_funcoes_aceitos: List[str] = field(
        default_factory=lambda: [
            "gerar",
            "validar",
            "processar",
            "calcular",
            "analisar",
            "criar",
            "obter",
            "definir",
            "carregar",
            "salvar",
            "executar",
            "configurar",
            "inicializar",
            "finalizar",
            "limpar",
            "atualizar",
            "verificar",
        ]
    )

    # Sufixos aceitos para funções
    sufixos_funcoes_aceitos: List[str] = field(
        default_factory=lambda: [
            "_dados",
            "_arquivo",
            "_configuracao",
            "_resultado",
            "_periodo",
            "_relatorio",
            "_modelo",
            "_validacao",
            "_processamento",
            "_analise",
        ]
    )

    # Padrões aceitos para variáveis
    padroes_variaveis_aceitos: List[str] = field(
        default_factory=lambda: [
            "eh_",
            "tem_",
            "pode_",
            "deve_",
            "esta_",
            "foi_",
            "sera_",
            "total_",
            "numero_",
            "quantidade_",
            "valor_",
            "data_",
            "hora_",
        ]
    )

    # Nomes de arquivos/módulos que devem ser ignorados
    arquivos_ignorados: Set[str] = field(
        default_factory=lambda: {
            "__init__.py",
            "__main__.py",
            "setup.py",
            "conftest.py",
            "test_*.py",
            "*_test.py",
            "exemplo_*.py",
            "demo_*.py",
        }
    )

    # Diretórios que devem ser ignorados
    diretorios_ignorados: Set[str] = field(
        default_factory=lambda: {
            "__pycache__",
            ".git",
            ".pytest_cache",
            ".hypothesis",
            "venv",
            "env",
            ".venv",
            ".env",
            "node_modules",
            "dist",
            "build",
        }
    )

    # Severidade das violações (para priorização)
    severidade_violacoes: Dict[str, str] = field(
        default_factory=lambda: {
            "termo_ingles": "alta",
            "nome_muito_curto": "media",
            "nome_muito_longo": "media",
            "caracteres_invalidos": "alta",
            "formato_incorreto": "alta",
            "palavra_reservada": "critica",
            "inconsistencia_padrao": "baixa",
        }
    )


def carregar_configuracao_nomenclatura(
    arquivo_config: str = None,
) -> ConfiguracaoNomenclatura:
    """
    Carrega configuração de nomenclatura de arquivo ou usa padrões.

    Args:
        arquivo_config: Caminho para arquivo de configuração JSON (opcional)

    Returns:
        Configuração de nomenclatura
    """
    config = ConfiguracaoNomenclatura()

    if arquivo_config and os.path.exists(arquivo_config):
        try:
            with open(arquivo_config, "r", encoding="utf-8") as f:
                config_dict = json.load(f)

            # Aplicar configurações personalizadas
            for chave, valor in config_dict.items():
                if hasattr(config, chave):
                    # Converter listas para sets quando necessário
                    if chave in [
                        "termos_ingles_permitidos",
                        "arquivos_ignorados",
                        "diretorios_ignorados",
                    ]:
                        valor = set(valor)
                    setattr(config, chave, valor)

        except Exception as e:
            print(f"Erro ao carregar configuração de {arquivo_config}: {e}")
            print("Usando configuração padrão.")

    return config


def salvar_configuracao_nomenclatura(
    config: ConfiguracaoNomenclatura, arquivo_saida: str
) -> None:
    """
    Salva configuração de nomenclatura em arquivo JSON.

    Args:
        config: Configuração a ser salva
        arquivo_saida: Caminho do arquivo de saída
    """
    try:
        config_dict = {
            "tamanho_min_nome": config.tamanho_min_nome,
            "tamanho_max_nome": config.tamanho_max_nome,
            "permitir_underscores": config.permitir_underscores,
            "permitir_numeros": config.permitir_numeros,
            "exigir_snake_case": config.exigir_snake_case,
            "verificar_termos_ingles": config.verificar_termos_ingles,
            "termos_ingles_permitidos": list(config.termos_ingles_permitidos),
            "prefixos_classes_aceitos": config.prefixos_classes_aceitos,
            "sufixos_classes_aceitos": config.sufixos_classes_aceitos,
            "prefixos_funcoes_aceitos": config.prefixos_funcoes_aceitos,
            "sufixos_funcoes_aceitos": config.sufixos_funcoes_aceitos,
            "padroes_variaveis_aceitos": config.padroes_variaveis_aceitos,
            "arquivos_ignorados": list(config.arquivos_ignorados),
            "diretorios_ignorados": list(config.diretorios_ignorados),
            "severidade_violacoes": config.severidade_violacoes,
        }

        with open(arquivo_saida, "w", encoding="utf-8") as f:
            json.dump(config_dict, f, indent=2, ensure_ascii=False)

        print(f"Configuração salva em: {arquivo_saida}")

    except Exception as e:
        print(f"Erro ao salvar configuração: {e}")
        raise


def criar_configuracao_exemplo() -> None:
    """Cria arquivo de exemplo de configuração de nomenclatura."""
    config = ConfiguracaoNomenclatura()

    # Adicionar algumas personalizações de exemplo
    config.termos_ingles_permitidos.update({"test", "mock", "fixture"})
    config.prefixos_classes_aceitos.append("Exemplo")

    arquivo_exemplo = "configuracao_nomenclatura_exemplo.json"
    salvar_configuracao_nomenclatura(config, arquivo_exemplo)

    print(f"Arquivo de exemplo criado: {arquivo_exemplo}")
    print("Edite este arquivo para personalizar as regras de nomenclatura.")


if __name__ == "__main__":
    # Criar arquivo de exemplo
    criar_configuracao_exemplo()
