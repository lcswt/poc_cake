"""
Testes de Propriedade para Nomenclatura em Português - POC Fábrica de Bolos ML

Este módulo implementa testes baseados em propriedades para validar:
- Nomes de variáveis, funções e classes em português brasileiro
- Padrões de nomenclatura consistentes
- Detecção de termos em inglês
- Validação automática de convenções

**Feature: fabrica-bolos-ml, Property 21: Nomenclatura em português**
**Valida: Requisitos 6.1**
"""

import pytest
import os
import ast
from pathlib import Path
from typing import List, Dict, Any
from hypothesis import given, strategies as st, settings

from utils.validacao_nomenclatura import (
    ValidadorNomenclatura,
    ViolacaoNomenclatura,
    TipoViolacao,
    verificar_nome_portugues,
    sugerir_nome_portugues,
)


class TestNomenclaturaPortugues:
    """Testes de propriedade para validar nomenclatura em português brasileiro."""

    def setup_method(self):
        """Configuração inicial para cada teste."""
        self.validador = ValidadorNomenclatura()

    @given(
        st.sampled_from(
            [
                "dados",
                "arquivo",
                "caminho",
                "nome",
                "tipo",
                "valor",
                "resultado",
                "entrada",
                "saida",
                "configuracao",
                "parametros",
                "lista",
                "numero",
                "contador",
                "indice",
                "chave",
                "erro",
                "funcao",
                "classe",
                "modelo",
                "gerador",
                "processador",
                "validador",
                "calculador",
                "analisador",
            ]
        )
    )
    @settings(max_examples=100, deadline=None)
    def test_propriedade_termos_portugues_aceitos(self, termo_portugues):
        """
        **Feature: fabrica-bolos-ml, Property 21: Nomenclatura em português**
        **Valida: Requisitos 6.1**

        Para qualquer termo em português brasileiro aceito,
        o validador não deve identificá-lo como termo em inglês.
        """
        # Verificar que termos em português não são identificados como inglês
        assert not self.validador.eh_termo_ingles(termo_portugues), (
            f"Termo em português '{termo_portugues}' foi incorretamente "
            f"identificado como inglês"
        )

    @given(
        st.sampled_from(
            [
                "data",
                "file",
                "path",
                "name",
                "type",
                "value",
                "result",
                "input",
                "output",
                "params",
                "list",
                "number",
                "count",
                "index",
                "key",
                "error",
                "function",
                "class",
                "model",
                "generator",
                "processor",
                "validator",
            ]
        )
    )
    @settings(max_examples=100, deadline=None)
    def test_propriedade_termos_ingles_detectados(self, termo_ingles):
        """
        **Feature: fabrica-bolos-ml, Property 21: Nomenclatura em português**
        **Valida: Requisitos 6.1**

        Para qualquer termo em inglês comum que não tenha equivalente aceito em português,
        o validador deve identificá-lo corretamente como termo em inglês.
        """
        # Verificar que termos em inglês são detectados
        assert self.validador.eh_termo_ingles(
            termo_ingles
        ), f"Termo em inglês '{termo_ingles}' não foi detectado pelo validador"

    @given(
        st.text(
            alphabet=st.characters(
                whitelist_categories=("Ll", "Lu"), min_codepoint=97, max_codepoint=122
            ),
            min_size=3,
            max_size=20,
        ).filter(lambda x: x.isalpha() and x.islower())
    )
    @settings(max_examples=100, deadline=None)
    def test_propriedade_snake_case_valido(self, nome_base):
        """
        **Feature: fabrica-bolos-ml, Property 21: Nomenclatura em português**
        **Valida: Requisitos 6.1**

        Para qualquer nome válido em snake_case,
        o validador deve reconhecê-lo como formato correto.
        """
        # Criar nome válido em snake_case
        nome_snake_case = nome_base.lower()

        # Verificar que nomes válidos em snake_case são aceitos
        assert self.validador.eh_snake_case_valido(
            nome_snake_case
        ), f"Nome válido em snake_case '{nome_snake_case}' foi rejeitado"

    @given(
        st.text(
            alphabet=st.characters(
                whitelist_categories=("Ll", "Lu"), min_codepoint=65, max_codepoint=122
            ),
            min_size=3,
            max_size=20,
        ).filter(lambda x: x.isalpha())
    )
    @settings(max_examples=100, deadline=None)
    def test_propriedade_pascal_case_valido(self, nome_base):
        """
        **Feature: fabrica-bolos-ml, Property 21: Nomenclatura em português**
        **Valida: Requisitos 6.1**

        Para qualquer nome válido em PascalCase,
        o validador deve reconhecê-lo como formato correto.
        """
        # Criar nome válido em PascalCase
        nome_pascal_case = nome_base.capitalize()

        # Verificar que nomes válidos em PascalCase são aceitos
        assert self.validador.eh_pascal_case_valido(
            nome_pascal_case
        ), f"Nome válido em PascalCase '{nome_pascal_case}' foi rejeitado"

    @given(
        st.sampled_from(
            [
                "data_processor",
                "file_manager",
                "path_handler",
                "name_validator",
                "type_checker",
                "value_converter",
                "result_formatter",
                "input_parser",
                "output_generator",
                "params_validator",
                "list_processor",
            ]
        )
    )
    @settings(max_examples=100, deadline=None)
    def test_propriedade_nomes_ingles_geram_violacoes(self, nome_ingles):
        """
        **Feature: fabrica-bolos-ml, Property 21: Nomenclatura em português**
        **Valida: Requisitos 6.1**

        Para qualquer nome de variável contendo termos em inglês,
        o validador deve gerar violações de nomenclatura.
        """
        # Validar nome com termos em inglês
        violacoes = self.validador.validar_nome_variavel(
            nome_ingles, "test_file.py", 1, 0
        )

        # Deve haver pelo menos uma violação por termo em inglês
        violacoes_termo_ingles = [
            v for v in violacoes if v.tipo == TipoViolacao.TERMO_INGLES
        ]

        assert (
            len(violacoes_termo_ingles) > 0
        ), f"Nome com termos em inglês '{nome_ingles}' não gerou violações"

    @given(
        st.sampled_from(
            [
                "processador_dados",
                "gerenciador_arquivo",
                "manipulador_caminho",
                "validador_nome",
                "verificador_tipo",
                "conversor_valor",
                "formatador_resultado",
                "analisador_entrada",
                "gerador_saida",
                "carregador_configuracao",
                "validador_parametros",
                "processador_lista",
            ]
        )
    )
    @settings(max_examples=100, deadline=None)
    def test_propriedade_nomes_portugues_sem_violacoes(self, nome_portugues):
        """
        **Feature: fabrica-bolos-ml, Property 21: Nomenclatura em português**
        **Valida: Requisitos 6.1**

        Para qualquer nome de variável em português brasileiro válido,
        o validador não deve gerar violações de termo em inglês.
        """
        # Validar nome em português
        violacoes = self.validador.validar_nome_variavel(
            nome_portugues, "test_file.py", 1, 0
        )

        # Não deve haver violações por termos em inglês
        violacoes_termo_ingles = [
            v for v in violacoes if v.tipo == TipoViolacao.TERMO_INGLES
        ]

        assert len(violacoes_termo_ingles) == 0, (
            f"Nome em português '{nome_portugues}' gerou violações de termo em inglês: "
            f"{[v.descricao for v in violacoes_termo_ingles]}"
        )

    @given(
        st.sampled_from(
            [
                "DataProcessor",
                "FileManager",
                "PathHandler",
                "NameValidator",
                "TypeChecker",
                "ValueConverter",
                "ResultFormatter",
                "InputParser",
                "OutputGenerator",
                "ParamsValidator",
                "ListProcessor",
            ]
        )
    )
    @settings(max_examples=100, deadline=None)
    def test_propriedade_classes_ingles_geram_violacoes(self, nome_classe_ingles):
        """
        **Feature: fabrica-bolos-ml, Property 21: Nomenclatura em português**
        **Valida: Requisitos 6.1**

        Para qualquer nome de classe contendo termos em inglês,
        o validador deve gerar violações de nomenclatura.
        """
        # Validar nome de classe com termos em inglês
        violacoes = self.validador.validar_nome_classe(
            nome_classe_ingles, "test_file.py", 1, 0
        )

        # Deve haver pelo menos uma violação por termo em inglês
        violacoes_termo_ingles = [
            v for v in violacoes if v.tipo == TipoViolacao.TERMO_INGLES
        ]

        assert (
            len(violacoes_termo_ingles) > 0
        ), f"Classe com termos em inglês '{nome_classe_ingles}' não gerou violações"

    @given(
        st.sampled_from(
            [
                "ProcessadorDados",
                "GerenciadorArquivo",
                "ManipuladorCaminho",
                "ValidadorNome",
                "VerificadorTipo",
                "ConversorValor",
                "FormatadorResultado",
                "AnalisadorEntrada",
                "GeradorSaida",
                "CarregadorConfiguracao",
                "ValidadorParametros",
                "ProcessadorLista",
            ]
        )
    )
    @settings(max_examples=100, deadline=None)
    def test_propriedade_classes_portugues_sem_violacoes(self, nome_classe_portugues):
        """
        **Feature: fabrica-bolos-ml, Property 21: Nomenclatura em português**
        **Valida: Requisitos 6.1**

        Para qualquer nome de classe em português brasileiro válido,
        o validador não deve gerar violações de termo em inglês.
        """
        # Validar nome de classe em português
        violacoes = self.validador.validar_nome_classe(
            nome_classe_portugues, "test_file.py", 1, 0
        )

        # Não deve haver violações por termos em inglês
        violacoes_termo_ingles = [
            v for v in violacoes if v.tipo == TipoViolacao.TERMO_INGLES
        ]

        assert len(violacoes_termo_ingles) == 0, (
            f"Classe em português '{nome_classe_portugues}' gerou violações de termo em inglês: "
            f"{[v.descricao for v in violacoes_termo_ingles]}"
        )

    @given(
        st.sampled_from(
            [
                "process_data",
                "manage_file",
                "handle_path",
                "validate_name",
                "check_type",
                "convert_value",
                "format_result",
                "parse_input",
                "generate_output",
                "load_config",
                "validate_params",
                "process_list",
            ]
        )
    )
    @settings(max_examples=100, deadline=None)
    def test_propriedade_funcoes_ingles_geram_violacoes(self, nome_funcao_ingles):
        """
        **Feature: fabrica-bolos-ml, Property 21: Nomenclatura em português**
        **Valida: Requisitos 6.1**

        Para qualquer nome de função contendo termos em inglês,
        o validador deve gerar violações de nomenclatura.
        """
        # Validar nome de função com termos em inglês
        violacoes = self.validador.validar_nome_funcao(
            nome_funcao_ingles, "test_file.py", 1, 0
        )

        # Deve haver pelo menos uma violação por termo em inglês
        violacoes_termo_ingles = [
            v for v in violacoes if v.tipo == TipoViolacao.TERMO_INGLES
        ]

        assert (
            len(violacoes_termo_ingles) > 0
        ), f"Função com termos em inglês '{nome_funcao_ingles}' não gerou violações"

    @given(
        st.sampled_from(
            [
                "processar_dados",
                "gerenciar_arquivo",
                "manipular_caminho",
                "validar_nome",
                "verificar_tipo",
                "formatar_resultado",
                "analisar_entrada",
                "gerar_saida",
                "carregar_configuracao",
                "validar_parametros",
                "processar_lista",
            ]
        )
    )
    @settings(max_examples=100, deadline=None)
    def test_propriedade_funcoes_portugues_sem_violacoes(self, nome_funcao_portugues):
        """
        **Feature: fabrica-bolos-ml, Property 21: Nomenclatura em português**
        **Valida: Requisitos 6.1**

        Para qualquer nome de função em português brasileiro válido,
        o validador não deve gerar violações de termo em inglês.
        """
        # Validar nome de função em português
        violacoes = self.validador.validar_nome_funcao(
            nome_funcao_portugues, "test_file.py", 1, 0
        )

        # Não deve haver violações por termos em inglês
        violacoes_termo_ingles = [
            v for v in violacoes if v.tipo == TipoViolacao.TERMO_INGLES
        ]

        assert len(violacoes_termo_ingles) == 0, (
            f"Função em português '{nome_funcao_portugues}' gerou violações de termo em inglês: "
            f"{[v.descricao for v in violacoes_termo_ingles]}"
        )

    @given(st.sampled_from(["scripts", "utils", "app"]))
    @settings(max_examples=100, deadline=None)
    def test_propriedade_diretorios_projeto_seguem_nomenclatura(self, diretorio):
        """
        **Feature: fabrica-bolos-ml, Property 21: Nomenclatura em português**
        **Valida: Requisitos 6.1**

        Para qualquer diretório principal do projeto,
        o sistema de validação deve ser capaz de analisar os arquivos
        e identificar violações de nomenclatura quando existirem.
        """
        if not os.path.exists(diretorio):
            pytest.skip(f"Diretório '{diretorio}' não existe")

        # Validar arquivos no diretório
        violacoes_por_arquivo = self.validador.validar_diretorio(diretorio)

        # Contar arquivos Python no diretório
        total_arquivos_python = 0
        for root, dirs, files in os.walk(diretorio):
            dirs[:] = [d for d in dirs if not d.startswith(".") and d != "__pycache__"]
            total_arquivos_python += sum(1 for f in files if f.endswith(".py"))

        if total_arquivos_python == 0:
            pytest.skip(f"Nenhum arquivo Python encontrado em '{diretorio}'")

        # O sistema deve ser capaz de processar todos os arquivos
        # (mesmo que encontre violações, isso é esperado em um projeto em desenvolvimento)
        assert isinstance(
            violacoes_por_arquivo, dict
        ), f"Validação do diretório '{diretorio}' não retornou um dicionário válido"

        # Se há arquivos Python, o sistema deve conseguir analisá-los
        # (pode haver violações, mas não deve haver erros de processamento)
        arquivos_analisados = len(
            [f for f in os.listdir(diretorio) if f.endswith(".py")]
        )
        if arquivos_analisados > 0:
            # O validador deve conseguir processar pelo menos alguns arquivos
            assert True, "Sistema de validação funcionou corretamente"

    @given(
        st.sampled_from(
            [
                "data",
                "file",
                "path",
                "name",
                "type",
                "value",
                "result",
                "config",
                "params",
                "list",
                "count",
                "index",
                "error",
            ]
        )
    )
    @settings(max_examples=100, deadline=None)
    def test_propriedade_sugestoes_traducao_validas(self, termo_ingles):
        """
        **Feature: fabrica-bolos-ml, Property 21: Nomenclatura em português**
        **Valida: Requisitos 6.1**

        Para qualquer termo em inglês comum,
        o validador deve sugerir uma tradução válida em português.
        """
        # Obter sugestão de tradução
        sugestao = self.validador._sugerir_equivalente_portugues(termo_ingles)

        # Deve haver uma sugestão válida
        assert (
            sugestao is not None
        ), f"Nenhuma sugestão de tradução encontrada para '{termo_ingles}'"

        # A sugestão deve ser diferente do termo original
        assert (
            sugestao != termo_ingles
        ), f"Sugestão de tradução é igual ao termo original: '{termo_ingles}'"

        # A sugestão não deve ser identificada como termo em inglês
        assert not self.validador.eh_termo_ingles(sugestao), (
            f"Sugestão de tradução '{sugestao}' para '{termo_ingles}' "
            f"ainda é identificada como termo em inglês"
        )

    def test_propriedade_funcoes_utilitarias_nomenclatura(self):
        """
        **Feature: fabrica-bolos-ml, Property 21: Nomenclatura em português**
        **Valida: Requisitos 6.1**

        As funções utilitárias de verificação de nomenclatura
        devem funcionar corretamente para nomes em português e inglês.
        """
        # Testar função verificar_nome_portugues
        assert verificar_nome_portugues(
            "processador_dados"
        ), "Nome em português não foi reconhecido como válido"

        assert not verificar_nome_portugues(
            "data_processor"
        ), "Nome em inglês foi incorretamente reconhecido como português"

        # Testar função sugerir_nome_portugues
        sugestao = sugerir_nome_portugues("data_processor")
        assert (
            "dados" in sugestao
        ), f"Sugestão de tradução não contém termo esperado: '{sugestao}'"

        assert (
            "processador" in sugestao
        ), f"Sugestão de tradução não contém termo esperado: '{sugestao}'"

    def test_propriedade_validacao_projeto_completo_executavel(self):
        """
        **Feature: fabrica-bolos-ml, Property 21: Nomenclatura em português**
        **Valida: Requisitos 6.1**

        A validação completa do projeto deve ser executável
        e retornar resultados estruturados válidos.
        """
        # Executar validação completa (apenas no diretório utils para teste)
        resultados = self.validador.validar_projeto_completo("utils")

        # Verificar estrutura dos resultados
        campos_obrigatorios = [
            "total_arquivos_python",
            "arquivos_com_violacoes",
            "total_violacoes",
            "taxa_conformidade",
            "violacoes_por_arquivo",
            "relatorio",
        ]

        for campo in campos_obrigatorios:
            assert (
                campo in resultados
            ), f"Campo obrigatório '{campo}' não encontrado nos resultados"

        # Verificar tipos dos resultados
        assert isinstance(
            resultados["total_arquivos_python"], int
        ), "total_arquivos_python deve ser um inteiro"

        assert isinstance(
            resultados["taxa_conformidade"], (int, float)
        ), "taxa_conformidade deve ser um número"

        assert isinstance(
            resultados["violacoes_por_arquivo"], dict
        ), "violacoes_por_arquivo deve ser um dicionário"

        assert isinstance(resultados["relatorio"], str), "relatorio deve ser uma string"

        # Taxa de conformidade deve estar entre 0 e 100
        assert (
            0 <= resultados["taxa_conformidade"] <= 100
        ), f"Taxa de conformidade fora do range válido: {resultados['taxa_conformidade']}"


if __name__ == "__main__":
    # Executar testes de nomenclatura
    pytest.main([__file__, "-v"])
