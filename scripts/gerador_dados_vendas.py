"""
Módulo para geração de dados sintéticos de vendas da fábrica de bolos.

Este módulo implementa:
- Geração de vendas diárias com sazonalidade
- Variação por tipo de bolo e padrões de fim de semana
- Picos de demanda em dezembro e feriados
"""

import pandas as pd
import numpy as np
from datetime import datetime, date, timedelta
from typing import Dict, List, Tuple
import random
import os
import sys

# Adicionar o diretório raiz ao path para importar módulos
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from utils.feriados_brasileiros import FeriadosBrasileiros, criar_calendario_5_anos
from config import DADOS_CONFIG, CAMINHOS


class GeradorDadosVendas:
    """
    Classe para gerar dados sintéticos de vendas com padrões realistas.

    Implementa sazonalidade, variações por tipo de bolo, impacto de feriados
    e padrões de fim de semana.
    """

    def __init__(self, seed: int = 42):
        """
        Inicializa o gerador de dados de vendas.

        Args:
            seed: Semente para reprodutibilidade dos dados gerados
        """
        self.seed = seed
        np.random.seed(seed)
        random.seed(seed)

        self.feriados = FeriadosBrasileiros()
        self.tipos_bolo = DADOS_CONFIG["tipos_bolo"]
        self.precos_unitarios = DADOS_CONFIG["precos_unitarios"]

        # Multiplicadores para diferentes cenários
        self.mult_dezembro = DADOS_CONFIG["multiplicador_dezembro"]
        self.mult_feriado = DADOS_CONFIG["multiplicador_feriado"]
        self.mult_fim_semana = DADOS_CONFIG["multiplicador_fim_semana"]

        # Preferências por tipo de bolo (alguns são mais populares)
        self.popularidade_bolo = {
            "chocolate": 1.5,
            "baunilha": 1.2,
            "morango": 1.3,
            "cenoura": 1.0,
            "coco": 0.8,
            "limao": 0.9,
        }

    def calcular_sazonalidade_mensal(self, mes: int) -> float:
        """
        Calcula multiplicador de sazonalidade baseado no mês.

        Args:
            mes: Mês (1-12)

        Returns:
            Multiplicador de sazonalidade
        """
        # Padrão sazonal: dezembro é pico, janeiro/fevereiro baixa,
        # maio/junho moderada, setembro/outubro crescimento
        sazonalidade = {
            1: 0.7,  # Janeiro - baixa após festas
            2: 0.8,  # Fevereiro - ainda baixa
            3: 0.9,  # Março - recuperação
            4: 1.0,  # Abril - normal
            5: 1.1,  # Maio - dia das mães
            6: 1.0,  # Junho - festa junina
            7: 0.9,  # Julho - férias
            8: 0.9,  # Agosto - férias
            9: 1.1,  # Setembro - volta às aulas
            10: 1.2,  # Outubro - dia das crianças
            11: 1.3,  # Novembro - preparação para dezembro
            12: 2.5,  # Dezembro - pico de vendas
        }
        return sazonalidade.get(mes, 1.0)

    def calcular_variacao_semanal(self, dia_semana: int) -> float:
        """
        Calcula multiplicador baseado no dia da semana.

        Args:
            dia_semana: Dia da semana (0=segunda, 6=domingo)

        Returns:
            Multiplicador para o dia da semana
        """
        # Padrão: fins de semana têm mais vendas
        multiplicadores = {
            0: 0.9,  # Segunda
            1: 1.0,  # Terça
            2: 1.0,  # Quarta
            3: 1.1,  # Quinta
            4: 1.2,  # Sexta
            5: 1.4,  # Sábado
            6: 1.3,  # Domingo
        }
        return multiplicadores.get(dia_semana, 1.0)

    def gerar_quantidade_base(self, tipo_bolo: str) -> int:
        """
        Gera quantidade base de vendas para um tipo de bolo.

        Args:
            tipo_bolo: Tipo do bolo

        Returns:
            Quantidade base de vendas
        """
        # Quantidade base aleatória dentro do range configurado
        quantidade_min = DADOS_CONFIG["quantidade_min"]
        quantidade_max = DADOS_CONFIG["quantidade_max"]

        # Aplicar popularidade do tipo de bolo
        popularidade = self.popularidade_bolo.get(tipo_bolo, 1.0)

        # Gerar quantidade base
        quantidade_base = np.random.randint(quantidade_min, quantidade_max + 1)

        # Aplicar multiplicador de popularidade
        quantidade_final = int(quantidade_base * popularidade)

        return max(quantidade_final, 1)  # Garantir pelo menos 1 venda

    def gerar_preco_unitario(self, tipo_bolo: str, data: date) -> float:
        """
        Gera preço unitário para um tipo de bolo em uma data específica.

        Args:
            tipo_bolo: Tipo do bolo
            data: Data da venda

        Returns:
            Preço unitário
        """
        preco_min, preco_max = self.precos_unitarios[tipo_bolo]

        # Preço base aleatório
        preco_base = np.random.uniform(preco_min, preco_max)

        # Pequena variação sazonal no preço (dezembro mais caro)
        if data.month == 12:
            preco_base *= 1.1

        return round(preco_base, 2)

    def aplicar_multiplicadores_especiais(
        self, quantidade: int, data: date, eh_feriado: bool, eh_fim_semana: bool
    ) -> int:
        """
        Aplica multiplicadores especiais baseados em condições da data.

        Args:
            quantidade: Quantidade base
            data: Data da venda
            eh_feriado: Se é feriado
            eh_fim_semana: Se é fim de semana

        Returns:
            Quantidade ajustada
        """
        multiplicador_total = 1.0

        # Multiplicador de dezembro
        if data.month == 12:
            multiplicador_total *= self.mult_dezembro

        # Multiplicador de feriado
        if eh_feriado:
            multiplicador_total *= self.mult_feriado

        # Multiplicador de fim de semana (se não for feriado)
        elif eh_fim_semana:
            multiplicador_total *= self.mult_fim_semana

        # Aplicar sazonalidade mensal
        multiplicador_total *= self.calcular_sazonalidade_mensal(data.month)

        # Aplicar variação semanal
        multiplicador_total *= self.calcular_variacao_semanal(data.weekday())

        # Adicionar ruído aleatório (±20%)
        ruido = np.random.uniform(0.8, 1.2)
        multiplicador_total *= ruido

        quantidade_final = int(quantidade * multiplicador_total)
        return max(quantidade_final, 1)  # Garantir pelo menos 1 venda

    def gerar_vendas_dia(self, data: date, calendario_info: Dict) -> List[Dict]:
        """
        Gera vendas para um dia específico.

        Args:
            data: Data para gerar vendas
            calendario_info: Informações do calendário (feriados, etc.)

        Returns:
            Lista de registros de vendas do dia
        """
        vendas_dia = []

        eh_feriado = calendario_info.get("eh_feriado", False)
        eh_fim_semana = calendario_info.get("eh_fim_semana", False)

        # Gerar vendas para cada tipo de bolo
        for tipo_bolo in self.tipos_bolo:
            # Quantidade base
            quantidade_base = self.gerar_quantidade_base(tipo_bolo)

            # Aplicar multiplicadores especiais
            quantidade_final = self.aplicar_multiplicadores_especiais(
                quantidade_base, data, eh_feriado, eh_fim_semana
            )

            # Gerar preço unitário
            preco_unitario = self.gerar_preco_unitario(tipo_bolo, data)

            # Criar registro de venda
            venda = {
                "data": data,
                "tipo_bolo": tipo_bolo,
                "quantidade_vendida": quantidade_final,
                "preco_unitario": preco_unitario,
            }

            vendas_dia.append(venda)

        return vendas_dia

    def gerar_dados_vendas_periodo(
        self, data_inicio: date, data_fim: date
    ) -> pd.DataFrame:
        """
        Gera dados de vendas para um período específico.

        Args:
            data_inicio: Data de início
            data_fim: Data de fim

        Returns:
            DataFrame com dados de vendas
        """
        print(f"Gerando dados de vendas de {data_inicio} a {data_fim}...")

        # Criar calendário com informações de feriados
        calendario = self.feriados.criar_calendario_feriados(data_inicio, data_fim)

        todas_vendas = []

        # Gerar vendas para cada dia
        for _, row in calendario.iterrows():
            data_atual = row["data"]

            # Informações do calendário para o dia
            calendario_info = {
                "eh_feriado": row["eh_feriado"],
                "eh_fim_semana": row["eh_fim_semana"],
                "eh_dezembro": row["eh_dezembro"],
                "mes": row["mes"],
                "dia_semana": row["dia_semana"],
            }

            # Gerar vendas do dia
            vendas_dia = self.gerar_vendas_dia(data_atual, calendario_info)
            todas_vendas.extend(vendas_dia)

        # Converter para DataFrame
        df_vendas = pd.DataFrame(todas_vendas)

        print(f"Dados de vendas gerados: {len(df_vendas)} registros")
        print(f"Período: {df_vendas['data'].min()} a {df_vendas['data'].max()}")
        print(f"Tipos de bolo: {df_vendas['tipo_bolo'].unique()}")
        print(f"Quantidade total vendida: {df_vendas['quantidade_vendida'].sum():,}")

        return df_vendas

    def gerar_dados_5_anos(self) -> pd.DataFrame:
        """
        Gera dados de vendas para 5 anos conforme configuração.

        Returns:
            DataFrame com 5 anos de dados de vendas
        """
        data_inicio = DADOS_CONFIG["data_inicio"].date()
        data_fim = DADOS_CONFIG["data_fim"].date()

        return self.gerar_dados_vendas_periodo(data_inicio, data_fim)

    def salvar_dados_bronze(self, df_vendas: pd.DataFrame) -> str:
        """
        Salva dados de vendas na camada Bronze.

        Args:
            df_vendas: DataFrame com dados de vendas

        Returns:
            Caminho do arquivo salvo
        """
        # Criar diretório se não existir
        caminho_bronze = CAMINHOS["dados_bronze"]
        os.makedirs(caminho_bronze, exist_ok=True)

        # Caminho do arquivo
        arquivo_vendas = os.path.join(caminho_bronze, "vendas_diarias.csv")

        # Salvar dados
        df_vendas.to_csv(arquivo_vendas, index=False, date_format="%Y-%m-%d")

        print(f"Dados de vendas salvos em: {arquivo_vendas}")
        print(f"Tamanho do arquivo: {len(df_vendas)} registros")

        return arquivo_vendas


