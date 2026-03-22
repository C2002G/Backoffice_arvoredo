"""
Tela de Edicao de Produtos com Tabela
"""

import datetime as dt
import flet as ft
from database import get_connection, listar_produtos, listar_marcas_produto
from ui.componentes import COR_PRIMARIA


def criar_tela_editar(page, mudar_tela_fn=None):
    """Tela para editar produtos com tabela ordenavel e filtros"""

    sort_column_index = None
    sort_ascending = True
    selecionados_marca_id = set()
    todos_dados = []

    filtro_nome = ft.TextField(label="Filtrar Nome", width=220)
    filtro_marca = ft.TextField(label="Filtrar Marca", width=220)
    filtro_categoria = ft.TextField(label="Filtrar Categoria", width=220)

    tabela_container = ft.Column([], expand=True)

    def parse_data(valor, com_hora=False):
        if not valor or valor == "N/A":
            return dt.datetime.min

        formatos = ["%d/%m/%Y %H:%M", "%d/%m/%Y"] if com_hora else ["%d/%m/%Y"]
        for formato in formatos:
            try:
                return dt.datetime.strptime(str(valor), formato)
            except ValueError:
                continue
        return dt.datetime.min

    def get_dados_tabela():
        dados = []
        produtos = listar_produtos()
        for prod in produtos:
            marcas = listar_marcas_produto(prod["id"])
            for marca in marcas:
                dados.append(
                    {
                        "produto_id": prod["id"],
                        "marca_id": marca["id"],
                        "nome": prod["nome"],
                        "marca": marca["marca"],
                        "valor": float(marca["preco_unitario"] or 0),
                        "categoria": prod["categoria"],
                        "estoque": int(marca["quantidade"] or 0),
                        "valor_estoque": float(marca["preco_unitario"] or 0)
                        * int(marca["quantidade"] or 0),
                        "validade": marca["data_validade"] or "N/A",
                        "data_registro": marca["data_cadastro"] or "N/A",
                    }
                )
        return dados

    def filtrar_dados(dados):
        nome = (filtro_nome.value or "").strip().lower()
        marca = (filtro_marca.value or "").strip().lower()
        categoria = (filtro_categoria.value or "").strip().lower()

        filtrados = []
        for item in dados:
            if nome and nome not in str(item["nome"]).lower():
                continue
            if marca and marca not in str(item["marca"]).lower():
                continue
            if categoria and categoria not in str(item["categoria"]).lower():
                continue
            filtrados.append(item)
        return filtrados

    def ordenar_dados(dados):
        if sort_column_index is None:
            return dados

        colunas = [
            "nome",
            "marca",
            "valor",
            "valor_estoque",
            "categoria",
            "estoque",
            "validade",
            "data_registro",
        ]
        if sort_column_index >= len(colunas):
            return dados

        chave = colunas[sort_column_index]
        if chave in ("nome", "marca", "categoria"):
            return sorted(
                dados,
                key=lambda x: str(x[chave] or "").lower(),
                reverse=not sort_ascending,
            )
        if chave in ("valor", "estoque", "valor_estoque"):
            return sorted(dados, key=lambda x: x[chave], reverse=not sort_ascending)
        if chave == "validade":
            return sorted(
                dados,
                key=lambda x: parse_data(x[chave], com_hora=False),
                reverse=not sort_ascending,
            )
        return sorted(
            dados,
            key=lambda x: parse_data(x[chave], com_hora=True),
            reverse=not sort_ascending,
        )

    def abrir_produto_completo(produto_id):
        from ui.telas.editar_produto import criar_tela_editar_produto

        conteudo = page.data.get("conteudo")
        if conteudo:
            conteudo.controls.clear()
            conteudo.controls.append(
                criar_tela_editar_produto(
                    page, produto_id=produto_id, mudar_tela_fn=mudar_tela_fn
                )
            )
            page.update()

    def criar_tabela_ui():
        nonlocal todos_dados
        base = get_dados_tabela()
        filtrados = filtrar_dados(base)
        ordenados = ordenar_dados(filtrados)
        todos_dados = ordenados

        colunas = [
            ft.DataColumn(ft.Text("Nome", weight="bold", size=11), on_sort=handle_sort),
            ft.DataColumn(
                ft.Text("Marca", weight="bold", size=11), on_sort=handle_sort
            ),
            ft.DataColumn(
                ft.Text("Valor", weight="bold", size=11),
                numeric=True,
                on_sort=handle_sort,
            ),
            ft.DataColumn(
                ft.Text("Valor em Estoque", weight="bold", size=11),
                numeric=True,
                on_sort=handle_sort,
            ),
            ft.DataColumn(
                ft.Text("Categoria", weight="bold", size=11), on_sort=handle_sort
            ),
            ft.DataColumn(
                ft.Text("Estoque", weight="bold", size=11),
                numeric=True,
                on_sort=handle_sort,
            ),
            ft.DataColumn(
                ft.Text("Validade", weight="bold", size=11), on_sort=handle_sort
            ),
            ft.DataColumn(
                ft.Text("Data Registro", weight="bold", size=11), on_sort=handle_sort
            ),
        ]

        linhas = []
        for item in todos_dados:
            marca_id = item["marca_id"]
            produto_id = item["produto_id"]

            def on_row_select(e, mid=marca_id):
                selecionado = bool(getattr(e.control, "selected", False))
                if selecionado:
                    selecionados_marca_id.add(mid)
                else:
                    selecionados_marca_id.discard(mid)
                page.update()

            linhas.append(
                ft.DataRow(
                    selected=marca_id in selecionados_marca_id,
                    on_select_change=on_row_select,
                    cells=[
                        ft.DataCell(
                            ft.TextButton(
                                item["nome"],
                                on_click=lambda e, pid=produto_id: abrir_produto_completo(
                                    pid
                                ),
                            )
                        ),
                        ft.DataCell(ft.Text(item["marca"], size=11)),
                        ft.DataCell(ft.Text(f"R$ {item['valor']:.2f}", size=11)),
                        ft.DataCell(
                            ft.Text(f"R$ {item['valor_estoque']:.2f}", size=11)
                        ),
                        ft.DataCell(ft.Text(item["categoria"], size=11)),
                        ft.DataCell(ft.Text(str(item["estoque"]), size=11)),
                        ft.DataCell(ft.Text(item["validade"], size=11)),
                        ft.DataCell(ft.Text(item["data_registro"], size=11)),
                    ],
                )
            )

        tabela_container.controls = [
            ft.DataTable(
                columns=colunas,
                rows=linhas,
                border=ft.border.all(1, ft.Colors.GREY_300),
                border_radius=8,
                show_checkbox_column=True,
                data_row_color={
                    ft.ControlState.SELECTED: ft.Colors.GREEN_50,
                },
                heading_row_color=COR_PRIMARIA,
                heading_row_height=50,
                data_row_max_height=40,
                width=1200,
                sort_column_index=sort_column_index,
                sort_ascending=sort_ascending,
            )
        ]
        page.update()

    def handle_sort(e: ft.DataColumnSortEvent):
        nonlocal sort_column_index, sort_ascending
        if sort_column_index == e.column_index:
            sort_ascending = not sort_ascending
        else:
            sort_column_index = e.column_index
            sort_ascending = True
        criar_tabela_ui()

    def atualizar_tabela(e=None):
        criar_tabela_ui()

    def limpar_filtros(e):
        filtro_nome.value = ""
        filtro_marca.value = ""
        filtro_categoria.value = ""
        criar_tabela_ui()

    def deletar_selecionadas(e):
        if not selecionados_marca_id:
            page.snack_bar = ft.SnackBar(ft.Text("Selecione ao menos um item."))
            page.snack_bar.open = True
            page.update()
            return

        def confirmar_exclusao(ev):
            try:
                conn = get_connection()
                cursor = conn.cursor()
                for marca_id in list(selecionados_marca_id):
                    cursor.execute(
                        "DELETE FROM historico_movimentacao WHERE produto_marca_id = ?",
                        (marca_id,),
                    )
                    cursor.execute("DELETE FROM produto_marcas WHERE id = ?", (marca_id,))
                conn.commit()
                conn.close()

                total = len(selecionados_marca_id)
                selecionados_marca_id.clear()
                dlg.open = False
                page.snack_bar = ft.SnackBar(ft.Text(f"{total} item(ns) deletado(s)."))
                page.snack_bar.open = True
                criar_tabela_ui()
            except Exception as ex:
                page.snack_bar = ft.SnackBar(
                    ft.Text(f"Erro ao excluir selecionados: {str(ex)}")
                )
                page.snack_bar.open = True
                page.update()

        dlg = ft.AlertDialog(
            title=ft.Text("Confirmar exclusao"),
            content=ft.Text("Tem certeza que deseja excluir os itens selecionados?"),
            actions=[
                ft.TextButton(
                    "Cancelar",
                    on_click=lambda ev: (setattr(dlg, "open", False), page.update()),
                ),
                ft.TextButton(
                    "Excluir",
                    style=ft.ButtonStyle(color=ft.Colors.RED),
                    on_click=confirmar_exclusao,
                ),
            ],
        )
        page.dialog = dlg
        dlg.open = True
        page.update()

    filtro_nome.on_change = atualizar_tabela
    filtro_marca.on_change = atualizar_tabela
    filtro_categoria.on_change = atualizar_tabela

    criar_tabela_ui()

    tela = ft.Column(
        [
            ft.Text("Editar Produtos", size=22, weight="bold", color=COR_PRIMARIA),
            ft.Divider(),
            ft.Row(
                [
                    filtro_nome,
                    filtro_marca,
                    filtro_categoria,
                    ft.ElevatedButton(
                        "Refresh",
                        on_click=atualizar_tabela,
                        color=ft.Colors.WHITE,
                        bgcolor=COR_PRIMARIA,
                    ),
                    ft.OutlinedButton("Limpar Filtros", on_click=limpar_filtros),
                ],
                wrap=True,
                spacing=10,
            ),
            ft.Text(
                "Clique no titulo da coluna para ordenar. Clique no nome para abrir os detalhes completos.",
                size=10,
                color=ft.Colors.GREY_700,
            ),
            ft.Row(
                [
                    ft.ElevatedButton(
                        "Deletar Selecionadas",
                        on_click=deletar_selecionadas,
                        color=ft.Colors.WHITE,
                        bgcolor=ft.Colors.RED,
                    ),
                ],
                spacing=10,
            ),
            ft.Divider(),
            ft.Container(content=tabela_container, expand=True),
        ],
        spacing=15,
        expand=True,
    )

    return tela
