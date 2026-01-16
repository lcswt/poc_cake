"""
Módulo para identificação e gestão de feriados brasileiros.

Este módulo fornece funcionalidades para:
- Identificar feriados nacionais brasileiros
- Criar calendário de feriados para períodos específicos
- Marcar fins de semana e períodos sazonais
"""

from datetime import datetime, date, timedelta
from typing import Dict, List, Set
import pandas as pd


class FeriadosBrasileiros:
    """
    Classe para gerenciar feriados nacionais brasileiros.

    Inclui feriados fixos e móveis (como Páscoa e Carnaval).
    """

    def __init__(self):
        """Inicializa a classe com feriados fixos brasileiros."""
        self.feriados_fixos = {
            (1, 1): "Confraternização Universal",
            (4, 21): "Tiradentes",
            (5, 1): "Dia do Trabalhador",
            (9, 7): "Independência do Brasil",
            (10, 12): "Nossa Senhora Aparecida",
            (11, 2): "Finados",
            (11, 15): "Proclamação da República",
            (12, 25): "Natal",
        }

    def calcular_pascoa(self, ano: int) -> date:
        """
        Calcula a data da Páscoa para um ano específico usando o algoritmo de Gauss.

        Args:
            ano: Ano para calcular a Páscoa

        Returns:
            Data da Páscoa
        """
        # Algoritmo de Gauss para cálculo da Páscoa
        a = ano % 19
        b = ano // 100
        c = ano % 100
        d = b // 4
        e = b % 4
        f = (b + 8) // 25
        g = (b - f + 1) // 3
        h = (19 * a + b - d - g + 15) % 30
        i = c // 4
        k = c % 4
        l = (32 + 2 * e + 2 * i - h - k) % 7
        m = (a + 11 * h + 22 * l) // 451
        n = (h + l - 7 * m + 114) // 31
        p = (h + l - 7 * m + 114) % 31

        return date(ano, n, p + 1)

    def obter_feriados_moveis(self, ano: int) -> Dict[date, str]:
        """
        Calcula feriados móveis para um ano específico.

        Args:
            ano: Ano para calcular os feriados móveis

        Returns:
            Dicionário com datas e nomes dos feriados móveis
        """
        pascoa = self.calcular_pascoa(ano)

        feriados_moveis = {
            # Carnaval (47 dias antes da Páscoa)
            pascoa - timedelta(days=47): "Carnaval (Segunda-feira)",
            pascoa - timedelta(days=46): "Carnaval (Terça-feira)",
            # Sexta-feira Santa (2 dias antes da Páscoa)
            pascoa - timedelta(days=2): "Sexta-feira Santa",
            # Páscoa
            pascoa: "Páscoa",
            # Corpus Christi (60 dias após a Páscoa)
            pascoa + timedelta(days=60): "Corpus Christi",
        }

        return feriados_moveis

    def obter_todos_feriados(self, ano: int) -> Dict[date, str]:
        """
        Obtém todos os feriados (fixos e móveis) para um ano específico.

        Args:
            ano: Ano para obter os feriados

        Returns:
            Dicionário com todas as datas de feriados e seus nomes
        """
        todos_feriados = {}

        # Adicionar feriados fixos
        for (mes, dia), nome in self.feriados_fixos.items():
            data_feriado = date(ano, mes, dia)
            todos_feriados[data_feriado] = nome

        # Adicionar feriados móveis
        feriados_moveis = self.obter_feriados_moveis(ano)
        todos_feriados.update(feriados_moveis)

        return todos_feriados

    def eh_feriado(self, data: date) -> bool:
        """
        Verifica se uma data é feriado nacional brasileiro.

        Args:
            data: Data para verificar

        Returns:
            True se for feriado, False caso contrário
        """
        feriados_ano = self.obter_todos_feriados(data.year)
        return data in feriados_ano

    def eh_fim_de_semana(self, data: date) -> bool:
        """
        Verifica se uma data é fim de semana (sábado ou domingo).

        Args:
            data: Data para verificar

        Returns:
            True se for fim de semana, False caso contrário
        """
        return data.weekday() >= 5  # 5 = sábado, 6 = domingo

    def eh_dezembro(self, data: date) -> bool:
        """
        Verifica se uma data está no mês de dezembro.

        Args:
            data: Data para verificar

        Returns:
            True se for dezembro, False caso contrário
        """
        return data.month == 12

    def criar_calendario_feriados(
        self, data_inicio: date, data_fim: date
    ) -> pd.DataFrame:
        """
        Cria um calendário completo com informações de feriados para um período.

        Args:
            data_inicio: Data de início do período
            data_fim: Data de fim do período

        Returns:
            DataFrame com colunas: data, dia_semana, eh_feriado, eh_fim_semana,
            eh_dezembro, nome_feriado
        """
        # Gerar todas as datas no período
        datas = pd.date_range(start=data_inicio, end=data_fim, freq="D")

        calendario = []

        for data_pd in datas:
            data_obj = data_pd.date()

            # Obter informações da data
            eh_feriado = self.eh_feriado(data_obj)
            eh_fim_semana = self.eh_fim_de_semana(data_obj)
            eh_dezembro = self.eh_dezembro(data_obj)

            # Obter nome do feriado se aplicável
            nome_feriado = None
            if eh_feriado:
                feriados_ano = self.obter_todos_feriados(data_obj.year)
                nome_feriado = feriados_ano.get(data_obj)

            calendario.append(
                {
                    "data": data_obj,
                    "dia_semana": data_obj.weekday(),  # 0 = segunda, 6 = domingo
                    "eh_feriado": eh_feriado,
                    "eh_fim_semana": eh_fim_semana,
                    "eh_dezembro": eh_dezembro,
                    "nome_feriado": nome_feriado,
                    "mes": data_obj.month,
                    "ano": data_obj.year,
                }
            )

        return pd.DataFrame(calendario)


def criar_calendario_5_anos(ano_inicio: int = None) -> pd.DataFrame:
    """
    Função utilitária para criar calendário de feriados para 5 anos.

    Args:
        ano_inicio: Ano de início (padrão: ano atual - 2)

    Returns:
        DataFrame com calendário de 5 anos
    """
    if ano_inicio is None:
        ano_inicio = datetime.now().year - 2

    data_inicio = date(ano_inicio, 1, 1)
    data_fim = date(ano_inicio + 4, 12, 31)

    feriados = FeriadosBrasileiros()
    return feriados.criar_calendario_feriados(data_inicio, data_fim)


def identificar_feriados_brasileiros(datas: List[date]) -> List[bool]:
    """
    Função utilitária para identificar feriados em uma lista de datas.

    Args:
        datas: Lista de datas para verificar

    Returns:
        Lista de booleanos indicando se cada data é feriado
    """
    feriados = FeriadosBrasileiros()
    return [feriados.eh_feriado(data) for data in datas]


if __name__ == "__main__":
    # Exemplo de uso
    feriados = FeriadosBrasileiros()

    # Testar alguns feriados de 2024
    print("Feriados de 2024:")
    feriados_2024 = feriados.obter_todos_feriados(2024)
    for data, nome in sorted(feriados_2024.items()):
        print(f"{data.strftime('%d/%m/%Y')}: {nome}")

    # Criar calendário de exemplo
    print("\nCriando calendário de 5 anos...")
    calendario = criar_calendario_5_anos(2020)
    print(f"Calendário criado com {len(calendario)} dias")
    print(f"Feriados encontrados: {calendario['eh_feriado'].sum()}")