class GeradorDadosCustos:
    """
    Classe para gerar dados sintéticos de custos com correlação ao volume de produção.

    Implementa custos por categoria (ingredientes, mão de obra, energia, logística)
    com correlação realista ao volume de vendas.
    """

    def __init__(self, seed: int = 42):
        """
        Inicializa o gerador de dados de custos.

        Args:
            seed: Semente para reprodutibilidade dos dados gerados
        """
        self.seed = seed
        np.random.seed(seed)
        random.seed(seed)

        # Configurações de custos
        self.custos_config = {
            "custo_ingredientes": (800, 2000),
            "custo_mao_obra": (500, 1200),
            "custo_energia": (200, 600),
            "custo_logistica": (150, 400),
            "correlacao_volume": 0.7,
        }

        # Usar configuração do config.py se disponível
        try:
            from config import CUSTOS_CONFIG

            self.custos_config = CUSTOS_CONFIG
        except ImportError:
            pass  # Usar configuração padrão

    def calcular_volume_producao_dia(self, vendas_dia: pd.DataFrame) -> int:
        """
        Calcula o volume total de produção para um dia baseado nas vendas.

        Args:
            vendas_dia: DataFrame com vendas do dia

        Returns:
            Volume total de produção do dia
        """
        if vendas_dia.empty:
            return 0

        return vendas_dia["quantidade_vendida"].sum()

    def gerar_custo_base_categoria(self, categoria: str) -> float:
        """
        Gera custo base para uma categoria específica.

        Args:
            categoria: Nome da categoria de custo

        Returns:
            Custo base da categoria
        """
        faixa_custo = self.custos_config.get(f"custo_{categoria}", (100, 500))
        custo_min, custo_max = faixa_custo

        return np.random.uniform(custo_min, custo_max)

    def aplicar_correlacao_volume(
        self, custo_base: float, volume_producao: int, volume_medio: float
    ) -> float:
        """
        Aplica correlação entre custo e volume de produção.

        Args:
            custo_base: Custo base da categoria
            volume_producao: Volume de produção do dia
            volume_medio: Volume médio de produção

        Returns:
            Custo ajustado pela correlação com volume
        """
        correlacao = self.custos_config.get("correlacao_volume", 0.7)

        # Calcular fator de volume (relação com a média)
        if volume_medio > 0:
            fator_volume = volume_producao / volume_medio
        else:
            fator_volume = 1.0

        # Aplicar correlação: parte fixa + parte variável
        custo_fixo = custo_base * (1 - correlacao)
        custo_variavel = custo_base * correlacao * fator_volume

        # Adicionar ruído aleatório (±10%)
        ruido = np.random.uniform(0.9, 1.1)

        custo_final = (custo_fixo + custo_variavel) * ruido

        return max(custo_final, 0)  # Garantir que não seja negativo

    def gerar_custos_dia(
        self, data: date, volume_producao: int, volume_medio: float
    ) -> Dict:
        """
        Gera custos para um dia específico.

        Args:
            data: Data para gerar custos
            volume_producao: Volume de produção do dia
            volume_medio: Volume médio de produção

        Returns:
            Dicionário com custos por categoria
        """
        categorias = ["ingredientes", "mao_obra", "energia", "logistica"]
        custos_dia = {"data": data}

        for categoria in categorias:
            # Gerar custo base
            custo_base = self.gerar_custo_base_categoria(categoria)

            # Aplicar correlação com volume
            custo_final = self.aplicar_correlacao_volume(
                custo_base, volume_producao, volume_medio
            )

            # Arredondar para 2 casas decimais
            custos_dia[f"custo_{categoria}"] = round(custo_final, 2)

        return custos_dia

    def gerar_dados_custos_periodo(self, df_vendas: pd.DataFrame) -> pd.DataFrame:
        """
        Gera dados de custos para um período baseado nas vendas.

        Args:
            df_vendas: DataFrame com dados de vendas

        Returns:
            DataFrame com dados de custos
        """
        print("Gerando dados de custos correlacionados com volume de produção...")

        # Calcular volume médio de produção
        vendas_por_dia = df_vendas.groupby("data")["quantidade_vendida"].sum()
        volume_medio = vendas_por_dia.mean()

        print(f"Volume médio de produção: {volume_medio:.0f} unidades/dia")

        todos_custos = []

        # Gerar custos para cada dia único
        for data in df_vendas["data"].unique():
            # Filtrar vendas do dia
            vendas_dia = df_vendas[df_vendas["data"] == data]

            # Calcular volume de produção do dia
            volume_producao = self.calcular_volume_producao_dia(vendas_dia)

            # Gerar custos do dia
            custos_dia = self.gerar_custos_dia(data, volume_producao, volume_medio)
            todos_custos.append(custos_dia)

        # Converter para DataFrame
        df_custos = pd.DataFrame(todos_custos)

        # Ordenar por data
        df_custos = df_custos.sort_values("data").reset_index(drop=True)

        print(f"Dados de custos gerados: {len(df_custos)} registros")
        print(f"Período: {df_custos['data'].min()} a {df_custos['data'].max()}")

        return df_custos

    def salvar_dados_bronze(self, df_custos: pd.DataFrame) -> str:
        """
        Salva dados de custos na camada Bronze.

        Args:
            df_custos: DataFrame com dados de custos

        Returns:
            Caminho do arquivo salvo
        """
        # Criar diretório se não existir
        caminho_bronze = CAMINHOS["dados_bronze"]
        os.makedirs(caminho_bronze, exist_ok=True)

        # Caminho do arquivo
        arquivo_custos = os.path.join(caminho_bronze, "custos_producao.csv")

        # Salvar dados
        df_custos.to_csv(arquivo_custos, index=False, date_format="%Y-%m-%d")

        print(f"Dados de custos salvos em: {arquivo_custos}")
        print(f"Tamanho do arquivo: {len(df_custos)} registros")

        return arquivo_custos


