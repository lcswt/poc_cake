"""
Script principal para geração completa de dados sintéticos da fábrica de bolos.

Este script integra os geradores de vendas e custos, garantindo:
- Período exato de 5 anos de dados
- Persistência na camada Bronze
- Correlação entre vendas e custos
- Validação de integridade dos dados gerados
"""

import os
import sys
import pandas as pd
from datetime import datetime, date, timedelta
from typing import Tuple, Dict, Any

# Adicionar o diretório raiz ao path para importar módulos
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from scripts.gerador_dados_vendas import GeradorDadosVendas, GeradorDadosCustos
from utils.feriados_brasileiros import FeriadosBrasileiros
from config import DADOS_CONFIG, CUSTOS_CONFIG, CAMINHOS


class GeradorDadosPrincipal:
    """
    Classe principal para coordenar a geração completa de dados sintéticos.

    Responsável por:
    - Integrar geradores de vendas e custos
    - Garantir período exato de 5 anos
    - Validar integridade dos dados
    - Persistir na camada Bronze
    """

    def __init__(self, seed: int = 42):
        """
        Inicializa o gerador principal.

        Args:
            seed: Semente para reprodutibilidade dos dados
        """
        self.seed = seed
        self.data_inicio = DADOS_CONFIG["data_inicio"].date()
        self.data_fim = DADOS_CONFIG["data_fim"].date()

        # Validar período de 5 anos
        self._validar_periodo_5_anos()

        # Inicializar geradores
        self.gerador_vendas = GeradorDadosVendas(seed=seed)
        self.gerador_custos = GeradorDadosCustos(seed=seed)
        self.feriados = FeriadosBrasileiros()

    def _validar_periodo_5_anos(self) -> None:
        """
        Valida se o período configurado corresponde exatamente a 5 anos.

        Raises:
            ValueError: Se o período não for exatamente 5 anos
        """
        diferenca = self.data_fim - self.data_inicio
        dias_periodo = diferenca.days + 1  # +1 para incluir o último dia

        # Calcular dias esperados para 5 anos (considerando anos bissextos)
        anos = []
        for ano in range(self.data_inicio.year, self.data_fim.year + 1):
            anos.append(ano)

        dias_esperados = 0
        for ano in anos:
            if self._eh_ano_bissexto(ano):
                dias_esperados += 366
            else:
                dias_esperados += 365

        if dias_periodo != dias_esperados:
            raise ValueError(
                f"Período configurado não corresponde a 5 anos completos. "
                f"Esperado: {dias_esperados} dias, Atual: {dias_periodo} dias"
            )

        print(f"✓ Período validado: {dias_periodo} dias ({len(anos)} anos)")

    def _eh_ano_bissexto(self, ano: int) -> bool:
        """
        Verifica se um ano é bissexto.

        Args:
            ano: Ano para verificar

        Returns:
            True se for bissexto, False caso contrário
        """
        return (ano % 4 == 0 and ano % 100 != 0) or (ano % 400 == 0)

    def _criar_diretorios(self) -> None:
        """Cria os diretórios necessários se não existirem."""
        for caminho in CAMINHOS.values():
            os.makedirs(caminho, exist_ok=True)
            print(f"✓ Diretório criado/verificado: {caminho}")

    def _validar_dados_vendas(self, df_vendas: pd.DataFrame) -> Dict[str, Any]:
        """
        Valida a integridade dos dados de vendas gerados.

        Args:
            df_vendas: DataFrame com dados de vendas

        Returns:
            Dicionário com estatísticas de validação
        """
        print("\n=== Validando dados de vendas ===")

        validacao = {
            "total_registros": len(df_vendas),
            "periodo_inicio": df_vendas["data"].min(),
            "periodo_fim": df_vendas["data"].max(),
            "tipos_bolo": df_vendas["tipo_bolo"].unique().tolist(),
            "dias_unicos": df_vendas["data"].nunique(),
            "registros_nulos": df_vendas.isnull().sum().sum(),
            "quantidade_total": df_vendas["quantidade_vendida"].sum(),
            "receita_total": (
                df_vendas["quantidade_vendida"] * df_vendas["preco_unitario"]
            ).sum(),
        }

        # Validações específicas
        diferenca_dias = (
            validacao["periodo_fim"] - validacao["periodo_inicio"]
        ).days + 1
        tipos_esperados = set(DADOS_CONFIG["tipos_bolo"])
        tipos_encontrados = set(validacao["tipos_bolo"])

        # Verificar período
        if diferenca_dias != validacao["dias_unicos"]:
            raise ValueError(
                f"Dados não cobrem todos os dias do período: {diferenca_dias} esperados, {validacao['dias_unicos']} encontrados"
            )

        # Verificar tipos de bolo
        if tipos_encontrados != tipos_esperados:
            raise ValueError(
                f"Tipos de bolo incorretos. Esperados: {tipos_esperados}, Encontrados: {tipos_encontrados}"
            )

        # Verificar valores nulos
        if validacao["registros_nulos"] > 0:
            raise ValueError(
                f"Encontrados {validacao['registros_nulos']} valores nulos nos dados"
            )

        print("✓ Dados de vendas validados com sucesso")
        return validacao

    def _validar_dados_custos(
        self, df_custos: pd.DataFrame, df_vendas: pd.DataFrame
    ) -> Dict[str, Any]:
        """
        Valida a integridade dos dados de custos gerados.

        Args:
            df_custos: DataFrame com dados de custos
            df_vendas: DataFrame com dados de vendas para comparação

        Returns:
            Dicionário com estatísticas de validação
        """
        print("\n=== Validando dados de custos ===")

        categorias_custo = [
            "custo_ingredientes",
            "custo_mao_obra",
            "custo_energia",
            "custo_logistica",
        ]

        validacao = {
            "total_registros": len(df_custos),
            "periodo_inicio": df_custos["data"].min(),
            "periodo_fim": df_custos["data"].max(),
            "dias_unicos": df_custos["data"].nunique(),
            "registros_nulos": df_custos.isnull().sum().sum(),
            "categorias_custo": categorias_custo,
            "custo_total_periodo": df_custos[categorias_custo].sum().sum(),
        }

        # Validações específicas
        dias_vendas = df_vendas["data"].nunique()

        # Verificar correspondência com dados de vendas
        if validacao["dias_unicos"] != dias_vendas:
            raise ValueError(
                f"Dados de custos não correspondem aos dias de vendas: {validacao['dias_unicos']} vs {dias_vendas}"
            )

        # Verificar valores nulos
        if validacao["registros_nulos"] > 0:
            raise ValueError(
                f"Encontrados {validacao['registros_nulos']} valores nulos nos dados de custos"
            )

        # Verificar se todas as categorias estão presentes
        colunas_custos = [col for col in df_custos.columns if col.startswith("custo_")]
        if set(colunas_custos) != set(categorias_custo):
            raise ValueError(
                f"Categorias de custo incorretas. Esperadas: {categorias_custo}, Encontradas: {colunas_custos}"
            )

        # Verificar valores positivos
        for categoria in categorias_custo:
            if (df_custos[categoria] < 0).any():
                raise ValueError(f"Encontrados valores negativos em {categoria}")

        print("✓ Dados de custos validados com sucesso")
        return validacao

    def _gerar_relatorio_final(
        self, validacao_vendas: Dict, validacao_custos: Dict
    ) -> None:
        """
        Gera relatório final com estatísticas dos dados gerados.

        Args:
            validacao_vendas: Estatísticas de validação das vendas
            validacao_custos: Estatísticas de validação dos custos
        """
        print("\n" + "=" * 60)
        print("RELATÓRIO FINAL - GERAÇÃO DE DADOS SINTÉTICOS")
        print("=" * 60)

        print(f"\n📊 PERÍODO DOS DADOS:")
        print(f"   Início: {validacao_vendas['periodo_inicio']}")
        print(f"   Fim: {validacao_vendas['periodo_fim']}")
        print(f"   Total de dias: {validacao_vendas['dias_unicos']}")

        print(f"\n🛒 DADOS DE VENDAS:")
        print(f"   Total de registros: {validacao_vendas['total_registros']:,}")
        print(f"   Tipos de bolo: {len(validacao_vendas['tipos_bolo'])}")
        print(
            f"   Quantidade total vendida: {validacao_vendas['quantidade_total']:,} unidades"
        )
        print(f"   Receita total: R$ {validacao_vendas['receita_total']:,.2f}")

        print(f"\n💰 DADOS DE CUSTOS:")
        print(f"   Total de registros: {validacao_custos['total_registros']:,}")
        print(f"   Categorias de custo: {len(validacao_custos['categorias_custo'])}")
        print(
            f"   Custo total do período: R$ {validacao_custos['custo_total_periodo']:,.2f}"
        )

        # Calcular margem bruta
        margem_bruta = (
            validacao_vendas["receita_total"] - validacao_custos["custo_total_periodo"]
        )
        margem_percentual = (margem_bruta / validacao_vendas["receita_total"]) * 100

        print(f"\n📈 ANÁLISE FINANCEIRA:")
        print(f"   Receita total: R$ {validacao_vendas['receita_total']:,.2f}")
        print(f"   Custo total: R$ {validacao_custos['custo_total_periodo']:,.2f}")
        print(f"   Margem bruta: R$ {margem_bruta:,.2f}")
        print(f"   Margem percentual: {margem_percentual:.1f}%")

        print(f"\n📁 ARQUIVOS GERADOS:")
        print(
            f"   Vendas: {os.path.join(CAMINHOS['dados_bronze'], 'vendas_diarias.csv')}"
        )
        print(
            f"   Custos: {os.path.join(CAMINHOS['dados_bronze'], 'custos_producao.csv')}"
        )

        print("\n✅ GERAÇÃO COMPLETA FINALIZADA COM SUCESSO!")
        print("=" * 60)

    def gerar_dados_completos(self) -> Tuple[str, str]:
        """
        Executa a geração completa de dados sintéticos.

        Returns:
            Tupla com caminhos dos arquivos gerados (vendas, custos)
        """
        print("🚀 INICIANDO GERAÇÃO COMPLETA DE DADOS SINTÉTICOS")
        print(f"Período: {self.data_inicio} a {self.data_fim}")
        print(f"Semente: {self.seed}")

        # Criar diretórios necessários
        self._criar_diretorios()

        # 1. Gerar dados de vendas
        print("\n📊 ETAPA 1: Gerando dados de vendas...")
        df_vendas = self.gerador_vendas.gerar_dados_5_anos()
        validacao_vendas = self._validar_dados_vendas(df_vendas)

        # 2. Gerar dados de custos baseados nas vendas
        print("\n💰 ETAPA 2: Gerando dados de custos...")
        df_custos = self.gerador_custos.gerar_dados_custos_periodo(df_vendas)
        validacao_custos = self._validar_dados_custos(df_custos, df_vendas)

        # 3. Persistir dados na camada Bronze
        print("\n💾 ETAPA 3: Persistindo dados na camada Bronze...")
        arquivo_vendas = self.gerador_vendas.salvar_dados_bronze(df_vendas)
        arquivo_custos = self.gerador_custos.salvar_dados_bronze(df_custos)

        # 4. Gerar relatório final
        self._gerar_relatorio_final(validacao_vendas, validacao_custos)

        return arquivo_vendas, arquivo_custos

    def verificar_dados_existentes(self) -> Dict[str, bool]:
        """
        Verifica se já existem dados na camada Bronze.

        Returns:
            Dicionário indicando quais arquivos existem
        """
        arquivo_vendas = os.path.join(CAMINHOS["dados_bronze"], "vendas_diarias.csv")
        arquivo_custos = os.path.join(CAMINHOS["dados_bronze"], "custos_producao.csv")

        return {
            "vendas": os.path.exists(arquivo_vendas),
            "custos": os.path.exists(arquivo_custos),
            "arquivo_vendas": arquivo_vendas,
            "arquivo_custos": arquivo_custos,
        }

    def limpar_dados_existentes(self) -> None:
        """Remove dados existentes na camada Bronze."""
        dados_existentes = self.verificar_dados_existentes()

        if dados_existentes["vendas"]:
            os.remove(dados_existentes["arquivo_vendas"])
            print(f"✓ Arquivo de vendas removido: {dados_existentes['arquivo_vendas']}")

        if dados_existentes["custos"]:
            os.remove(dados_existentes["arquivo_custos"])
            print(f"✓ Arquivo de custos removido: {dados_existentes['arquivo_custos']}")


