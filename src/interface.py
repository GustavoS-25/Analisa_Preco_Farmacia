import tkinter as tk
from tkinter import ttk, filedialog, messagebox

from main import (
    carregar_dados,
    analisar_precos,
    exportar_relatorio,
    gerar_grafico
)


class AnaliseFarmaciaApp:

    def __init__(self, root):

        self.root = root
        self.root.title("Analisa Farmácia")
        self.root.geometry("1050x600")
        self.root.minsize(850, 500)

        self.dados = None
        self.resultado = None
        self.busca_var = tk.StringVar()
        self.farmacia_var = tk.StringVar()

        self.criar_interface()

    def criar_interface(self):

        # Título
        titulo = tk.Label(
            self.root,
            text="ANALISADOR DE PREÇOS PARA FARMACIA",
            font=("Arial", 22, "bold"),
            fg="#1F4E79"
        )

        titulo.pack(pady=20)

        subtitulo = tk.Label(
            self.root,
            text="Sistema de comparação de preços de medicamentos",
            font=("Arial", 11)
        )

        subtitulo.pack(pady=5)

        # Área dos botões
        frame_botoes = tk.Frame(self.root)
        frame_botoes.pack(pady=20)

        tk.Button(
            frame_botoes,
            text="Importar CSV",
            width=18,
            command=self.importar_csv
        ).grid(row=0, column=0, padx=5)

        tk.Button(
            frame_botoes,
            text="Analisar preços",
            width=18,
            command=self.analisar
        ).grid(row=0, column=1, padx=5)

        tk.Button(
            frame_botoes,
            text="Gerar gráficos",
            width=18,
            command=self.gerar_graficos
        ).grid(row=0, column=2, padx=5)

        tk.Button(
            frame_botoes,
            text="Exportar relatório",
            width=18,
            command=self.exportar
        ).grid(row=0, column=3, padx=5)

        # Painel de indicadores
        frame_indicadores = tk.Frame(self.root)
        frame_indicadores.pack(fill="x", padx=20, pady=10)

        # Cartão 1 - Medicamentos analisados
        card_total = tk.LabelFrame(
        frame_indicadores,
        text="Medicamentos analisados",
        padx=15,
        pady=10
    )

        card_total.pack(side="left", fill="both", expand=True, padx=5)

        self.total_label = tk.Label(
            card_total,
            text="0",
            font=("Arial", 20, "bold"),
            fg="#1F4E79"
)

        self.total_label.pack()

        # Cartão 2 - Menor preço
        card_preco = tk.LabelFrame(
        frame_indicadores,
        text="Menor preço encontrado",
        padx=15,
        pady=10
)

        card_preco.pack(side="left", fill="both", expand=True, padx=5)

        self.preco_label = tk.Label(
        card_preco,
        text="R$ 0,00",
        font=("Arial", 20, "bold"),
        fg="green"
        )

        self.preco_label.pack()

