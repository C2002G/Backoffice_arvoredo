"""
Tela de Sangria / Caixa Diario
"""

from datetime import datetime
import flet as ft
from database import (
    garantir_sangria_dia,
    listar_movimentos_sangria,
    listar_resumo_sangria_periodo,
    obter_sangria_dia,
    registrar_movimento_sangria,
)
from ui.componentes import COR_PRIMARIA


def criar_tela_sangria(page):
    """Tela para controle de sangria e resultado diario"""

    data_ref = ft.TextField(label="Data (DD/MM/YYYY)", width=170)
    valor_mov = ft.TextField(label="Valor da Sangria", width=170, keyboard_type="number")
    obs_mov = ft.TextField(label="Observacao", width=280)
    msg_status = ft.Text("", size=12)

    inicio_periodo = ft.TextField(label="Inicio (DD/MM/YYYY)", width=170)
    fim_periodo = ft.TextField(label="Fim (DD/MM/YYYY)", width=170)
    resumo_periodo_txt = ft.Text("", size=12, color=ft.Colors.GREY_800)

    saldo_inicial_txt = ft.Text("Saldo Inicial: R$ 0,00", weight="bold")
    total_vendas_txt = ft.Text("Total Vendas: R$ 0,00", weight="bold")
    total_sangria_txt = ft.Text("Total Sangria: R$ 0,00", weight="bold")
    saldo_final_txt = ft.Text("Saldo Final: R$ 0,00", weight="bold", color=COR_PRIMARIA)

    movimentos_list = ft.ListView(spacing=8, expand=True)

    hoje = datetime.now().strftime("%d/%m/%Y")
    data_ref.value = hoje
    inicio_periodo.value = hoje
    fim_periodo.value = hoje

    def carregar_dia(e=None):
        data = (data_ref.value or "").strip()
        if not data:
            return
        garantir_sangria_dia(data)
        dia = obter_sangria_dia(data)
        if not dia:
            return

        saldo_inicial_txt.value = f"Saldo Inicial: R$ {float(dia['saldo_inicial'] or 0):.2f}"
        total_vendas_txt.value = f"Total Vendas: R$ {float(dia['total_vendas'] or 0):.2f}"
        total_sangria_txt.value = f"Total Sangria: R$ {float(dia['total_sangria'] or 0):.2f}"
        saldo_final_txt.value = f"Saldo Final: R$ {float(dia['saldo_final'] or 0):.2f}"

        movimentos_list.controls.clear()
        for mov in listar_movimentos_sangria(data):
            movimentos_list.controls.append(
                ft.Container(
                    content=ft.Column(
                        [
                            ft.Text(
                                f"{mov['tipo'].upper()} | R$ {float(mov['valor'] or 0):.2f}",
                                weight="bold",
                            ),
                            ft.Text(
                                f"Data/Hora: {mov['data_hora'] or '-'}",
                                size=10,
                                color=ft.Colors.GREY_700,
                            ),
                            ft.Text(
                                f"Obs: {mov['observacao'] or '-'}",
                                size=10,
                                color=ft.Colors.GREY_700,
                            ),
                        ],
                        spacing=2,
                    ),
                    padding=8,
                    border=ft.border.all(1, ft.Colors.GREY_300),
                    border_radius=6,
                    bgcolor=ft.Colors.WHITE,
                )
            )

        page.update()

    def registrar_sangria(e):
        data = (data_ref.value or "").strip()
        if not data:
            msg_status.value = "Informe a data da sangria."
            msg_status.color = ft.Colors.RED
            page.update()
            return

        try:
            valor = float((valor_mov.value or "0").replace(",", "."))
        except ValueError:
            msg_status.value = "Valor invalido."
            msg_status.color = ft.Colors.RED
            page.update()
            return

        sucesso, msg = registrar_movimento_sangria(
            data, valor, "retirada", (obs_mov.value or "").strip()
        )
        msg_status.value = msg
        msg_status.color = ft.Colors.GREEN if sucesso else ft.Colors.RED
        if sucesso:
            valor_mov.value = ""
            obs_mov.value = ""
            carregar_dia()
        page.update()

    def calcular_periodo(e):
        inicio = (inicio_periodo.value or "").strip()
        fim = (fim_periodo.value or "").strip()
        if not inicio or not fim:
            resumo_periodo_txt.value = "Preencha inicio e fim do periodo."
            resumo_periodo_txt.color = ft.Colors.RED
            page.update()
            return

        resumo = listar_resumo_sangria_periodo(inicio, fim)
        vendas = float(resumo["vendas_periodo"] or 0)
        sangria = float(resumo["sangria_periodo"] or 0)
        resultado = float(resumo["resultado_periodo"] or 0)
        resumo_periodo_txt.value = (
            f"Periodo: Vendas R$ {vendas:.2f} | Sangria R$ {sangria:.2f} | Resultado R$ {resultado:.2f}"
        )
        resumo_periodo_txt.color = COR_PRIMARIA
        page.update()

    carregar_dia()

    return ft.Column(
        [
            ft.Row(
                [
                    ft.Text("Sangria / Caixa Diario", size=22, weight="bold", color=COR_PRIMARIA),
                    ft.ElevatedButton(
                        "Refresh",
                        on_click=carregar_dia,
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
                            ft.Row([data_ref], wrap=True),
                            saldo_inicial_txt,
                            total_vendas_txt,
                            total_sangria_txt,
                            saldo_final_txt,
                            ft.Divider(),
                            ft.Text("Registrar Sangria", size=16, weight="bold"),
                            ft.Row([valor_mov, obs_mov], wrap=True),
                            ft.ElevatedButton(
                                "Registrar Retirada",
                                on_click=registrar_sangria,
                                color=ft.Colors.WHITE,
                                bgcolor=ft.Colors.RED,
                            ),
                            msg_status,
                        ],
                        spacing=8,
                    ),
                )
            ),
            ft.Divider(),
            ft.Text("Movimentos do Dia", size=16, weight="bold", color=COR_PRIMARIA),
            ft.Container(content=movimentos_list, height=220, expand=True),
            ft.Divider(),
            ft.Text("Resumo por Periodo", size=16, weight="bold", color=COR_PRIMARIA),
            ft.Row([inicio_periodo, fim_periodo], wrap=True),
            ft.ElevatedButton(
                "Calcular Periodo",
                on_click=calcular_periodo,
                color=ft.Colors.WHITE,
                bgcolor=COR_PRIMARIA,
                width=220,
            ),
            resumo_periodo_txt,
        ],
        spacing=12,
        expand=True,
        scroll="auto",
    )