def main(forcar_regeneracao: bool = False):
    """
    Função principal para execução do script.

    Args:
        forcar_regeneracao: Se True, regenera dados sem perguntar
    """
    print("POC FÁBRICA DE BOLOS - GERADOR DE DADOS SINTÉTICOS")
    print("=" * 60)

    # Criar gerador principal
    gerador = GeradorDadosPrincipal(seed=42)

    # Verificar se já existem dados
    dados_existentes = gerador.verificar_dados_existentes()

    if dados_existentes["vendas"] or dados_existentes["custos"]:
        print("\n⚠️  DADOS EXISTENTES ENCONTRADOS:")
        if dados_existentes["vendas"]:
            print(f"   - Vendas: {dados_existentes['arquivo_vendas']}")
        if dados_existentes["custos"]:
            print(f"   - Custos: {dados_existentes['arquivo_custos']}")

        if forcar_regeneracao:
            print("🔄 Forçando regeneração de dados...")
            gerador.limpar_dados_existentes()
            print("✓ Dados existentes removidos")
        else:
            resposta = (
                input("\nDeseja sobrescrever os dados existentes? (s/N): ")
                .lower()
                .strip()
            )

            if resposta in ["s", "sim", "y", "yes"]:
                gerador.limpar_dados_existentes()
                print("✓ Dados existentes removidos")
            else:
                print("❌ Operação cancelada pelo usuário")
                return

    try:
        # Executar geração completa
        arquivo_vendas, arquivo_custos = gerador.gerar_dados_completos()

        print(f"\n🎉 SUCESSO! Dados gerados com sucesso:")
        print(f"   📊 Vendas: {arquivo_vendas}")
        print(f"   💰 Custos: {arquivo_custos}")

    except Exception as e:
        print(f"\n❌ ERRO durante a geração de dados: {str(e)}")
        raise


if __name__ == "__main__":
    main()
