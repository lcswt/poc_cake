"""
Testes de propriedade para estrutura de pastas do projeto.

**Feature: fabrica-bolos-ml, Property 22: Estrutura de pastas**
**Valida: Requisitos 6.2**
"""

import os
import pytest
from hypothesis import given, strategies as st
from pathlib import Path


class TestEstruturaPassas:
    """Testes para validar a estrutura de pastas do projeto."""

    def test_propriedade_estrutura_pastas_obrigatorias(self):
        """
        **Feature: fabrica-bolos-ml, Property 22: Estrutura de pastas**

        Para qualquer projeto criado, deve conter as pastas: dados, scripts, modelos e app
        com conteúdo apropriado.

        **Valida: Requisitos 6.2**
        """
        # Pastas obrigatórias conforme requisito 6.2
        pastas_obrigatorias = ["dados", "scripts", "modelos", "app"]

        # Verificar se todas as pastas obrigatórias existem
        for pasta in pastas_obrigatorias:
            caminho_pasta = Path(pasta)
            assert caminho_pasta.exists(), f"Pasta obrigatória '{pasta}' não encontrada"
            assert caminho_pasta.is_dir(), f"'{pasta}' existe mas não é uma pasta"

    def test_propriedade_estrutura_dados_completa(self):
        """
        **Feature: fabrica-bolos-ml, Property 22: Estrutura de pastas**

        A pasta dados deve conter as subpastas bronze, silver e gold conforme arquitetura medallion.

        **Valida: Requisitos 6.2**
        """
        pasta_dados = Path("dados")
        assert pasta_dados.exists(), "Pasta 'dados' não encontrada"

        # Subpastas da arquitetura medallion
        subpastas_dados = ["bronze", "silver", "gold"]

        for subpasta in subpastas_dados:
            caminho_subpasta = pasta_dados / subpasta
            assert (
                caminho_subpasta.exists()
            ), f"Subpasta 'dados/{subpasta}' não encontrada"
            assert (
                caminho_subpasta.is_dir()
            ), f"'dados/{subpasta}' existe mas não é uma pasta"

    def test_propriedade_pastas_auxiliares_existem(self):
        """
        **Feature: fabrica-bolos-ml, Property 22: Estrutura de pastas**

        Pastas auxiliares como utils e logs devem existir para organização completa.

        **Valida: Requisitos 6.2**
        """
        pastas_auxiliares = ["utils", "logs"]

        for pasta in pastas_auxiliares:
            caminho_pasta = Path(pasta)
            assert caminho_pasta.exists(), f"Pasta auxiliar '{pasta}' não encontrada"
            assert caminho_pasta.is_dir(), f"'{pasta}' existe mas não é uma pasta"

    @given(st.sampled_from(["dados", "scripts", "modelos", "app", "utils", "logs"]))
    def test_propriedade_pastas_sao_diretorios_validos(self, nome_pasta):
        """
        **Feature: fabrica-bolos-ml, Property 22: Estrutura de pastas**

        Para qualquer pasta do projeto, ela deve ser um diretório válido e acessível.

        **Valida: Requisitos 6.2**
        """
        caminho_pasta = Path(nome_pasta)

        # A pasta deve existir
        assert caminho_pasta.exists(), f"Pasta '{nome_pasta}' não existe"

        # Deve ser um diretório
        assert caminho_pasta.is_dir(), f"'{nome_pasta}' não é um diretório"

        # Deve ser acessível (podemos listar seu conteúdo)
        try:
            list(caminho_pasta.iterdir())
        except PermissionError:
            pytest.fail(f"Pasta '{nome_pasta}' não é acessível")

    def test_propriedade_arquivo_configuracao_existe(self):
        """
        **Feature: fabrica-bolos-ml, Property 22: Estrutura de pastas**

        Arquivos de configuração essenciais devem existir na raiz do projeto.

        **Valida: Requisitos 6.2**
        """
        arquivos_essenciais = ["requirements.txt", "config.py"]

        for arquivo in arquivos_essenciais:
            caminho_arquivo = Path(arquivo)
            assert (
                caminho_arquivo.exists()
            ), f"Arquivo essencial '{arquivo}' não encontrado"
            assert caminho_arquivo.is_file(), f"'{arquivo}' existe mas não é um arquivo"


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
