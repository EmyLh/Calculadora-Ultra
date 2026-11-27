import math
import flet as ft

def main(page: ft.Page):
    page.title = "Calculadora Ultra"
    page.theme_mode = ft.ThemeMode.DARK
    page.bgcolor = "#121212"
    page.padding = 16
    page.vertical_alignment = ft.MainAxisAlignment.END

    estado = {"historico": [], "memoria": 0.0, "primeiro_numero": None, "operacao": None, "limpar_proximo": False}

    txt_memoria = ft.Text(value="Memória Salva: 0.0", size=14, color=ft.Colors.GREY_400, weight=ft.FontWeight.BOLD)
    visor = ft.Text(value="0", size=42, weight=ft.FontWeight.BOLD, color=ft.Colors.WHITE, text_align=ft.TextAlign.RIGHT, max_lines=1)

    def atualizar_visor(valor):
        visor.value = str(valor)
        page.update()

    def atualizar_label_memoria():
        txt_memoria.value = f"Memória Salva: {estado['memoria']}"
        page.update()

    def clicar_numero(e):
        num = e.control.data
        atual = visor.value
        if atual in ["0", "0.0", "Erro!"] or estado["limpar_proximo"]:
            visor.value = "0." if num == "." else str(num)
            estado["limpar_proximo"] = False
        else:
            if num == "." and "." in atual:
                return
            visor.value = atual + str(num)
        page.update()

    def limpar_tudo(e):
        estado["primeiro_numero"] = estado["operacao"] = None
        estado["limpar_proximo"] = False
        atualizar_visor("0")

    def puxar_memoria(e):
        estado["limpar_proximo"] = False
        atualizar_visor(estado["memoria"])

    def limpar_memoria(e):
        estado["memoria"] = 0.0
        atualizar_label_memoria()

    def escolher_operacao(e):
        try:
            estado["primeiro_numero"] = float(visor.value)
            estado["operacao"] = e.control.data
            estado["limpar_proximo"] = True
        except ValueError:
            atualizar_visor("Erro!")

    def calcular_resultado(e):
        if estado["primeiro_numero"] is None or estado["operacao"] is None:
            return
        try:
            n1, n2, op = estado["primeiro_numero"], float(visor.value), estado["operacao"]
            if op == "+": res = n1 + n2
            elif op == "-": res = n1 - n2
            elif op == "*": res = n1 * n2
            elif op == "/":
                if n2 == 0:
                    atualizar_visor("Erro!")
                    estado["primeiro_numero"] = estado["operacao"] = None
                    return
                res = n1 / n2
            elif op == "^": res = n1 ** n2

            res_fmt = int(res) if float(res).is_integer() else round(res, 6)
            estado["historico"].append(f"{n1} {op} {n2} = {res_fmt}")
            estado["memoria"] = res_fmt
            estado["primeiro_numero"] = estado["operacao"] = None
            estado["limpar_proximo"] = True
            atualizar_label_memoria()
            atualizar_visor(res_fmt)
        except Exception:
            atualizar_visor("Erro!")
            estado["primeiro_numero"] = estado["operacao"] = None

    def operacao_unica(e):
        tipo = e.control.data
        try:
            num = float(visor.value)
            if tipo == "raiz":
                if num < 0:
                    atualizar_visor("Erro!")
                    return
                res = math.sqrt(num)
                res_fmt = int(res) if float(res).is_integer() else round(res, 6)
                linha = f"Raiz de {num} = {res_fmt}"
            elif tipo == "fatorial":
                if num < 0 or not float(num).is_integer() or num > 100:
                    atualizar_visor("Erro!")
                    return
                res_fmt = math.factorial(int(num))
                linha = f"{int(num)}! = {res_fmt}"

            estado["historico"].append(linha)
            estado["memoria"] = res_fmt
            estado["primeiro_numero"] = estado["operacao"] = None
            estado["limpar_proximo"] = True
            atualizar_label_memoria()
            atualizar_visor(res_fmt)
        except Exception:
            atualizar_visor("Erro!")

    def abrir_historico(e):
        itens = [ft.Text("Nenhuma conta feita ainda.", size=16)] if not estado["historico"] else [ft.Text(c, size=16) for c in reversed(estado["historico"])]
        bs_hist = ft.BottomSheet(ft.Container(padding=20, content=ft.Column(controls=[ft.Text("Histórico de Contas", size=20, weight=ft.FontWeight.BOLD), ft.Divider(), ft.Column(controls=itens, scroll=ft.ScrollMode.AUTO, height=250)], tight=True)))
        page.overlay.append(bs_hist)
        bs_hist.open = True
        page.update()

    def abrir_conversor(e):
        campo_valor = ft.TextField(label="Valor para converter", value=visor.value if visor.value != "Erro!" else "0", keyboard_type=ft.KeyboardType.NUMBER)
        dropdown_tipo = ft.Dropdown(label="Tipo de Conversão", value="Celsius -> Fahrenheit", options=[ft.dropdown.Option("Celsius -> Fahrenheit"), ft.dropdown.Option("Metros -> Centímetros"), ft.dropdown.Option("Reais -> Dólares (R$ 5,00)")])
        txt_resultado_conv = ft.Text("Resultado: -", size=18, weight=ft.FontWeight.BOLD)

        def converter_agora(ev):
            try:
                val = float(campo_valor.value.replace(",", "."))
                tipo = dropdown_tipo.value
                if tipo == "Celsius -> Fahrenheit":
                    res, linha = (val * 9 / 5) + 32, f"{val}°C = {(val * 9 / 5) + 32:.2f}°F"
                elif tipo == "Metros -> Centímetros":
                    res, linha = val * 100, f"{val}m = {val * 100:.2f}cm"
                else:
                    res, linha = val / 5.00, f"R$ {val:.2f} = US$ {val / 5.00:.2f}"
                res_fmt = int(res) if float(res).is_integer() else round(res, 2)
                txt_resultado_conv.value = linha
                estado["historico"].append(linha)
                estado["memoria"] = res_fmt
                atualizar_label_memoria()
                atualizar_visor(res_fmt)
            except ValueError:
                txt_resultado_conv.value = "Digite um número válido!"
                page.update()

        bs_conv = ft.BottomSheet(ft.Container(padding=20, content=ft.Column(controls=[ft.Text("Conversor de Unidades", size=20, weight=ft.FontWeight.BOLD), campo_valor, dropdown_tipo, ft.Button("Converter", on_click=converter_agora, width=300), txt_resultado_conv], tight=True, spacing=12)))
        page.overlay.append(bs_conv)
        bs_conv.open = True
        page.update()

    def criar_botao(texto, acao, cor="#2B2B2B", dado=None, tam_texto=18):
        return ft.Button(content=ft.Text(texto, size=tam_texto, weight=ft.FontWeight.BOLD, text_align=ft.TextAlign.CENTER), data=dado, on_click=acao, expand=True, height=64, style=ft.ButtonStyle(bgcolor=cor, color=ft.Colors.WHITE, shape=ft.RoundedRectangleBorder(radius=12), padding=4))

    cor_extra, cor_op, cor_num = "#4A4A4A", "#1F6AA5", "#2B2B2B"
    grade = ft.Column(spacing=8, controls=[
        ft.Row([criar_botao("Histórico", abrir_historico, cor_extra, tam_texto=13), criar_botao("Conversor", abrir_conversor, cor_extra, tam_texto=13), criar_botao("Puxar\nMemória", puxar_memoria, cor_extra, tam_texto=12), criar_botao("Limpar\nMemória", limpar_memoria, cor_extra, tam_texto=12)], spacing=8),
        ft.Row([criar_botao("Limpar\nTela (C)", limpar_tudo, "#C9302C", tam_texto=12), criar_botao("Raiz (√)", operacao_unica, cor_op, dado="raiz", tam_texto=13), criar_botao("Fatorial (!)", operacao_unica, cor_op, dado="fatorial", tam_texto=13), criar_botao("Potência (^)", escolher_operacao, cor_op, dado="^", tam_texto=12)], spacing=8),
        ft.Row([criar_botao("7", clicar_numero, cor_num, dado="7"), criar_botao("8", clicar_numero, cor_num, dado="8"), criar_botao("9", clicar_numero, cor_num, dado="9"), criar_botao("÷", escolher_operacao, cor_op, dado="/", tam_texto=22)], spacing=8),
        ft.Row([criar_botao("4", clicar_numero, cor_num, dado="4"), criar_botao("5", clicar_numero, cor_num, dado="5"), criar_botao("6", clicar_numero, cor_num, dado="6"), criar_botao("×", escolher_operacao, cor_op, dado="*", tam_texto=22)], spacing=8),
        ft.Row([criar_botao("1", clicar_numero, cor_num, dado="1"), criar_botao("2", clicar_numero, cor_num, dado="2"), criar_botao("3", clicar_numero, cor_num, dado="3"), criar_botao("-", escolher_operacao, cor_op, dado="-", tam_texto=24)], spacing=8),
        ft.Row([criar_botao("0", clicar_numero, cor_num, dado="0"), criar_botao(".", clicar_numero, cor_num, dado=".", tam_texto=22), criar_botao("=", calcular_resultado, "#218838", tam_texto=24), criar_botao("+", escolher_operacao, cor_op, dado="+", tam_texto=22)], spacing=8),
    ])

    page.add(
        ft.Container(alignment=ft.Alignment.CENTER_RIGHT, padding=ft.Padding.only(bottom=4), content=txt_memoria),
        ft.Container(bgcolor="#1E1E1E", border_radius=12, padding=16, margin=ft.Margin.only(bottom=12), alignment=ft.Alignment.CENTER_RIGHT, content=visor),
        grade,
    )

ft.run(main)
