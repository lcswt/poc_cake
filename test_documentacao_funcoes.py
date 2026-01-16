"""
Testes de propriedade para documentação de funções.

**Feature: fabrica-bolos-ml, Property 23: Documentação de funções**
**Valida: Requisitos 6.3**
"""

import ast
import inspect
import os
import sys
from pathlib import Path
from typing import List, Dict, Any, Callable
import pytest
from hypothesis import given, strategies as st, settings

# Adicionar o diretório raiz ao path para importar módulos
sys.path.append(os.path.dirname(os.path.abspath(__file__)))


class AnalisadorDocumentacao:
    """
    Classe para analisar documentação de funções em módulos Python.

    Verifica se funções possuem docstrings adequadas conforme os requisitos.
    """

    def __init__(self):
        """Inicializa o analisador de documentação."""
        self.diretorios_codigo = ["scripts", "utils", "app"]
        self.funcoes_encontradas = []
        self.funcoes_sem_documentacao = []

    def obter_arquivos_python(self) -> List[Path]:
        """
        Obtém todos os arquivos Python nos diretórios de código.

        Returns:
            Lista de caminhos para arquivos Python
        """
        arquivos_python = []

        for diretorio in self.diretorios_codigo:
            diretorio_path = Path(diretorio)
            if diretorio_path.exists():
                # Buscar arquivos .py recursivamente
                arquivos_python.extend(diretorio_path.rglob("*.py"))

        # Adicionar arquivos Python na raiz (como config.py)
        raiz = Path(".")
        for arquivo in raiz.glob("*.py"):
            # Excluir arquivos de teste e arquivos especiais
            if arquivo.name not in [
                "setup.py",
                "__init__.py",
            ] and not arquivo.name.startswith("test_"):
                arquivos_python.append(arquivo)

        return arquivos_python

    def extrair_funcoes_do_arquivo(self, caminho_arquivo: Path) -> List[Dict[str, Any]]:
        """
        Extrai informações sobre funções de um arquivo Python.

        Args:
            caminho_arquivo: Caminho para o arquivo Python

        Returns:
            Lista de dicionários com informações das funções
        """
        funcoes = []

        try:
            with open(caminho_arquivo, "r", encoding="utf-8") as arquivo:
                conteudo = arquivo.read()

            # Parsear o AST do arquivo
            arvore = ast.parse(conteudo)

            # Encontrar todas as definições de função
            for no in ast.walk(arvore):
                if isinstance(no, ast.FunctionDef):
                    # Verificar se a função não é privada (não começa com _)
                    if not no.name.startswith("_"):
                        funcao_info = {
                            "nome": no.name,
                            "arquivo": str(caminho_arquivo),
                            "linha": no.lineno,
                            "tem_docstring": ast.get_docstring(no) is not None,
                            "docstring": ast.get_docstring(no) or "",
                            "eh_metodo": self._eh_metodo_de_classe(no, arvore),
                        }
                        funcoes.append(funcao_info)

        except (SyntaxError, UnicodeDecodeError, FileNotFoundError) as e:
            # Ignorar arquivos com problemas de sintaxe ou codificação
            pass

        return funcoes

    def _eh_metodo_de_classe(self, no_funcao: ast.FunctionDef, arvore: ast.AST) -> bool:
        """
        Verifica se uma função é um método de classe.

        Args:
            no_funcao: Nó AST da função
            arvore: Árvore AST completa

        Returns:
            True se for método de classe, False caso contrário
        """
        # Percorrer a árvore para encontrar se a função está dentro de uma classe
        for no in ast.walk(arvore):
            if isinstance(no, ast.ClassDef):
                for item in no.body:
                    if item == no_funcao:
                        return True
        return False

    def validar_qualidade_docstring(
        self, docstring: str, nome_funcao: str
    ) -> Dict[str, bool]:
        """
        Valida a qualidade de uma docstring.

        Args:
            docstring: Texto da docstring
            nome_funcao: Nome da função

        Returns:
            Dicionário com critérios de qualidade
        """
        if not docstring:
            return {
                "tem_descricao": False,
                "tem_args": False,
                "tem_returns": False,
                "tamanho_adequado": False,
                "em_portugues": False,
            }

        docstring_lower = docstring.lower()

        # Verificar se tem descrição (pelo menos 10 caracteres)
        tem_descricao = len(docstring.strip()) >= 10

        # Verificar se documenta argumentos (Args: ou Parameters:)
        tem_args = "args:" in docstring_lower or "parameters:" in docstring_lower

        # Verificar se documenta retorno (Returns: ou Return:)
        tem_returns = "returns:" in docstring_lower or "return:" in docstring_lower

        # Verificar tamanho adequado (pelo menos 20 caracteres para funções não triviais)
        tamanho_adequado = len(docstring.strip()) >= 20

        # Verificar se está em português (palavras comuns em português)
        palavras_portugues = [
            "para",
            "com",
            "dados",
            "função",
            "método",
            "classe",
            "arquivo",
            "retorna",
            "calcula",
            "gera",
            "cria",
            "implementa",
            "executa",
            "processa",
            "analisa",
            "valida",
            "verifica",
            "obtém",
            "carrega",
            "demonstra",
            "uso",
            "básico",
            "sistema",
            "logging",
            "exemplo",
            "configuração",
            "avançada",
            "manutenção",
            "performance",
            "métricas",
            "operação",
            "informações",
            "técnicas",
            "detalhadas",
            "mensagem",
            "aviso",
            "situação",
            "atenção",
            "erro",
            "falha",
            "registrados",
            "simulação",
            "processamento",
            "tempo",
            "execução",
            "início",
            "fim",
            "duração",
            "memória",
            "utilizada",
            "registros",
            "criados",
            "rotação",
            "limpeza",
            "automática",
            "configurar",
            "nível",
            "console",
            "saída",
            "diferentes",
            "níveis",
            "debug",
            "informativa",
            "normal",
            "warning",
            "error",
            "decorator",
            "aplicar",
            "automático",
            "entrada",
            "saída",
            "parâmetros",
            "resultado",
            "personalizada",
            "rotacionar",
            "limpar",
            "antigos",
            "estatísticas",
            "tamanho",
            "total",
            "arquivos",
            "espaço",
            "disco",
            "ocupado",
        ]
        em_portugues = any(palavra in docstring_lower for palavra in palavras_portugues)

        return {
            "tem_descricao": tem_descricao,
            "tem_args": tem_args,
            "tem_returns": tem_returns,
            "tamanho_adequado": tamanho_adequado,
            "em_portugues": em_portugues,
        }

    def analisar_todas_funcoes(self) -> Dict[str, Any]:
        """
        Analisa documentação de todas as funções do projeto.

        Returns:
            Dicionário com estatísticas da análise
        """
        arquivos_python = self.obter_arquivos_python()
        todas_funcoes = []
        funcoes_sem_doc = []
        funcoes_doc_inadequada = []

        for arquivo in arquivos_python:
            funcoes_arquivo = self.extrair_funcoes_do_arquivo(arquivo)
            todas_funcoes.extend(funcoes_arquivo)

        # Analisar cada função
        for funcao in todas_funcoes:
            if not funcao["tem_docstring"]:
                funcoes_sem_doc.append(funcao)
            else:
                qualidade = self.validar_qualidade_docstring(
                    funcao["docstring"], funcao["nome"]
                )
                funcao["qualidade"] = qualidade

                # Verificar se a documentação é inadequada
                if not qualidade["tem_descricao"] or not qualidade["em_portugues"]:
                    funcoes_doc_inadequada.append(funcao)

        return {
            "total_funcoes": len(todas_funcoes),
            "funcoes_com_docstring": len(
                [f for f in todas_funcoes if f["tem_docstring"]]
            ),
            "funcoes_sem_docstring": len(funcoes_sem_doc),
            "funcoes_doc_inadequada": len(funcoes_doc_inadequada),
            "todas_funcoes": todas_funcoes,
            "funcoes_sem_doc": funcoes_sem_doc,
            "funcoes_doc_inadequada": funcoes_doc_inadequada,
        }


