"""
Tela de Cadastro de Itens da Cozinha
"""

import flet as ft
from database import inserir_item_cozinha, listar_itens_cozinha
from ui.componentes import COR_PRIMARIA


def criar_tela_cozinha(page):
    """Tela para cadastrar itens disponiveis na cozinha"""

    nome_lanche = ft.TextField(label="Nome (ex: Pastel calabresa)", width=350)
    valor_lanche = ft.TextField(label="Valor", width=180, keyboard_type="number")
    msg_status = ft.Text("", size=12)
    itens_lista = ft.ListView(spacing=10, expand=True)

    def atualizar_lista(e=None):
        itens_lista.controls.clear()
        itens = listar_itens_cozinha()
        if not itens:
            itens_lista.controls.append(
                ft.Text("Nenhum item cadastrado na cozinha.", color=ft.Colors.GREY_700)
            )
        else:
            for item in itens:
                itens_lista.controls.append(
                    ft.Container(
                        content=ft.Column(
                            [
                                ft.Text(item["nome"], weight="bold"),
                                ft.Text(
                                    f"Valor: R$ {float(item['preco'] or 0):.2f}",
                                    color=COR_PRIMARIA,
                                    weight="bold",
                                ),
                                ft.Text(
                                    f"Cadastro: {item['data_cadastro'] or '-'}",
                                    size=10,
                                    color=ft.Colors.GREY_700,
                                ),
                            ],
                            spacing=3,
                        ),
                        padding=10,
                        bgcolor=ft.Colors.WHITE,
                        border=ft.border.all(1, ft.Colors.GREY_300),
                        border_radius=8,
                    )
                )
        page.update()

    def cadastrar_lanche(e):
        if not nome_lanche.value.strip() or not valor_lanche.value.strip():
            msg_status.value = "Preencha nome e valor."
            msg_status.color = ft.Colors.RED
            page.update()
            return

        try:
            preco = float(valor_lanche.value.replace(",", "."))
        except ValueError:
            msg_status.value = "Valor invalido."
            msg_status.color = ft.Colors.RED
            page.update()
            return

        sucesso, msg, _ = inserir_item_cozinha(nome_lanche.value.strip(), preco)
        msg_status.value = msg if sucesso else f"Erro: {msg}"
        msg_status.color = ft.Colors.GREEN if sucesso else ft.Colors.RED

        if sucesso:
            nome_lanche.value = ""
            valor_lanche.value = ""
            atualizar_lista()
        page.update()

    atualizar_lista()

    return ft.Column(
        [
            ft.Row(
                [
                    ft.Text("Cozinha", size=22, weight="bold", color=COR_PRIMARIA),
                    ft.ElevatedButton(
                        "Refresh",
                        on_click=atualizar_lista,
                        color=ft.Colors.WHITE,
                        bgcolor=COR_PRIMARIA,
                    ),
                ],
                alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
            ),
            ft.Divider(),
            ft.Card(
                content=ft.Container(
                    padding=20,
                    content=ft.Column(
                        [
                            ft.Text("Cadastrar Novo Lanche", size=18, weight="bold"),
                            ft.Row([nome_lanche, valor_lanche], wrap=True),
                            ft.ElevatedButton(
                                "Cadastrar",
                                on_click=cadastrar_lanche,
                                color=ft.Colors.WHITE,
                                bgcolor=COR_PRIMARIA,
                                width=220,
                            ),
                            msg_status,
                        ],
                        spacing=10,
                    ),
                )
            ),
            ft.Divider(),
            ft.Text("Itens Cadastrados na Cozinha", size=16, weight="bold", color=COR_PRIMARIA),
            ft.Container(content=itens_lista, expand=True),
        ],
        spacing=15,
        expand=True,
        scroll="auto",
    )
