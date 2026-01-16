#!/usr/bin/env python3
"""
Script de conveniência para inicializar o dashboard da Fábrica de Bolos ML.

Este é um wrapper simples para o script de inicialização completo.
"""

import os
import sys
import subprocess


def main():
    """Executa o script de inicialização do dashboard."""
    # Caminho para o script de inicialização
    script_inicializacao = os.path.join("scripts", "inicializar_dashboard.py")

    # Verificar se script existe
    if not os.path.exists(script_inicializacao):
        print("❌ Script de inicialização não encontrado!")
        print(f"Procurando em: {script_inicializacao}")
        return 1

    # Executar script de inicialização com argumentos passados
    comando = [sys.executable, script_inicializacao] + sys.argv[1:]

    try:
        return subprocess.run(comando).returncode
    except KeyboardInterrupt:
        print("\n⚠️ Inicialização interrompida pelo usuário")
        return 130
    except Exception as e:
        print(f"❌ Erro ao executar inicialização: {e}")
        return 1


if __name__ == "__main__":
    exit(main())