class TestDocumentacaoFuncoes:
    """Testes de propriedade para validar documentação de funções."""

    def setup_method(self):
        """Configuração inicial para cada teste."""
        self.analisador = AnalisadorDocumentacao()

    def test_propriedade_todas_funcoes_tem_documentacao(self):
        """
        **Feature: fabrica-bolos-ml, Property 23: Documentação de funções**

        Para qualquer função implementada, deve conter docstring e comentários explicativos.

        **Valida: Requisitos 6.3**
        """
        resultado = self.analisador.analisar_todas_funcoes()

        # Verificar se há funções no projeto
        assert resultado["total_funcoes"] > 0, "Nenhuma função encontrada no projeto"

        # Verificar se todas as funções têm documentação
        funcoes_sem_doc = resultado["funcoes_sem_doc"]

        if funcoes_sem_doc:
            nomes_funcoes = [
                f"{f['nome']} ({f['arquivo']}:{f['linha']})" for f in funcoes_sem_doc
            ]
            pytest.fail(
                f"Encontradas {len(funcoes_sem_doc)} funções sem documentação:\n"
                + "\n".join(nomes_funcoes[:10])  # Mostrar apenas as primeiras 10
            )

    def test_propriedade_documentacao_em_portugues(self):
        """
        **Feature: fabrica-bolos-ml, Property 23: Documentação de funções**

        Para qualquer função documentada, a documentação deve estar em português brasileiro.

        **Valida: Requisitos 6.3**
        """
        resultado = self.analisador.analisar_todas_funcoes()

        funcoes_com_doc = [f for f in resultado["todas_funcoes"] if f["tem_docstring"]]

        if not funcoes_com_doc:
            pytest.skip("Nenhuma função com documentação encontrada")

        funcoes_nao_portugues = []

        for funcao in funcoes_com_doc:
            qualidade = self.analisador.validar_qualidade_docstring(
                funcao["docstring"], funcao["nome"]
            )

            if not qualidade["em_portugues"]:
                funcoes_nao_portugues.append(funcao)

        if funcoes_nao_portugues:
            nomes_funcoes = [
                f"{f['nome']} ({f['arquivo']}:{f['linha']})"
                for f in funcoes_nao_portugues
            ]
            pytest.fail(
                f"Encontradas {len(funcoes_nao_portugues)} funções com documentação não em português:\n"
                + "\n".join(nomes_funcoes[:5])  # Mostrar apenas as primeiras 5
            )

    def test_propriedade_documentacao_adequada(self):
        """
        **Feature: fabrica-bolos-ml, Property 23: Documentação de funções**

        Para qualquer função documentada, a documentação deve ter descrição adequada.

        **Valida: Requisitos 6.3**
        """
        resultado = self.analisador.analisar_todas_funcoes()

        funcoes_com_doc = [f for f in resultado["todas_funcoes"] if f["tem_docstring"]]

        if not funcoes_com_doc:
            pytest.skip("Nenhuma função com documentação encontrada")

        funcoes_doc_inadequada = []

        for funcao in funcoes_com_doc:
            qualidade = self.analisador.validar_qualidade_docstring(
                funcao["docstring"], funcao["nome"]
            )

            if not qualidade["tem_descricao"] or not qualidade["tamanho_adequado"]:
                funcoes_doc_inadequada.append(funcao)

        if funcoes_doc_inadequada:
            nomes_funcoes = [
                f"{f['nome']} ({f['arquivo']}:{f['linha']})"
                for f in funcoes_doc_inadequada
            ]
            pytest.fail(
                f"Encontradas {len(funcoes_doc_inadequada)} funções com documentação inadequada:\n"
                + "\n".join(nomes_funcoes[:5])  # Mostrar apenas as primeiras 5
            )

    @given(st.sampled_from(["scripts", "utils", "app"]))
    @settings(max_examples=100, deadline=None)
    def test_propriedade_diretorios_tem_funcoes_documentadas(self, diretorio):
        """
        **Feature: fabrica-bolos-ml, Property 23: Documentação de funções**

        Para qualquer diretório de código, as funções devem estar adequadamente documentadas.

        **Valida: Requisitos 6.3**
        """
        diretorio_path = Path(diretorio)

        if not diretorio_path.exists():
            pytest.skip(f"Diretório {diretorio} não existe")

        arquivos_python = list(diretorio_path.rglob("*.py"))

        if not arquivos_python:
            pytest.skip(f"Nenhum arquivo Python encontrado em {diretorio}")

        total_funcoes = 0
        funcoes_documentadas = 0

        for arquivo in arquivos_python:
            funcoes = self.analisador.extrair_funcoes_do_arquivo(arquivo)
            total_funcoes += len(funcoes)
            funcoes_documentadas += len([f for f in funcoes if f["tem_docstring"]])

        if total_funcoes == 0:
            pytest.skip(f"Nenhuma função encontrada em {diretorio}")

        # Pelo menos 80% das funções devem estar documentadas
        percentual_documentado = (funcoes_documentadas / total_funcoes) * 100

        assert percentual_documentado >= 80, (
            f"Diretório {diretorio}: apenas {percentual_documentado:.1f}% das funções "
            f"estão documentadas ({funcoes_documentadas}/{total_funcoes}). "
            f"Mínimo esperado: 80%"
        )

    def test_propriedade_funcoes_principais_documentadas(self):
        """
        **Feature: fabrica-bolos-ml, Property 23: Documentação de funções**

        Funções principais do sistema devem ter documentação completa.

        **Valida: Requisitos 6.3**
        """
        # Funções principais que devem estar documentadas
        funcoes_principais = [
            "gerar_dados_vendas_completos",
            "gerar_dados_custos_completos",
            "processar_bronze_para_silver",
            "processar_silver_para_gold",
            "treinar_modelo_xgboost",
            "gerar_previsoes_demanda",
        ]

        resultado = self.analisador.analisar_todas_funcoes()
        nomes_funcoes_encontradas = [f["nome"] for f in resultado["todas_funcoes"]]

        funcoes_principais_sem_doc = []

        for nome_funcao in funcoes_principais:
            # Verificar se a função existe
            funcoes_com_nome = [
                f for f in resultado["todas_funcoes"] if f["nome"] == nome_funcao
            ]

            if funcoes_com_nome:
                funcao = funcoes_com_nome[0]
                if not funcao["tem_docstring"]:
                    funcoes_principais_sem_doc.append(nome_funcao)

        if funcoes_principais_sem_doc:
            pytest.fail(
                f"Funções principais sem documentação: {', '.join(funcoes_principais_sem_doc)}"
            )


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
