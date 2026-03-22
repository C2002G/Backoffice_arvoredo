"""
Tela de Registro de Vendas
"""

import flet as ft
from database import atualizar_status_pedido, listar_vendas
from ui.componentes import COR_PRIMARIA


def criar_tela_vendas(page):
    """Tela para visualizar historico de vendas"""

    vendas_lista = ft.ListView(spacing=10, expand=True)

    def atualizar_vendas(e=None):
        vendas_lista.controls.clear()
        vendas = listar_vendas()

        if not vendas:
            vendas_lista.controls.append(
                ft.Text("Nenhuma venda registrada.", color=ft.Colors.GREY_700)
            )
        else:
            for venda in vendas:
                status_dd = ft.Dropdown(
                    width=140,
                    value=venda["status"] or "consumindo",
                    options=[
                        ft.dropdown.Option("consumindo"),
                        ft.dropdown.Option("pago"),
                        ft.dropdown.Option("fiado"),
                    ],
                )

                def salvar_status(e, pid=venda["pedido_id"], dd=status_dd):
                    sucesso, msg = atualizar_status_pedido(int(pid), dd.value or "consumindo")
                    page.snack_bar = ft.SnackBar(ft.Text(msg))
                    page.snack_bar.open = True
                    if sucesso:
                        atualizar_vendas()
                    else:
                        page.update()

                vendas_lista.controls.append(
                    ft.Container(
                        content=ft.Column(
                            [
                                ft.Text(venda["item_nome"], weight="bold"),
                                ft.Text(
                                    f"Cliente: {venda['cliente']}",
                                    size=11,
                                    color=ft.Colors.GREY_700,
                                ),
                                ft.Text(
                                    f"Data: {venda['data_hora']} | Qtd: {venda['quantidade']} | Status: {venda['status']}",
                                    size=10,
                                    color=ft.Colors.GREY_700,
                                ),
                                ft.Text(
                                    f"Subtotal: R$ {float(venda['subtotal'] or 0):.2f}",
                                    weight="bold",
                                    color=COR_PRIMARIA,
                                ),
                                ft.Row(
                                    [
                                        status_dd,
                                        ft.ElevatedButton(
                                            "Salvar Status",
                                            on_click=salvar_status,
                                            color=ft.Colors.WHITE,
                                            bgcolor=COR_PRIMARIA,
                                        ),
                                    ],
                                    wrap=True,
                                ),
                            ],
                            spacing=3,
                            expand=True,
                        ),
                        border=ft.border.all(1, ft.Colors.GREY_300),
                        border_radius=8,
                        padding=10,
                        bgcolor=ft.Colors.WHITE,
                    )
                )
        page.update()

    atualizar_vendas()

    tela = ft.Column(
        [
            ft.Row(
                [
                    ft.Text("Registro de Vendas", size=22, weight="bold", color=COR_PRIMARIA),
                    ft.ElevatedButton(
                        "Refresh",
                        on_click=atualizar_vendas,
                        color=ft.Colors.WHITE,
                        bgcolor=COR_PRIMARIA,
                    ),
                ],
                alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
            ),
            ft.Divider(),
            ft.Text("Historico de Vendas", size=18, weight="bold", color=COR_PRIMARIA),
            ft.Container(content=vendas_lista, expand=True, height=400),
        ],
        spacing=15,
        expand=True,
        scroll="auto",
    )

    return tela
