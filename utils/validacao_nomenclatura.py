"""
Módulo de Validação de Nomenclatura - POC Fábrica de Bolos ML

Este módulo implementa:
- Verificação de nomes em português brasileiro
- Padrões de nomenclatura consistentes
- Validação automática de convenções
- Detecção de termos em inglês ou outras línguas

Requisitos: 6.1
"""

import re
import ast
import os
import sys
from typing import Dict, List, Set, Tuple, Optional, Any
from pathlib import Path
import logging
from dataclasses import dataclass
from enum import Enum


class TipoViolacao(Enum):
    """Tipos de violações de nomenclatura detectadas."""

    TERMO_INGLES = "termo_ingles"
    NOME_MUITO_CURTO = "nome_muito_curto"
    NOME_MUITO_LONGO = "nome_muito_longo"
    CARACTERES_INVALIDOS = "caracteres_invalidos"
    FORMATO_INCORRETO = "formato_incorreto"
    PALAVRA_RESERVADA = "palavra_reservada"
    INCONSISTENCIA_PADRAO = "inconsistencia_padrao"


@dataclass
class ViolacaoNomenclatura:
    """Representa uma violação de nomenclatura encontrada."""

    tipo: TipoViolacao
    nome: str
    arquivo: str
    linha: int
    coluna: int
    descricao: str
    sugestao: Optional[str] = None