def gerar_dados_vendas_completos(seed: int = 42) -> str:
    """
    Função principal para gerar dados completos de vendas.

    Args:
        seed: Semente para reprodutibilidade

    Returns:
        Caminho do arquivo gerado
    """
    print("=== Iniciando geração de dados de vendas ===")

    # Criar gerador
    gerador = GeradorDadosVendas(seed=seed)

    # Gerar dados de 5 anos
    df_vendas = gerador.gerar_dados_5_anos()

    # Salvar na camada Bronze
    arquivo_salvo = gerador.salvar_dados_bronze(df_vendas)

    # Estatísticas finais
    print("\n=== Estatísticas dos dados gerados ===")
    print(f"Total de registros: {len(df_vendas):,}")
    print(f"Período: {df_vendas['data'].min()} a {df_vendas['data'].max()}")
    print(f"Tipos de bolo: {len(df_vendas['tipo_bolo'].unique())}")
    print(f"Quantidade total vendida: {df_vendas['quantidade_vendida'].sum():,}")
    print(
        f"Receita total: R$ {(df_vendas['quantidade_vendida'] * df_vendas['preco_unitario']).sum():,.2f}"
    )

    # Estatísticas por tipo de bolo
    print("\n=== Vendas por tipo de bolo ===")
    vendas_por_tipo = (
        df_vendas.groupby("tipo_bolo")
        .agg({"quantidade_vendida": "sum", "preco_unitario": "mean"})
        .round(2)
    )
    print(vendas_por_tipo)

    print(f"\n=== Dados salvos em: {arquivo_salvo} ===")

    return arquivo_salvo


