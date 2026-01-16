"""
Utilitários para correção automática de nomenclatura.

Este módulo fornece funções para corrigir automaticamente
algumas violações comuns de nomenclatura em português brasileiro.
"""

import re
import os
import sys
from typing import Dict, List, Tuple, Optional

# Adicionar o diretório raiz ao path para importar módulos
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from utils.validacao_nomenclatura import ValidadorNomenclatura


class CorretorNomenclatura:
    """
    Classe para correção automática de nomenclatura.

    Implementa correções automáticas para violações comuns
    de nomenclatura em português brasileiro.
    """

    def __init__(self):
        """Inicializa o corretor com mapeamentos de tradução."""
        self.validador = ValidadorNomenclatura()

        # Mapeamento de termos inglês -> português
        self.mapeamento_traducao = {
            # Termos de dados
            "data": "dados",
            "file": "arquivo",
            "path": "caminho",
            "name": "nome",
            "type": "tipo",
            "value": "valor",
            "result": "resultado",
            "output": "saida",
            "input": "entrada",
            # Termos de configuração
            "config": "configuracao",
            "settings": "configuracoes",
            "params": "parametros",
            "args": "argumentos",
            # Estruturas de dados
            "list": "lista",
            "dict": "dicionario",
            "string": "texto",
            "number": "numero",
            "count": "contador",
            "index": "indice",
            "key": "chave",
            # Termos de erro/log
            "error": "erro",
            "exception": "excecao",
            "warning": "aviso",
            "info": "informacao",
            "debug": "depuracao",
            # Termos de programação
            "class": "classe",
            "function": "funcao",
            "method": "metodo",
            "property": "propriedade",
            "attribute": "atributo",
            "field": "campo",
            # Padrões arquiteturais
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
            # Operações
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

    def traduzir_termo(self, termo: str) -> str:
        """
        Traduz um termo do inglês para português.

        Args:
            termo: Termo em inglês

        Returns:
            Termo traduzido ou original se não encontrado
        """
        return self.mapeamento_traducao.get(termo.lower(), termo)

    def corrigir_nome_variavel(self, nome: str) -> str:
        """
        Corrige nome de variável para português e snake_case.

        Args:
            nome: Nome original da variável

        Returns:
            Nome corrigido
        """
        # Dividir por underscores
        partes = nome.split("_")
        partes_corrigidas = []

        for parte in partes:
            # Traduzir se for termo em inglês
            parte_traduzida = self.traduzir_termo(parte)
            partes_corrigidas.append(parte_traduzida.lower())

        # Juntar com underscores
        nome_corrigido = "_".join(partes_corrigidas)

        # Garantir snake_case válido
        nome_corrigido = re.sub(r"[^a-z0-9_]", "", nome_corrigido)
        nome_corrigido = re.sub(
            r"_+", "_", nome_corrigido
        )  # Remover underscores duplos
        nome_corrigido = nome_corrigido.strip(
            "_"
        )  # Remover underscores nas extremidades

        return nome_corrigido if nome_corrigido else nome

    def corrigir_nome_funcao(self, nome: str) -> str:
        """
        Corrige nome de função para português e snake_case.

        Args:
            nome: Nome original da função

        Returns:
            Nome corrigido
        """
        # Aplicar correção básica de variável
        nome_corrigido = self.corrigir_nome_variavel(nome)

        # Verificar se tem prefixo de ação apropriado
        prefixos_acao = [
            "gerar",
            "criar",
            "obter",
            "definir",
            "calcular",
            "processar",
            "analisar",
            "validar",
            "verificar",
            "carregar",
            "salvar",
        ]

        # Se não tem prefixo de ação, tentar adicionar um apropriado
        tem_prefixo = any(
            nome_corrigido.startswith(prefixo) for prefixo in prefixos_acao
        )

        if not tem_prefixo and len(nome_corrigido) > 3:
            # Tentar inferir prefixo baseado no nome
            if any(
                palavra in nome_corrigido
                for palavra in ["dados", "arquivo", "relatorio"]
            ):
                nome_corrigido = f"gerar_{nome_corrigido}"
            elif any(
                palavra in nome_corrigido for palavra in ["configuracao", "parametro"]
            ):
                nome_corrigido = f"obter_{nome_corrigido}"
            elif any(
                palavra in nome_corrigido for palavra in ["validacao", "verificacao"]
            ):
                nome_corrigido = f"validar_{nome_corrigido}"

        return nome_corrigido

    def corrigir_nome_classe(self, nome: str) -> str:
        """
        Corrige nome de classe para português e PascalCase.

        Args:
            nome: Nome original da classe

        Returns:
            Nome corrigido
        """
        # Dividir PascalCase em palavras
        palavras = re.findall(r"[A-Z][a-z]*|[a-z]+", nome)
        palavras_corrigidas = []

        for palavra in palavras:
            # Traduzir se for termo em inglês
            palavra_traduzida = self.traduzir_termo(palavra.lower())
            palavras_corrigidas.append(palavra_traduzida.capitalize())

        nome_corrigido = "".join(palavras_corrigidas)

        # Verificar se tem sufixo apropriado
        sufixos_classe = [
            "Gerador",
            "Validador",
            "Processador",
            "Calculadora",
            "Analisador",
            "Gerenciador",
            "Configuracao",
            "Sistema",
            "Dados",
            "Custos",
        ]

        tem_sufixo = any(nome_corrigido.endswith(sufixo) for sufixo in sufixos_classe)

        if not tem_sufixo and len(nome_corrigido) > 5:
            # Tentar adicionar sufixo apropriado baseado no nome
            if any(
                palavra in nome_corrigido.lower()
                for palavra in ["dados", "vendas", "custos"]
            ):
                nome_corrigido = f"{nome_corrigido}Dados"
            elif any(
                palavra in nome_corrigido.lower() for palavra in ["gerar", "criar"]
            ):
                nome_corrigido = f"{nome_corrigido}Gerador"
            elif any(
                palavra in nome_corrigido.lower()
                for palavra in ["validar", "verificar"]
            ):
                nome_corrigido = f"{nome_corrigido}Validador"

        return nome_corrigido

    def sugerir_correcoes_arquivo(
        self, caminho_arquivo: str
    ) -> Dict[str, List[Tuple[str, str]]]:
        """
        Sugere correções para um arquivo Python.

        Args:
            caminho_arquivo: Caminho do arquivo

        Returns:
            Dicionário com sugestões de correção por tipo
        """
        violacoes = self.validador.analisar_arquivo_python(caminho_arquivo)

        sugestoes = {"variaveis": [], "funcoes": [], "classes": []}

        for violacao in violacoes:
            nome_original = violacao.nome

            # Determinar tipo e sugerir correção
            if (
                violacao.tipo.value == "termo_ingles"
                or violacao.tipo.value == "formato_incorreto"
            ):
                # Tentar determinar se é variável, função ou classe baseado no contexto
                if nome_original[0].isupper():  # Provavelmente classe
                    nome_corrigido = self.corrigir_nome_classe(nome_original)
                    sugestoes["classes"].append((nome_original, nome_corrigido))
                elif (
                    "_" in nome_original or nome_original.islower()
                ):  # Provavelmente variável/função
                    nome_corrigido = self.corrigir_nome_variavel(nome_original)
                    sugestoes["variaveis"].append((nome_original, nome_corrigido))

        return sugestoes

    def gerar_script_correcao(self, caminho_arquivo: str) -> str:
        """
        Gera script de correção automática para um arquivo.

        Args:
            caminho_arquivo: Caminho do arquivo

        Returns:
            Script de correção em formato texto
        """
        sugestoes = self.sugerir_correcoes_arquivo(caminho_arquivo)

        script_linhas = [
            f"# Script de correção automática para: {caminho_arquivo}",
            "# Execute as substituições abaixo manualmente ou use find/replace",
            "",
        ]

        if sugestoes["classes"]:
            script_linhas.append("# Correções de classes:")
            for original, corrigido in sugestoes["classes"]:
                if original != corrigido:
                    script_linhas.append(f"# {original} -> {corrigido}")
            script_linhas.append("")

        if sugestoes["funcoes"]:
            script_linhas.append("# Correções de funções:")
            for original, corrigido in sugestoes["funcoes"]:
                if original != corrigido:
                    script_linhas.append(f"# {original} -> {corrigido}")
            script_linhas.append("")

        if sugestoes["variaveis"]:
            script_linhas.append("# Correções de variáveis:")
            for original, corrigido in sugestoes["variaveis"]:
                if original != corrigido:
                    script_linhas.append(f"# {original} -> {corrigido}")

        return "\n".join(script_linhas)


def corrigir_nome_automatico(nome: str, tipo: str = "variavel") -> str:
    """
    Função utilitária para correção automática de nomes.

    Args:
        nome: Nome a ser corrigido
        tipo: Tipo do nome ("variavel", "funcao", "classe")

    Returns:
        Nome corrigido
    """
    corretor = CorretorNomenclatura()

    if tipo == "classe":
        return corretor.corrigir_nome_classe(nome)
    elif tipo == "funcao":
        return corretor.corrigir_nome_funcao(nome)
    else:
        return corretor.corrigir_nome_variavel(nome)


def gerar_sugestoes_arquivo(caminho_arquivo: str) -> None:
    """
    Gera arquivo com sugestões de correção.

    Args:
        caminho_arquivo: Caminho do arquivo a ser analisado
    """
    corretor = CorretorNomenclatura()
    script_correcao = corretor.gerar_script_correcao(caminho_arquivo)

    # Salvar script de correção
    nome_base = os.path.splitext(os.path.basename(caminho_arquivo))[0]
    arquivo_correcao = f"correcoes_{nome_base}.txt"

    with open(arquivo_correcao, "w", encoding="utf-8") as f:
        f.write(script_correcao)

    print(f"Sugestões de correção salvas em: {arquivo_correcao}")


if __name__ == "__main__":
    # Exemplo de uso do corretor
    print("=== Corretor de Nomenclatura - Exemplos ===\n")

    # Testar correções
    exemplos = [
        ("file_path", "variavel"),
        ("process_data", "funcao"),
        ("DataProcessor", "classe"),
        ("user_input", "variavel"),
        ("generate_report", "funcao"),
        ("ConfigManager", "classe"),
    ]

    for nome, tipo in exemplos:
        nome_corrigido = corrigir_nome_automatico(nome, tipo)
        print(f"{tipo.capitalize()}: '{nome}' -> '{nome_corrigido}'")

    print("\n=== Corretor de nomenclatura carregado ===")
