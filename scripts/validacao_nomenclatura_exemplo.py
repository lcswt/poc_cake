"""
Script de exemplo para demonstrar o uso do validador de nomenclatura.

Este script mostra como usar o módulo de validação de nomenclatura
para verificar se o código segue as convenções em português brasileiro.
"""

import os
import sys

# Adicionar o diretório raiz ao path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from utils.validacao_nomenclatura import (
    ValidadorNomenclatura,
    validar_nomenclatura_projeto,
    verificar_nome_portugues,
    sugerir_nome_portugues,
)


def demonstrar_validacao_nomes():
    """Demonstra validação de nomes individuais."""
    print("=== DEMONSTRAÇÃO DE VALIDAÇÃO DE NOMES ===\n")

    # Exemplos de nomes para testar
    nomes_teste = [
        "dados_vendas",  # ✅ Correto
        "file_path",  # ❌ Inglês
        "configuracao_sistema",  # ✅ Correto
        "user_data",  # ❌ Inglês
        "gerar_relatorio",  # ✅ Correto
        "process_data",  # ❌ Inglês
        "x",  # ❌ Muito curto
        "nome_muito_longo_que_excede_limite_maximo_permitido_pelo_sistema",  # ❌ Muito longo
    ]

    validador = ValidadorNomenclatura()

    for nome in nomes_teste:
        print(f"Testando: '{nome}'")

        # Verificar se está em português
        eh_portugues = verificar_nome_portugues(nome)
        print(f"  Em português: {'✅' if eh_portugues else '❌'}")

        # Validar como variável
        violacoes = validador.validar_nome_variavel(nome, "exemplo.py", 1, 0)

        if violacoes:
            print(f"  Violações encontradas: {len(violacoes)}")
            for violacao in violacoes:
                print(f"    - {violacao.descricao}")
                if violacao.sugestao:
                    print(f"      Sugestão: {violacao.sugestao}")
        else:
            print(f"  ✅ Nome válido!")

        # Sugerir tradução se necessário
        if not eh_portugues:
            sugestao = sugerir_nome_portugues(nome)
            print(f"  Sugestão em português: '{sugestao}'")

        print()


def demonstrar_validacao_arquivo():
    """Demonstra validação de um arquivo específico."""
    print("=== DEMONSTRAÇÃO DE VALIDAÇÃO DE ARQUIVO ===\n")

    # Criar arquivo de exemplo com violações
    codigo_exemplo = """
# Exemplo com violações de nomenclatura
class DataProcessor:  # ❌ Inglês
    def __init__(self):
        self.file_path = "dados.csv"  # ❌ Inglês
        self.user_data = []           # ❌ Inglês
    
    def process_data(self, input_file):  # ❌ Inglês
        result = []                      # ❌ Inglês
        return result

class GeradorDados:  # ✅ Correto
    def __init__(self):
        self.caminho_arquivo = "dados.csv"  # ✅ Correto
        self.dados_usuario = []             # ✅ Correto
    
    def processar_dados(self, arquivo_entrada):  # ✅ Correto
        resultado = []                           # ✅ Correto
        return resultado
"""

    # Salvar arquivo temporário
    arquivo_temp = "exemplo_validacao.py"
    with open(arquivo_temp, "w", encoding="utf-8") as f:
        f.write(codigo_exemplo)

    try:
        # Validar arquivo
        validador = ValidadorNomenclatura()
        violacoes = validador.analisar_arquivo_python(arquivo_temp)

        print(f"Arquivo analisado: {arquivo_temp}")
        print(f"Violações encontradas: {len(violacoes)}\n")

        if violacoes:
            for violacao in violacoes:
                print(f"Linha {violacao.linha}: {violacao.nome}")
                print(f"  Tipo: {violacao.tipo.value}")
                print(f"  Descrição: {violacao.descricao}")
                if violacao.sugestao:
                    print(f"  Sugestão: {violacao.sugestao}")
                print()
        else:
            print("✅ Nenhuma violação encontrada!")

    finally:
        # Limpar arquivo temporário
        if os.path.exists(arquivo_temp):
            os.remove(arquivo_temp)


def demonstrar_validacao_projeto():
    """Demonstra validação de todo o projeto."""
    print("=== DEMONSTRAÇÃO DE VALIDAÇÃO DO PROJETO ===\n")

    # Validar apenas o diretório utils para exemplo
    validador = ValidadorNomenclatura()
    violacoes_por_arquivo = validador.validar_diretorio("utils")

    total_violacoes = sum(
        len(violacoes) for violacoes in violacoes_por_arquivo.values()
    )

    print(f"Diretório analisado: utils/")
    print(f"Arquivos com violações: {len(violacoes_por_arquivo)}")
    print(f"Total de violações: {total_violacoes}\n")

    if violacoes_por_arquivo:
        print("Arquivos com violações:")
        for arquivo, violacoes in violacoes_por_arquivo.items():
            print(f"  {arquivo}: {len(violacoes)} violações")
    else:
        print("✅ Nenhuma violação encontrada no diretório utils/!")


def main():
    """Função principal do script de demonstração."""
    print("=== VALIDADOR DE NOMENCLATURA - DEMONSTRAÇÃO ===\n")

    try:
        # Demonstrar validação de nomes individuais
        demonstrar_validacao_nomes()

        # Demonstrar validação de arquivo
        demonstrar_validacao_arquivo()

        # Demonstrar validação de diretório
        demonstrar_validacao_projeto()

        print("=== DEMONSTRAÇÃO CONCLUÍDA ===")
        print("\nPara validar todo o projeto, execute:")
        print(
            'python -c "from utils.validacao_nomenclatura import validar_nomenclatura_projeto; validar_nomenclatura_projeto()"'
        )

    except Exception as e:
        print(f"Erro durante demonstração: {e}")
        return 1

    return 0


if __name__ == "__main__":
    exit(main())