# Cartão 3 - Melhor farmácia
        card_farmacia = tk.LabelFrame(
        frame_indicadores,
        text="Farmácia com menor preço",
        padx=15,
        pady=10
)

        card_farmacia.pack(side="left", fill="both", expand=True, padx=5)

        self.farmacia_label = tk.Label(
        card_farmacia,
        text="-",
        font=("Arial", 16, "bold"),
        fg="#1F4E79"
    )

        self.farmacia_label.pack()

        # Área de pesquisa e filtros
        frame_filtros = tk.Frame(self.root)
        frame_filtros.pack(fill="x", padx=20, pady=10)

        tk.Label(
        frame_filtros,
        text="Medicamento:"
        ).pack(side="left", padx=5)

        entrada_busca = tk.Entry(
        frame_filtros,
        textvariable=self.busca_var,
        width=25
        )

        entrada_busca.pack(side="left", padx=5)

        entrada_busca.bind(
        "<KeyRelease>",
        lambda evento: self.pesquisar()
    )

        tk.Label(
         frame_filtros,
         text="Farmácia:"
        ).pack(side="left", padx=5)

        self.combo_farmacia = ttk.Combobox(
        frame_filtros,
        textvariable=self.farmacia_var,
        state="readonly",
        width=18
)

        self.combo_farmacia.pack(side="left", padx=5)

        self.combo_farmacia.bind(
        "<<ComboboxSelected>>",
     lambda evento: self.pesquisar()
    )

        tk.Button(
        frame_filtros,
        text="Limpar filtros",
        command=self.limpar_filtros
        ).pack(side="left", padx=5)

    

        # Tabela
        frame_tabela = tk.Frame(self.root)
        frame_tabela.pack(fill="both", expand=True, padx=20, pady=10)

        self.tabela = ttk.Treeview(
            frame_tabela,
            show="headings"
        )

        self.tabela.pack(
            fill="both",
            expand=True
        )

        # Barra de rolagem
        scrollbar = ttk.Scrollbar(
            frame_tabela,
            orient="vertical",
            command=self.tabela.yview
        )

        self.tabela.configure(
            yscrollcommand=scrollbar.set
        )

        scrollbar.pack(side="right", fill="y")

        # Status
        self.status = tk.Label(
            self.root,
            text="Aguardando importação de arquivo CSV...",
            font=("Arial", 10),
            fg="gray"
        )

        self.status.pack(pady=10)

    def mostrar_tabela(self, colunas, titulos, larguras, linhas):

        self.tabela.delete(*self.tabela.get_children())

        self.tabela["columns"] = colunas

        for coluna, titulo, largura in zip(
            colunas, titulos, larguras
        ):

            self.tabela.heading(
                coluna,
                text=titulo
            )

            self.tabela.column(
                coluna,
                width=largura,
                anchor="center"
            )

        for linha in linhas:
            self.tabela.insert(
                "",
                "end",
                values=linha
            )

    def pesquisar(self):

        if self.dados is None:
            return

        termo = self.busca_var.get().strip().lower()
        farmacia = self.farmacia_var.get()

        dados_filtrados = self.dados.copy()

    # Pesquisa pelo nome do medicamento.
        if termo:
            dados_filtrados = dados_filtrados[
            dados_filtrados["medicamento"]
            .str.contains(termo, case=False, na=False)
        ]

    # Filtro por farmácia.
        if farmacia and farmacia != "Todas":
            dados_filtrados = dados_filtrados[
            dados_filtrados["farmacia"] == farmacia
        ]

        colunas = [
        "medicamento",
        "concentracao",
        "apresentacao",
        "farmacia",
        "preco"
        ]

        linhas = [
            (
                linha["medicamento"],
                linha["concentracao"],
                linha["apresentacao"],
                linha["farmacia"],
                f"R$ {linha['preco']:.2f}"
            )
            for _, linha in dados_filtrados.iterrows()
        ]

        self.mostrar_tabela(
            colunas,
            [
                "Medicamento",
                "Concentração",
                "Apresentação",
                "Farmácia",
                "Preço"
            ],
            [180, 110, 170, 150, 110],
            linhas
    )

        self.status.config(
            text=f"Resultados encontrados: {len(dados_filtrados)}"
        )

    def limpar_filtros(self):
        self.busca_var.set("")
        self.farmacia_var.set("")

        self.pesquisar()


    def importar_csv(self):

        caminho = filedialog.askopenfilename(
            title="Selecione o arquivo CSV",
            filetypes=[
                ("Arquivos CSV", "*.csv"),
                ("Todos os arquivos", "*.*")
            ]
        )

        if not caminho:
            return

        self.dados = carregar_dados(caminho)
        self.resultado = None

        # Carrega as opções de farmácias.
        farmacias = sorted(
            self.dados["farmacia"].dropna().unique().tolist()
        )

        self.combo_farmacia["values"] = ["Todas"] + farmacias

        self.farmacia_var.set("Todas")
        self.busca_var.set("")

        self.pesquisar()

        if self.dados is None:

            messagebox.showerror(
                "Erro",
                "Não foi possível carregar o arquivo CSV."
            )

            return

        colunas = [
            "medicamento",
            "concentracao",
            "apresentacao",
            "farmacia",
            "preco"
        ]

        linhas = [
            (
                linha["medicamento"],
                linha["concentracao"],
                linha["apresentacao"],
                linha["farmacia"],
                f"R$ {linha['preco']:.2f}"
            )
            for _, linha in self.dados.iterrows()
        ]

        self.mostrar_tabela(
            colunas,
            [
                "Medicamento",
                "Concentração",
                "Apresentação",
                "Farmácia",
                "Preço"
            ],
            [180, 110, 170, 150, 110],
            linhas
        )

        self.status.config(
            text=f"Arquivo carregado: {self.dados.shape[0]} registros."
        )

        messagebox.showinfo(
            "Sucesso",
            "Arquivo CSV importado com sucesso!"
        )

    def analisar(self):

        if self.dados is None:

            messagebox.showwarning(
                "Atenção",
                "Importe um arquivo CSV primeiro."
            )

            return

        self.resultado = analisar_precos(self.dados)
        # Atualiza os indicadores do dashboard.

        self.total_label.config(
        text=str(len(self.resultado))
        )

        # Localiza o medicamento com o menor preço geral.
        indice = self.resultado["menor_preco"].idxmin()

        melhor_oferta = self.resultado.loc[indice]

        self.preco_label.config(
        text=f"R$ {melhor_oferta['menor_preco']:.2f}"
)

        self.farmacia_label.config(
        text=melhor_oferta["melhor_farmacia"]
)

        colunas = [
            "medicamento",
            "concentracao",
            "menor_preco",
            "melhor_farmacia",
            "maior_preco",
            "preco_medio"
        ]

        linhas = [
            (
                linha["medicamento"],
                linha["concentracao"],
                f"R$ {linha['menor_preco']:.2f}",
                linha["melhor_farmacia"],
                f"R$ {linha['maior_preco']:.2f}",
                f"R$ {linha['preco_medio']:.2f}"
            )
            for _, linha in self.resultado.iterrows()
        ]

        self.mostrar_tabela(
            colunas,
            [
                "Medicamento",
                "Concentração",
                "Menor preço",
                "Melhor farmácia",
                "Maior preço",
                "Preço médio"
            ],
            [170, 110, 110, 170, 110, 110],
            linhas
        )

        self.status.config(
            text=f"Análise concluída: {len(self.resultado)} medicamentos."
        )

    def gerar_graficos(self):

        if self.dados is None:

            messagebox.showwarning(
                "Atenção",
                "Importe um arquivo CSV primeiro."
            )

            return

        try:

            gerar_grafico(self.dados)

            messagebox.showinfo(
                "Sucesso",
                "Gráficos gerados e salvos na pasta reports!"
            )

        except Exception as erro:

            messagebox.showerror(
                "Erro",
                f"Não foi possível gerar os gráficos:\n{erro}"
            )

    def exportar(self):

        if self.resultado is None:

            messagebox.showwarning(
                "Atenção",
                "Faça a análise dos preços primeiro."
            )

            return

        try:

            exportar_relatorio(self.resultado)

            messagebox.showinfo(
                "Sucesso",
                "Relatório exportado para a pasta reports!"
            )

        except Exception as erro:

            messagebox.showerror(
                "Erro",
                f"Falha ao exportar relatório:\n{erro}"
            )


if __name__ == "__main__":

    janela = tk.Tk()

    app = AnaliseFarmaciaApp(janela)

    janela.mainloop()