class ValidadorNomenclatura:
    """
    Classe principal para validação de nomenclatura em português brasileiro.

    Implementa verificações de:
    - Nomes de variáveis, funções e classes
    - Padrões de nomenclatura consistentes
    - Detecção de termos em inglês
    - Validação de convenções do projeto
    """

    def __init__(self):
        """Inicializa o validador com configurações padrão."""
        self.logger = self._configurar_logger()

        # Termos em inglês comumente usados (para detectar violações)
        self.termos_ingles_comuns = {
            "data",
            "file",
            "path",
            "name",
            "type",
            "value",
            "result",
            "output",
            "input",
            "config",
            "settings",
            "params",
            "args",
            "kwargs",
            "item",
            "list",
            "dict",
            "string",
            "number",
            "count",
            "index",
            "key",
            "error",
            "exception",
            "warning",
            "info",
            "debug",
            "log",
            "logger",
            "class",
            "function",
            "method",
            "property",
            "attribute",
            "field",
            "model",
            "view",
            "controller",
            "service",
            "repository",
            "factory",
            "builder",
            "manager",
            "handler",
            "processor",
            "generator",
            "parser",
            "validator",
            "formatter",
            "converter",
            "transformer",
            "mapper",
            "filter",
            "sort",
            "search",
            "find",
            "get",
            "set",
            "add",
            "remove",
            "delete",
            "update",
            "create",
            "save",
            "load",
            "read",
            "write",
            "open",
            "close",
            "start",
            "stop",
            "run",
            "execute",
            "process",
            "calculate",
            "compute",
            "analyze",
            "validate",
            "check",
            "test",
            "compare",
            "match",
            "replace",
            "split",
            "join",
            "merge",
            "combine",
        }

        # Termos em português aceitos (equivalentes aos termos em inglês)
        self.termos_portugues_aceitos = {
            "dados",
            "arquivo",
            "caminho",
            "nome",
            "tipo",
            "valor",
            "resultado",
            "saida",
            "entrada",
            "configuracao",
            "config",
            "parametros",
            "argumentos",
            "item",
            "lista",
            "dicionario",
            "texto",
            "numero",
            "contador",
            "indice",
            "chave",
            "erro",
            "excecao",
            "aviso",
            "informacao",
            "depuracao",
            "log",
            "logger",
            "classe",
            "funcao",
            "metodo",
            "propriedade",
            "atributo",
            "campo",
            "modelo",
            "visao",
            "controlador",
            "servico",
            "repositorio",
            "fabrica",
            "construtor",
            "gerenciador",
            "manipulador",
            "processador",
            "gerador",
            "analisador",
            "validador",
            "formatador",
            "conversor",
            "transformador",
            "mapeador",
            "filtro",
            "ordenacao",
            "busca",
            "encontrar",
            "obter",
            "definir",
            "adicionar",
            "remover",
            "deletar",
            "atualizar",
            "criar",
            "salvar",
            "carregar",
            "ler",
            "escrever",
            "abrir",
            "fechar",
            "iniciar",
            "parar",
            "executar",
            "processar",
            "calcular",
            "computar",
            "analisar",
            "validar",
            "verificar",
            "testar",
            "comparar",
            "corresponder",
            "substituir",
            "dividir",
            "juntar",
            "mesclar",
            "combinar",
        }

        # Palavras reservadas do Python que devem ser evitadas
        self.palavras_reservadas_python = {
            "and",
            "as",
            "assert",
            "break",
            "class",
            "continue",
            "def",
            "del",
            "elif",
            "else",
            "except",
            "exec",
            "finally",
            "for",
            "from",
            "global",
            "if",
            "import",
            "in",
            "is",
            "lambda",
            "not",
            "or",
            "pass",
            "print",
            "raise",
            "return",
            "try",
            "while",
            "with",
            "yield",
            "True",
            "False",
            "None",
        }

        # Padrões específicos do projeto (baseados no código existente)
        self.padroes_projeto = {
            "prefixos_classes": [
                "Gerador",
                "Validador",
                "Processador",
                "Calculadora",
                "Analisador",
            ],
            "sufixos_classes": [
                "Brasileiros",
                "Configuracao",
                "Logging",
                "Dados",
                "Custos",
            ],
            "prefixos_funcoes": [
                "gerar",
                "validar",
                "processar",
                "calcular",
                "analisar",
                "criar",
                "obter",
            ],
            "sufixos_funcoes": [
                "_dados",
                "_arquivo",
                "_configuracao",
                "_resultado",
                "_periodo",
            ],
            "padroes_variaveis": ["eh_", "tem_", "pode_", "deve_", "esta_"],
        }

        # Configurações de validação
        self.config_validacao = {
            "tamanho_min_nome": 2,
            "tamanho_max_nome": 50,
            "permitir_underscores": True,
            "permitir_numeros": True,
            "exigir_snake_case": True,
            "verificar_termos_ingles": True,
        }

    def _configurar_logger(self) -> logging.Logger:
        """
        Configura logger para o validador de nomenclatura.

        Returns:
            Logger configurado
        """
        try:
            from .logging_utils import configurar_logger_modulo

            return configurar_logger_modulo(__name__)
        except ImportError:
            # Fallback para configuração básica
            logger = logging.getLogger(__name__)
            logger.setLevel(logging.INFO)
            return logger

    def eh_termo_ingles(self, termo: str) -> bool:
        """
        Verifica se um termo está em inglês.

        Args:
            termo: Termo a ser verificado

        Returns:
            True se o termo estiver em inglês
        """
        termo_lower = termo.lower()

        # Verificar se está na lista de termos em inglês
        if termo_lower in self.termos_ingles_comuns:
            # Verificar se não tem equivalente em português aceito
            return termo_lower not in self.termos_portugues_aceitos

        return False

    def eh_snake_case_valido(self, nome: str) -> bool:
        """
        Verifica se um nome segue o padrão snake_case válido.

        Args:
            nome: Nome a ser verificado

        Returns:
            True se seguir snake_case válido
        """
        # Padrão snake_case: letras minúsculas, números e underscores
        padrao = r"^[a-z][a-z0-9_]*[a-z0-9]$|^[a-z]$"
        return bool(re.match(padrao, nome))

    def eh_pascal_case_valido(self, nome: str) -> bool:
        """
        Verifica se um nome segue o padrão PascalCase válido.

        Args:
            nome: Nome a ser verificado

        Returns:
            True se seguir PascalCase válido
        """
        # Padrão PascalCase: primeira letra maiúscula, sem underscores
        padrao = r"^[A-Z][a-zA-Z0-9]*$"
        return bool(re.match(padrao, nome))

    def validar_nome_variavel(
        self, nome: str, arquivo: str, linha: int, coluna: int
    ) -> List[ViolacaoNomenclatura]:
        """
        Valida nome de variável segundo as convenções do projeto.

        Args:
            nome: Nome da variável
            arquivo: Arquivo onde está definida
            linha: Linha no arquivo
            coluna: Coluna no arquivo

        Returns:
            Lista de violações encontradas
        """
        violacoes = []

        # Verificar tamanho
        if len(nome) < self.config_validacao["tamanho_min_nome"]:
            violacoes.append(
                ViolacaoNomenclatura(
                    tipo=TipoViolacao.NOME_MUITO_CURTO,
                    nome=nome,
                    arquivo=arquivo,
                    linha=linha,
                    coluna=coluna,
                    descricao=f"Nome muito curto: '{nome}' (mínimo {self.config_validacao['tamanho_min_nome']} caracteres)",
                    sugestao="Use nomes mais descritivos",
                )
            )

        if len(nome) > self.config_validacao["tamanho_max_nome"]:
            violacoes.append(
                ViolacaoNomenclatura(
                    tipo=TipoViolacao.NOME_MUITO_LONGO,
                    nome=nome,
                    arquivo=arquivo,
                    linha=linha,
                    coluna=coluna,
                    descricao=f"Nome muito longo: '{nome}' (máximo {self.config_validacao['tamanho_max_nome']} caracteres)",
                    sugestao="Use nomes mais concisos",
                )
            )

        # Verificar formato snake_case
        if self.config_validacao["exigir_snake_case"] and not self.eh_snake_case_valido(
            nome
        ):
            violacoes.append(
                ViolacaoNomenclatura(
                    tipo=TipoViolacao.FORMATO_INCORRETO,
                    nome=nome,
                    arquivo=arquivo,
                    linha=linha,
                    coluna=coluna,
                    descricao=f"Variável '{nome}' não segue padrão snake_case",
                    sugestao=f"Use: {self._converter_para_snake_case(nome)}",
                )
            )

        # Verificar termos em inglês
        if self.config_validacao["verificar_termos_ingles"]:
            partes = nome.split("_")
            for parte in partes:
                if self.eh_termo_ingles(parte):
                    sugestao_pt = self._sugerir_equivalente_portugues(parte)
                    violacoes.append(
                        ViolacaoNomenclatura(
                            tipo=TipoViolacao.TERMO_INGLES,
                            nome=nome,
                            arquivo=arquivo,
                            linha=linha,
                            coluna=coluna,
                            descricao=f"Termo em inglês detectado: '{parte}' em '{nome}'",
                            sugestao=(
                                f"Use: {sugestao_pt}"
                                if sugestao_pt
                                else "Traduza para português"
                            ),
                        )
                    )

        # Verificar palavras reservadas
        if nome in self.palavras_reservadas_python:
            violacoes.append(
                ViolacaoNomenclatura(
                    tipo=TipoViolacao.PALAVRA_RESERVADA,
                    nome=nome,
                    arquivo=arquivo,
                    linha=linha,
                    coluna=coluna,
                    descricao=f"Nome '{nome}' é palavra reservada do Python",
                    sugestao=f"Use: {nome}_valor ou {nome}_param",
                )
            )

        return violacoes

    def validar_nome_funcao(
        self, nome: str, arquivo: str, linha: int, coluna: int
    ) -> List[ViolacaoNomenclatura]:
        """
        Valida nome de função segundo as convenções do projeto.

        Args:
            nome: Nome da função
            arquivo: Arquivo onde está definida
            linha: Linha no arquivo
            coluna: Coluna no arquivo

        Returns:
            Lista de violações encontradas
        """
        violacoes = []

        # Aplicar validações básicas de variável
        violacoes.extend(self.validar_nome_variavel(nome, arquivo, linha, coluna))

        # Verificar padrões específicos de funções
        tem_prefixo_valido = any(
            nome.startswith(prefixo)
            for prefixo in self.padroes_projeto["prefixos_funcoes"]
        )
        tem_sufixo_valido = any(
            nome.endswith(sufixo) for sufixo in self.padroes_projeto["sufixos_funcoes"]
        )

        # Funções devem ter verbos descritivos
        if not tem_prefixo_valido and len(nome) > 5:
            violacoes.append(
                ViolacaoNomenclatura(
                    tipo=TipoViolacao.INCONSISTENCIA_PADRAO,
                    nome=nome,
                    arquivo=arquivo,
                    linha=linha,
                    coluna=coluna,
                    descricao=f"Função '{nome}' não segue padrão de nomenclatura do projeto",
                    sugestao=f"Use prefixos como: {', '.join(self.padroes_projeto['prefixos_funcoes'][:3])}",
                )
            )

        return violacoes

    def validar_nome_classe(
        self, nome: str, arquivo: str, linha: int, coluna: int
    ) -> List[ViolacaoNomenclatura]:
        """
        Valida nome de classe segundo as convenções do projeto.

        Args:
            nome: Nome da classe
            arquivo: Arquivo onde está definida
            linha: Linha no arquivo
            coluna: Coluna no arquivo

        Returns:
            Lista de violações encontradas
        """
        violacoes = []

        # Verificar formato PascalCase
        if not self.eh_pascal_case_valido(nome):
            violacoes.append(
                ViolacaoNomenclatura(
                    tipo=TipoViolacao.FORMATO_INCORRETO,
                    nome=nome,
                    arquivo=arquivo,
                    linha=linha,
                    coluna=coluna,
                    descricao=f"Classe '{nome}' não segue padrão PascalCase",
                    sugestao=f"Use: {self._converter_para_pascal_case(nome)}",
                )
            )

        # Verificar tamanho
        if len(nome) < 3:
            violacoes.append(
                ViolacaoNomenclatura(
                    tipo=TipoViolacao.NOME_MUITO_CURTO,
                    nome=nome,
                    arquivo=arquivo,
                    linha=linha,
                    coluna=coluna,
                    descricao=f"Nome de classe muito curto: '{nome}'",
                    sugestao="Use nomes mais descritivos para classes",
                )
            )

        # Verificar termos em inglês
        if self.config_validacao["verificar_termos_ingles"]:
            # Dividir PascalCase em palavras
            palavras = re.findall(r"[A-Z][a-z]*", nome)
            for palavra in palavras:
                if self.eh_termo_ingles(palavra.lower()):
                    sugestao_pt = self._sugerir_equivalente_portugues(palavra.lower())
                    violacoes.append(
                        ViolacaoNomenclatura(
                            tipo=TipoViolacao.TERMO_INGLES,
                            nome=nome,
                            arquivo=arquivo,
                            linha=linha,
                            coluna=coluna,
                            descricao=f"Termo em inglês detectado: '{palavra}' em classe '{nome}'",
                            sugestao=(
                                f"Use: {sugestao_pt}"
                                if sugestao_pt
                                else "Traduza para português"
                            ),
                        )
                    )

        # Verificar padrões do projeto
        tem_prefixo_valido = any(
            nome.startswith(prefixo)
            for prefixo in self.padroes_projeto["prefixos_classes"]
        )
        tem_sufixo_valido = any(
            nome.endswith(sufixo) for sufixo in self.padroes_projeto["sufixos_classes"]
        )

        if not (tem_prefixo_valido or tem_sufixo_valido) and len(nome) > 8:
            violacoes.append(
                ViolacaoNomenclatura(
                    tipo=TipoViolacao.INCONSISTENCIA_PADRAO,
                    nome=nome,
                    arquivo=arquivo,
                    linha=linha,
                    coluna=coluna,
                    descricao=f"Classe '{nome}' não segue padrão de nomenclatura do projeto",
                    sugestao=f"Use prefixos/sufixos como: {', '.join(self.padroes_projeto['prefixos_classes'][:2])}",
                )
            )

        return violacoes

    def _converter_para_snake_case(self, nome: str) -> str:
        """
        Converte um nome para snake_case.

        Args:
            nome: Nome a ser convertido

        Returns:
            Nome em snake_case
        """
        # Inserir underscore antes de letras maiúsculas
        nome = re.sub(r"([a-z0-9])([A-Z])", r"\1_\2", nome)
        # Converter para minúsculas
        return nome.lower()

    def _converter_para_pascal_case(self, nome: str) -> str:
        """
        Converte um nome para PascalCase.

        Args:
            nome: Nome a ser convertido

        Returns:
            Nome em PascalCase
        """
        # Dividir por underscores e capitalizar cada parte
        partes = nome.split("_")
        return "".join(parte.capitalize() for parte in partes if parte)

    def _sugerir_equivalente_portugues(self, termo_ingles: str) -> Optional[str]:
        """
        Sugere equivalente em português para um termo em inglês.

        Args:
            termo_ingles: Termo em inglês

        Returns:
            Sugestão em português ou None se não encontrada
        """
        # Mapeamento de termos comuns inglês -> português
        mapeamento = {
            "data": "dados",
            "file": "arquivo",
            "path": "caminho",
            "name": "nome",
            "type": "tipo",
            "value": "valor",
            "result": "resultado",
            "output": "saida",
            "input": "entrada",
            "config": "configuracao",
            "settings": "configuracoes",
            "params": "parametros",
            "args": "argumentos",
            "item": "item",
            "list": "lista",
            "dict": "dicionario",
            "string": "texto",
            "number": "numero",
            "count": "contador",
            "index": "indice",
            "key": "chave",
            "error": "erro",
            "exception": "excecao",
            "warning": "aviso",
            "info": "informacao",
            "debug": "depuracao",
            "class": "classe",
            "function": "funcao",
            "method": "metodo",
            "property": "propriedade",
            "attribute": "atributo",
            "field": "campo",
            "model": "modelo",
            "view": "visao",
            "controller": "controlador",
            "service": "servico",
            "repository": "repositorio",
            "factory": "fabrica",
            "builder": "construtor",
            "manager": "gerenciador",
            "handler": "manipulador",
            "processor": "processador",
            "generator": "gerador",
            "parser": "analisador",
            "validator": "validador",
            "formatter": "formatador",
            "converter": "conversor",
            "transformer": "transformador",
            "mapper": "mapeador",
            "filter": "filtro",
            "sort": "ordenacao",
            "search": "busca",
            "find": "encontrar",
            "get": "obter",
            "set": "definir",
            "add": "adicionar",
            "remove": "remover",
            "delete": "deletar",
            "update": "atualizar",
            "create": "criar",
            "save": "salvar",
            "load": "carregar",
            "read": "ler",
            "write": "escrever",
            "open": "abrir",
            "close": "fechar",
            "start": "iniciar",
            "stop": "parar",
            "run": "executar",
            "execute": "executar",
            "process": "processar",
            "calculate": "calcular",
            "compute": "computar",
            "analyze": "analisar",
            "validate": "validar",
            "check": "verificar",
            "test": "testar",
            "compare": "comparar",
            "match": "corresponder",
            "replace": "substituir",
            "split": "dividir",
            "join": "juntar",
            "merge": "mesclar",
            "combine": "combinar",
        }

        return mapeamento.get(termo_ingles.lower())

    def analisar_arquivo_python(
        self, caminho_arquivo: str
    ) -> List[ViolacaoNomenclatura]:
        """
        Analisa um arquivo Python e identifica violações de nomenclatura.

        Args:
            caminho_arquivo: Caminho para o arquivo Python

        Returns:
            Lista de violações encontradas
        """
        violacoes = []

        try:
            with open(caminho_arquivo, "r", encoding="utf-8") as arquivo:
                conteudo = arquivo.read()

            # Parsear o código Python
            arvore = ast.parse(conteudo, filename=caminho_arquivo)

            # Analisar nós da árvore AST
            for no in ast.walk(arvore):
                violacoes.extend(self._analisar_no_ast(no, caminho_arquivo))

        except SyntaxError as e:
            self.logger.warning(f"Erro de sintaxe em {caminho_arquivo}: {e}")
        except Exception as e:
            self.logger.error(f"Erro ao analisar {caminho_arquivo}: {e}")

        return violacoes

    def _analisar_no_ast(self, no: ast.AST, arquivo: str) -> List[ViolacaoNomenclatura]:
        """
        Analisa um nó da árvore AST para violações de nomenclatura.

        Args:
            no: Nó da árvore AST
            arquivo: Caminho do arquivo

        Returns:
            Lista de violações encontradas
        """
        violacoes = []

        # Analisar definições de classes
        if isinstance(no, ast.ClassDef):
            violacoes.extend(
                self.validar_nome_classe(no.name, arquivo, no.lineno, no.col_offset)
            )

        # Analisar definições de funções
        elif isinstance(no, ast.FunctionDef):
            violacoes.extend(
                self.validar_nome_funcao(no.name, arquivo, no.lineno, no.col_offset)
            )

        # Analisar atribuições de variáveis
        elif isinstance(no, ast.Assign):
            for target in no.targets:
                if isinstance(target, ast.Name):
                    violacoes.extend(
                        self.validar_nome_variavel(
                            target.id, arquivo, target.lineno, target.col_offset
                        )
                    )

        # Analisar argumentos de funções
        elif isinstance(no, ast.arguments):
            for arg in no.args:
                violacoes.extend(
                    self.validar_nome_variavel(
                        arg.arg, arquivo, arg.lineno, arg.col_offset
                    )
                )

        return violacoes

    def validar_diretorio(
        self, caminho_diretorio: str, extensoes: List[str] = None
    ) -> Dict[str, List[ViolacaoNomenclatura]]:
        """
        Valida todos os arquivos Python em um diretório.

        Args:
            caminho_diretorio: Caminho do diretório
            extensoes: Lista de extensões a verificar (padrão: ['.py'])

        Returns:
            Dicionário com violações por arquivo
        """
        if extensoes is None:
            extensoes = [".py"]

        violacoes_por_arquivo = {}

        # Percorrer diretório recursivamente
        for root, dirs, files in os.walk(caminho_diretorio):
            # Ignorar diretórios especiais
            dirs[:] = [d for d in dirs if not d.startswith(".") and d != "__pycache__"]

            for arquivo in files:
                if any(arquivo.endswith(ext) for ext in extensoes):
                    caminho_completo = os.path.join(root, arquivo)
                    caminho_relativo = os.path.relpath(
                        caminho_completo, caminho_diretorio
                    )

                    violacoes = self.analisar_arquivo_python(caminho_completo)
                    if violacoes:
                        violacoes_por_arquivo[caminho_relativo] = violacoes

        return violacoes_por_arquivo

    def gerar_relatorio_violacoes(
        self, violacoes_por_arquivo: Dict[str, List[ViolacaoNomenclatura]]
    ) -> str:
        """
        Gera relatório detalhado das violações encontradas.

        Args:
            violacoes_por_arquivo: Violações organizadas por arquivo

        Returns:
            Relatório em formato texto
        """
        relatorio = []
        relatorio.append("=== RELATÓRIO DE VALIDAÇÃO DE NOMENCLATURA ===\n")

        total_violacoes = sum(
            len(violacoes) for violacoes in violacoes_por_arquivo.values()
        )
        total_arquivos = len(violacoes_por_arquivo)

        relatorio.append(f"Total de arquivos analisados: {total_arquivos}")
        relatorio.append(f"Total de violações encontradas: {total_violacoes}\n")

        # Estatísticas por tipo de violação
        contadores_tipo = {}
        for violacoes in violacoes_por_arquivo.values():
            for violacao in violacoes:
                tipo = violacao.tipo.value
                contadores_tipo[tipo] = contadores_tipo.get(tipo, 0) + 1

        if contadores_tipo:
            relatorio.append("=== VIOLAÇÕES POR TIPO ===")
            for tipo, count in sorted(contadores_tipo.items()):
                relatorio.append(f"{tipo}: {count}")
            relatorio.append("")

        # Detalhes por arquivo
        for arquivo, violacoes in sorted(violacoes_por_arquivo.items()):
            relatorio.append(f"=== {arquivo} ===")
            relatorio.append(f"Violações encontradas: {len(violacoes)}\n")

            for violacao in violacoes:
                relatorio.append(f"  Linha {violacao.linha}, Coluna {violacao.coluna}:")
                relatorio.append(f"    Tipo: {violacao.tipo.value}")
                relatorio.append(f"    Nome: '{violacao.nome}'")
                relatorio.append(f"    Descrição: {violacao.descricao}")
                if violacao.sugestao:
                    relatorio.append(f"    Sugestão: {violacao.sugestao}")
                relatorio.append("")

        return "\n".join(relatorio)

    def validar_projeto_completo(self, diretorio_raiz: str = ".") -> Dict[str, Any]:
        """
        Executa validação completa do projeto.

        Args:
            diretorio_raiz: Diretório raiz do projeto

        Returns:
            Dicionário com resultados da validação
        """
        self.logger.info(
            f"Iniciando validação de nomenclatura do projeto: {diretorio_raiz}"
        )

        # Validar arquivos Python
        violacoes_por_arquivo = self.validar_diretorio(diretorio_raiz)

        # Gerar estatísticas
        total_violacoes = sum(
            len(violacoes) for violacoes in violacoes_por_arquivo.values()
        )
        total_arquivos_com_violacoes = len(violacoes_por_arquivo)

        # Contar arquivos Python totais
        total_arquivos_python = 0
        for root, dirs, files in os.walk(diretorio_raiz):
            dirs[:] = [d for d in dirs if not d.startswith(".") and d != "__pycache__"]
            total_arquivos_python += sum(1 for f in files if f.endswith(".py"))

        # Calcular taxa de conformidade
        taxa_conformidade = (
            (
                (total_arquivos_python - total_arquivos_com_violacoes)
                / total_arquivos_python
                * 100
            )
            if total_arquivos_python > 0
            else 100
        )

        resultados = {
            "total_arquivos_python": total_arquivos_python,
            "arquivos_com_violacoes": total_arquivos_com_violacoes,
            "total_violacoes": total_violacoes,
            "taxa_conformidade": round(taxa_conformidade, 2),
            "violacoes_por_arquivo": violacoes_por_arquivo,
            "relatorio": self.gerar_relatorio_violacoes(violacoes_por_arquivo),
        }

        self.logger.info(
            f"Validação concluída: {total_violacoes} violações em {total_arquivos_com_violacoes} arquivos"
        )
        self.logger.info(f"Taxa de conformidade: {taxa_conformidade:.2f}%")

        return resultados

    def salvar_relatorio(self, resultados: Dict[str, Any], arquivo_saida: str) -> None:
        """
        Salva relatório de validação em arquivo.

        Args:
            resultados: Resultados da validação
            arquivo_saida: Caminho do arquivo de saída
        """
        try:
            with open(arquivo_saida, "w", encoding="utf-8") as arquivo:
                arquivo.write(resultados["relatorio"])

            self.logger.info(f"Relatório salvo em: {arquivo_saida}")

        except Exception as e:
            self.logger.error(f"Erro ao salvar relatório: {e}")
            raise


