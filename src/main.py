from pathlib import Path
import pandas as pd
import matplotlib.pyplot as plt

BASE_DIR = Path(__file__).resolve().parent.parent
ARQUIVO_CSV = BASE_DIR / "data" / "medicamentos.csv"
PASTA_RELATORIOS = BASE_DIR / "reports"
print("Diretório principal:", BASE_DIR)
print("Caminho do CSV:", ARQUIVO_CSV)
print("Arquivo existe?", ARQUIVO_CSV.exists())
PASTA_RELATORIOS.mkdir(exist_ok=True)

COLUNAS_MEDICAMENTOS = [
    "medicamento",
    "concentracao",
    "apresentacao"
]

def carregar_dados(caminho_csv=ARQUIVO_CSV):
    """Carrega os dados do arquivo CSV."""
    try:
        dados = pd.read_csv(caminho_csv)
        colunas_obrigatorias = COLUNAS_MEDICAMENTOS + ["farmacia", "preco"]
        if not set(colunas_obrigatorias).issubset(dados.columns):
            raise ValueError("O arquivo CSV possui colunas inválidas.")

        for coluna in colunas_obrigatorias:
            if coluna != "preco":
                dados[coluna] = dados[coluna].astype("string").str.strip()
        dados["preco"] = pd.to_numeric(
            dados["preco"], errors="coerce"
        )

        dados = dados.dropna(subset=colunas_obrigatorias)
        dados = dados[dados["preco"] > 0]

        if dados.empty:
            raise ValueError("Não existem dados válidos para analisar.")
        return dados 

    except FileNotFoundError:
        print("Erro: arquivo CSV não encontrado.")
        return None
    except Exception as erro:
        print(f"Erro ao carregar os dados: {erro}")
        return None

def analisar_precos(dados):
    """Compara os preços dos medicamentos."""

    resultado = dados.groupby(
        COLUNAS_MEDICAMENTOS
    ).agg(
        menor_preco=("preco", "min"),
        maior_preco=("preco", "max"),
        preco_medio=("preco", "mean")
    ).reset_index()

    menores_precos = dados.merge(
        resultado[COLUNAS_MEDICAMENTOS + ["menor_preco"]],
        on=COLUNAS_MEDICAMENTOS
    )
    melhores_farmacias = menores_precos[
        menores_precos["preco"] == menores_precos["menor_preco"]
    ]

    farmacias = melhores_farmacias.groupby(
        COLUNAS_MEDICAMENTOS
    )["farmacia"].agg(
        lambda nomes: ", ".join(sorted(nomes.unique()))
    ).reset_index(name="melhor_farmacia")

    resultado = resultado.merge(
        farmacias,
        on=COLUNAS_MEDICAMENTOS
    )

   
    resultado["diferenca_precos"] = (
        resultado["maior_preco"] - resultado["menor_preco"]
    )

    return resultado.sort_values(
        by="menor_preco"
    )


def exibir_resultados(resultado):
    """Exibe os resultados no terminal."""

    print("\n========== ANALISADOR DE PREÇOS PARA FARMACIA ==========")

    for _, linha in resultado.iterrows():

        print(f"\nMedicamento: {linha['medicamento']}")
        print(f"Concentração: {linha['concentracao']}")
        print(f"Apresentação: {linha['apresentacao']}")

        print(f"Menor preço: R$ {linha['menor_preco']:.2f}")
        print(f"Melhor farmácia: {linha['melhor_farmacia']}")

        print(f"Maior preço: R$ {linha['maior_preco']:.2f}")
        print(f"Preço médio: R$ {linha['preco_medio']:.2f}")

        print(
            f"Diferença entre maior e menor preço: "
            f"R$ {linha['diferenca_precos']:.2f}"
        )

        print("----------------------------------------")


def exportar_relatorio(resultado):
    """Exporta os resultados para um novo arquivo CSV."""

    caminho = PASTA_RELATORIOS / "resultado_analise.csv"

    resultado.to_csv(
        caminho,
        index=False,
        encoding="utf-8-sig"
    )

    print(f"\nRelatório salvo em: {caminho}")

def gerar_grafico(dados):
    """Gera gráficos comparativos dos preços."""

    for medicamento, grupo in dados.groupby("medicamento"):

        plt.figure(figsize=(9, 5))

        menor_preco = grupo["preco"].min()

        # Destacando o menor preço que fica verde.
        cores = [
            "green" if preco == menor_preco else "steelblue"
            for preco in grupo["preco"]
        ]
        # O tipo do gráfico é o de barras na vertical.
        barras = plt.bar(
            grupo["farmacia"],
            grupo["preco"],
            color=cores
        )

        # Adiciona os valores acima das barras.
        for barra in barras:

            altura = barra.get_height()

            plt.text(
                barra.get_x() + barra.get_width() / 2,
                altura,
                f"R$ {altura:.2f}",
                ha="center",
                va="bottom",
                fontsize=10
            )

        plt.title(
            f"Comparação de preços - {medicamento}",
            fontsize=14
        )

        plt.xlabel("Farmácias")
        plt.ylabel("Preço (R$)")

        plt.grid(
            axis="y",
            linestyle="--",
            alpha=0.5
        )

        plt.legend(
            handles=[
                plt.Rectangle((0, 0), 1, 1, color="green"),
                plt.Rectangle((0, 0), 1, 1, color="steelblue")
            ],
            labels=["Menor preço", "Outros preços"]
        )

        plt.tight_layout()

        nome_arquivo = medicamento.lower().replace(" ", "_")

        caminho = PASTA_RELATORIOS / f"{nome_arquivo}.png" # Define o caminho de saída da imagem em PNG.

        plt.savefig(caminho)

        plt.show()

        plt.close()

        print(f"Gráfico salvo: {caminho}")


def main(): 

    dados = carregar_dados()

    if dados is None:
        return

    resultado = analisar_precos(dados)

    exibir_resultados(resultado)

    exportar_relatorio(resultado)

    gerar_grafico(dados)


if __name__ == "__main__":
    main()