def gerar_dados_custos_completos(seed: int = 42) -> str:
    """
    Função principal para gerar dados completos de custos.

    Args:
        seed: Semente para reprodutibilidade

    Returns:
        Caminho do arquivo gerado
    """
    print("=== Iniciando geração de dados de custos ===")

    # Verificar se dados de vendas existem
    arquivo_vendas = os.path.join(CAMINHOS["dados_bronze"], "vendas_diarias.csv")
    if not os.path.exists(arquivo_vendas):
        print(
            "ERRO: Dados de vendas não encontrados. Execute primeiro a geração de vendas."
        )
        return ""

    # Carregar dados de vendas
    print("Carregando dados de vendas...")
    df_vendas = pd.read_csv(arquivo_vendas, parse_dates=["data"])
    print(f"Dados de vendas carregados: {len(df_vendas)} registros")

    # Criar gerador de custos
    gerador_custos = GeradorDadosCustos(seed=seed)

    # Gerar dados de custos
    df_custos = gerador_custos.gerar_dados_custos_periodo(df_vendas)

    # Salvar na camada Bronze
    arquivo_salvo = gerador_custos.salvar_dados_bronze(df_custos)

    # Estatísticas finais
    print("\n=== Estatísticas dos dados de custos gerados ===")
    print(f"Total de registros: {len(df_custos):,}")
    print(f"Período: {df_custos['data'].min()} a {df_custos['data'].max()}")

    # Estatísticas por categoria
    categorias = [
        "custo_ingredientes",
        "custo_mao_obra",
        "custo_energia",
        "custo_logistica",
    ]
    print("\n=== Custos por categoria ===")
    for categoria in categorias:
        media = df_custos[categoria].mean()
        total = df_custos[categoria].sum()
        print(f"{categoria}: Média R$ {media:.2f}/dia, Total R$ {total:,.2f}")

    # Custo total
    df_custos["custo_total"] = df_custos[categorias].sum(axis=1)
    custo_total_periodo = df_custos["custo_total"].sum()
    custo_medio_dia = df_custos["custo_total"].mean()

    print(f"\nCusto total do período: R$ {custo_total_periodo:,.2f}")
    print(f"Custo médio por dia: R$ {custo_medio_dia:.2f}")

    print(f"\n=== Dados salvos em: {arquivo_salvo} ===")

    return arquivo_salvo


if __name__ == "__main__":
    # Executar geração de dados de vendas
    arquivo_vendas = gerar_dados_vendas_completos()
    print(f"Vendas concluídas! Arquivo: {arquivo_vendas}")

    # Executar geração de dados de custos
    arquivo_custos = gerar_dados_custos_completos()
    print(f"Custos concluídos! Arquivo: {arquivo_custos}")

    print("\n=== PROCESSO COMPLETO FINALIZADO ===")
    print(f"Arquivos gerados:")
    print(f"- Vendas: {arquivo_vendas}")
    print(f"- Custos: {arquivo_custos}")