def validar_nomenclatura_projeto(
    diretorio_raiz: str = ".", salvar_relatorio: bool = True
) -> Dict[str, Any]:
    """
    Função utilitária para validar nomenclatura de todo o projeto.

    Args:
        diretorio_raiz: Diretório raiz do projeto
        salvar_relatorio: Se deve salvar relatório em arquivo

    Returns:
        Resultados da validação
    """
    validador = ValidadorNomenclatura()
    resultados = validador.validar_projeto_completo(diretorio_raiz)

    if salvar_relatorio:
        arquivo_relatorio = os.path.join("logs", "relatorio_nomenclatura.txt")
        os.makedirs(os.path.dirname(arquivo_relatorio), exist_ok=True)
        validador.salvar_relatorio(resultados, arquivo_relatorio)

    return resultados


def verificar_nome_portugues(nome: str) -> bool:
    """
    Função utilitária para verificar se um nome está em português.

    Args:
        nome: Nome a ser verificado

    Returns:
        True se o nome estiver em português
    """
    validador = ValidadorNomenclatura()

    # Verificar se contém termos em inglês
    partes = nome.lower().split("_")
    for parte in partes:
        if validador.eh_termo_ingles(parte):
            return False

    return True


def sugerir_nome_portugues(nome_ingles: str) -> str:
    """
    Função utilitária para sugerir equivalente em português.

    Args:
        nome_ingles: Nome em inglês

    Returns:
        Sugestão em português
    """
    validador = ValidadorNomenclatura()

    # Dividir nome em partes
    partes = nome_ingles.lower().split("_")
    partes_traduzidas = []

    for parte in partes:
        traducao = validador._sugerir_equivalente_portugues(parte)
        partes_traduzidas.append(traducao if traducao else parte)

    return "_".join(partes_traduzidas)


if __name__ == "__main__":
    # Exemplo de uso do validador de nomenclatura
    print("=== Validador de Nomenclatura - POC Fábrica de Bolos ML ===")

    # Executar validação do projeto
    resultados = validar_nomenclatura_projeto()

    # Exibir resumo
    print(f"\nResumo da validação:")
    print(f"- Arquivos Python analisados: {resultados['total_arquivos_python']}")
    print(f"- Arquivos com violações: {resultados['arquivos_com_violacoes']}")
    print(f"- Total de violações: {resultados['total_violacoes']}")
    print(f"- Taxa de conformidade: {resultados['taxa_conformidade']:.2f}%")

    if resultados["total_violacoes"] > 0:
        print(f"\nVeja o relatório detalhado em: logs/relatorio_nomenclatura.txt")
    else:
        print(f"\n✅ Parabéns! Todos os arquivos seguem as convenções de nomenclatura.")

    print("\n=== Validação de nomenclatura concluída ===")
