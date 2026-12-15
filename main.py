import csv
import os
from datetime import datetime

clientes = []
servicos = []
veiculos = []

CATALOGO_SERVICOS = {
    1: {"descricao": "Troca de óleo", "valor": 180.00},
    2: {"descricao": "Alinhamento", "valor": 100.00},
    3: {"descricao": "Balanceamento", "valor": 80.00},
    4: {"descricao": "Revisão completa", "valor": 450.00},
    5: {"descricao": "Troca de pastilhas de freio", "valor": 250.00},
    6: {"descricao": "Diagnóstico eletrônico", "valor": 120.00},
}


def normalizar_placa(placa: str) -> str:
    return placa.strip().upper()


def validar_placa(placa: str) -> bool:
    """Garante exatamente 7 caracteres, apenas letras e números (sem símbolos)."""
    return len(placa) == 7 and placa.isalnum() and placa.isascii()


def buscar_veiculo_por_placa(veiculos: list[dict], placa: str) -> dict | None:
    placa_alvo = normalizar_placa(placa)
    for veiculo in veiculos:
        if normalizar_placa(veiculo.get("placa", "")) == placa_alvo:
            return veiculo
    return None


def gerar_proximo_codigo_servico(servicos: list[dict]) -> int:
    if not servicos:
        return 1
    maior_codigo = max(servico.get("codigo", 0) for servico in servicos)
    return maior_codigo + 1


def registrar_servico(veiculos: list[dict], servicos: list[dict]) -> dict | None:
    print("\n=== REGISTRAR SERVIÇO ===")

    placa_entrada = normalizar_placa(input("Informe a placa do veículo (7 caracteres, sem símbolos): "))
    while not validar_placa(placa_entrada):
        placa_entrada = normalizar_placa(
            input("Erro: A placa deve ter exatamente 7 caracteres, apenas letras e números (sem símbolos). Preencha novamente:\n")
        )

    veiculo = buscar_veiculo_por_placa(veiculos, placa_entrada)
    if veiculo is None:
        print("Erro: Veículo não encontrado! Cadastre o veículo antes de registrar um serviço.")
        return None

    placa_formatada = normalizar_placa(veiculo["placa"])
    print(
        f"Veículo localizado: [{veiculo.get('codigo')}] "
        f"{veiculo.get('marca')} {veiculo.get('modelo')} ({veiculo.get('ano')}) - Placa: {placa_formatada}"
    )

    print("\nServiços disponíveis:")
    print("-" * 45)
    for codigo_srv, dados_srv in CATALOGO_SERVICOS.items():
        print(f"{codigo_srv} - {dados_srv['descricao']:<28} R$ {dados_srv['valor']:>6.2f}")
    print("-" * 45)

    while True:
        escolha = input("Escolha o número do serviço (ou 0 para cancelar): ").strip()
        if not escolha.isdigit():
            print("Entrada inválida! Digite apenas o número correspondente ao serviço.")
            continue

        opcao = int(escolha)
        if opcao == 0:
            print("Registro de serviço cancelado.")
            return None

        if opcao in CATALOGO_SERVICOS:
            servico_escolhido = CATALOGO_SERVICOS[opcao]
            break

        print("Opção inexistente! Escolha um número válido da lista.")

    hoje = datetime.now().date()
    while True:
        data_entrada = input(
            "Data de entrada (DD/MM/AAAA) [Enter para data de hoje]: "
        ).strip()
        if not data_entrada:
            data_entrada = hoje.strftime("%d/%m/%Y")
            break
        try:
            data_entrada_dt = datetime.strptime(data_entrada, "%d/%m/%Y").date()
        except ValueError:
            print("Data inválida! Use o formato DD/MM/AAAA (ex.: 14/12/2026).")
            continue
        if data_entrada_dt < hoje:
            print(
                f"Data inválida! A data de entrada não pode ser anterior a hoje ({hoje.strftime('%d/%m/%Y')})."
            )
            continue
        break

    novo_servico = {
        "codigo": gerar_proximo_codigo_servico(servicos),
        "placa": placa_formatada,
        "descricao": servico_escolhido["descricao"],
        "valor": float(servico_escolhido["valor"]),
        "data_entrada": data_entrada,
        "data_conclusao": None,
        "status": "Em andamento",
    }

    servicos.append(novo_servico)

    print("\nServiço registrado com sucesso!")
    print(f"Código do serviço : {novo_servico['codigo']}")
    print(f"Placa do veículo  : {novo_servico['placa']}")
    print(f"Descrição         : {novo_servico['descricao']}")
    print(f"Data de entrada   : {novo_servico['data_entrada']}")
    print(f"Valor             : R$ {novo_servico['valor']:.2f}")
    print(f"Situação          : {novo_servico['status']}")

    return novo_servico


def listar_veiculos(veiculos: list[dict], clientes: list[dict] | None = None) -> None:
    print("\n=== LISTAR VEÍCULOS ===")

    if not veiculos:
        print("Não existem veículos cadastrados!")
        return

    mapa_clientes = {}
    if clientes:
        for cliente in clientes:
            mapa_clientes[cliente.get("codigo")] = cliente.get("nome", "Não informado")

    print(f"Total de veículos cadastrados: {len(veiculos)}\n")
    for veiculo in veiculos:
        cod_veiculo = veiculo.get("codigo", "-")
        cod_cliente = veiculo.get("cliente_codigo", "-")
        marca = veiculo.get("marca", "-")
        modelo = veiculo.get("modelo", "-")
        ano = veiculo.get("ano", "-")
        placa = normalizar_placa(veiculo.get("placa", "-"))

        linha_cliente = f"Cliente Cód.: {cod_cliente}"
        if cod_cliente in mapa_clientes:
            linha_cliente += f" ({mapa_clientes[cod_cliente]})"

        print(
            f"Cód. Veículo: {cod_veiculo} | Placa: {placa} | "
            f"{marca} {modelo} | Ano: {ano} | {linha_cliente}"
        )


def limpar_tela():
    input("\nPressione Enter para continuar...")
    os.system("cls" if os.name == "nt" else "clear")


def limpar_cli():
    os.system("cls" if os.name == "nt" else "clear")


def cadastro_cliente():
    print("===== CADASTRO DE CLIENTE =====")
    print("1 - Digitar dados manualmente")
    print("2 - Importar de arquivo CSV")
    modo = input("Escolha uma opção: ").strip()
    while modo not in ("1", "2"):
        modo = input("Erro: Opção inválida. Escolha 1 ou 2:\n").strip()

    if modo == "2":
        caminho = input("Informe o caminho do arquivo CSV: ").strip()
        try:
            importados = importar_cliente(caminho)
        except (FileNotFoundError, ValueError) as erro:
            print(f"Erro ao importar: {erro}")
            return

        adicionados = 0
        for dados in importados:
            if any(c["cpf"] == dados["cpf"] for c in clientes):
                print(f"Ignorado (CPF já cadastrado): {dados['nome']} ({dados['cpf']})")
                continue

            codigo = max((c["codigo"] for c in clientes), default=0) + 1
            clientes.append({
                "codigo": codigo,
                "nome": dados["nome"],
                "telefone": dados["telefone"],
                "cpf": dados["cpf"],
            })
            adicionados += 1

        print(f"\nImportação concluída: {adicionados} cliente(s) cadastrado(s).")
        return

    codigo = max((c["codigo"] for c in clientes), default=0) + 1
    print(f"Código do cliente: {codigo}")

    nome = input("Digite o nome completo: ").strip()
    while nome == "" or not all(c.isalpha() or c.isspace() for c in nome):
        nome = input(
            "Erro: O nome é obrigatório e deve conter apenas letras (sem números ou símbolos). Preencha novamente:\n"
        ).strip()

    telefone = input("Digite o telefone: ").strip()
    while telefone == "" or not telefone.isdigit() or not (8 <= len(telefone) <= 11):
        telefone = input("Erro: O telefone é obrigatório, tem limite de 11 números, mínimo de 8 e não pode conter letras. Preencha novamente:\n").strip()

    cpf = input("Digite o CPF: ").strip()
    while cpf == "" or not cpf.isdigit() or len(cpf) != 11:
        cpf = input("Erro: O CPF é obrigatório, deve ter exatamente 11 dígitos e não pode conter letras. Preencha novamente:\n").strip()

    if any(c["cpf"] == cpf for c in clientes):
        print("Erro: Este CPF já está cadastrado.")
        return

    clientes.append({
        "codigo": codigo,
        "nome": nome,
        "telefone": telefone,
        "cpf": cpf,
    })

    print("\nCliente cadastrado com sucesso!")
    print(f"Código do cliente: {codigo}")
    print(f"Nome: {nome}")


def cadastro_veiculo():
    print("\n===== CADASTRO DE VEÍCULO =====")

    if len(clientes) == 0:
        print("Erro: Cadastre um cliente antes de cadastrar um veículo!")
        return

    codigo_cliente = input("Digite o código do cliente: ").strip()
    while not codigo_cliente.isdigit() or not any(
        cliente["codigo"] == int(codigo_cliente) for cliente in clientes
    ):
        codigo_cliente = input(
            "Erro: Código inválido ou cliente não encontrado. Digite um código de cliente válido:\n"
        ).strip()
    codigo_cliente_int = int(codigo_cliente)

    codigo = max((veiculo["codigo"] for veiculo in veiculos), default=0) + 1

    marca = input("Digite a marca: ").strip()
    while marca == "" or not all(c.isalpha() or c.isspace() for c in marca):
        marca = input(
            "Erro: A marca é obrigatória e deve conter apenas letras (sem números ou símbolos). Preencha novamente:\n"
        ).strip()

    modelo = input("Digite o modelo: ").strip()
    while modelo == "" or not all(c.isalnum() or c.isspace() for c in modelo):
        modelo = input(
            "Erro: O modelo é obrigatório e não pode conter símbolos. Preencha novamente:\n"
        ).strip()

    ano_maximo = datetime.now().year + 1
    ano = input("Digite o ano de fabricação (AAAA): ").strip()
    while not ano.isdigit() or len(ano) != 4 or not (1900 <= int(ano) <= ano_maximo):
        ano = input(
            f"Erro: Digite um ano válido de 4 dígitos (entre 1900 e {ano_maximo}):\n"
        ).strip()
    ano = int(ano)

    placa = normalizar_placa(input("Digite a placa (7 caracteres, sem símbolos): "))
    while not validar_placa(placa) or any(
        normalizar_placa(v["placa"]) == placa for v in veiculos
    ):
        if not validar_placa(placa):
            placa = normalizar_placa(
                input("Erro: A placa deve ter exatamente 7 caracteres, apenas letras e números (sem símbolos). Preencha novamente:\n")
            )
        else:
            placa = normalizar_placa(
                input("Erro: Esta placa já está cadastrada! Digite outra placa:\n")
            )

    novo_veiculo = {
        "codigo": codigo,
        "cliente_codigo": codigo_cliente_int,
        "marca": marca,
        "modelo": modelo,
        "ano": ano,
        "placa": placa,
    }

    veiculos.append(novo_veiculo)

    print("\nVeículo cadastrado com sucesso!")
    print(f"Código do veículo: {codigo}")
    print(f"Cliente responsável: {codigo_cliente_int}")
    print(f"Veículo: {marca} {modelo}")
    print(f"Placa: {placa}")


def listar_servicos(servicos: list[dict]):
    busca_carro = normalizar_placa(input("Digite a placa do carro (7 caracteres, sem símbolos): "))
    while not validar_placa(busca_carro):
        busca_carro = normalizar_placa(
            input("Erro: A placa deve ter exatamente 7 caracteres, apenas letras e números (sem símbolos). Preencha novamente:\n")
        )

    encontrados = [
        s for s in servicos if normalizar_placa(s["placa"]) == busca_carro
    ]

    if encontrados:
        print("\n----- SERVIÇOS DO VEÍCULO ------")
        for servico in encontrados:
            for c, v in servico.items():
                print(f"{c}: {v}")
            print("-" * 32)
    else:
        print("Nenhum serviço encontrado para esta placa!")


def finalizar_servico(servicos: list[dict], faturamento_atual: float) -> float:
    busca_codigo = input("Digite o código do serviço: ").strip()
    while not busca_codigo.isdigit():
        busca_codigo = input("Erro: O código do serviço deve conter apenas números. Preencha novamente:\n").strip()

    servico_encontrado = None
    for servico in servicos:
        if str(servico["codigo"]).strip() == busca_codigo:
            servico_encontrado = servico
            break

    if not servico_encontrado:
        print("Serviço não encontrado!")
        return faturamento_atual

    status = servico_encontrado["status"].strip().lower()

    if status == "em andamento":
        data_entrada_dt = datetime.strptime(servico_encontrado["data_entrada"], "%d/%m/%Y").date()
        while True:
            data_encerramento = input(
                "Digite a data de encerramento (DD/MM/AAAA) [Enter para hoje]: "
            ).strip()
            if not data_encerramento:
                data_encerramento = datetime.now().strftime("%d/%m/%Y")
            try:
                data_encerramento_dt = datetime.strptime(data_encerramento, "%d/%m/%Y").date()
            except ValueError:
                print("Data inválida! Use o formato DD/MM/AAAA.")
                continue
            if data_encerramento_dt < data_entrada_dt:
                print(
                    f"Data inválida! O encerramento não pode ser anterior à data de entrada ({servico_encontrado['data_entrada']})."
                )
                continue
            break

        servico_encontrado["status"] = "Finalizado"
        servico_encontrado["data_conclusao"] = data_encerramento
        faturamento_atual += servico_encontrado["valor"]

        print("\nServiço concluído com sucesso!")
        print(f"Código: {servico_encontrado['codigo']} | Placa: {servico_encontrado['placa']}")
        print(f"Data de encerramento: {servico_encontrado['data_conclusao']}")
        print(f"Faturamento atual: R$ {faturamento_atual:.2f}")
    else:
        print("Serviço já finalizado!")

    return faturamento_atual


def relatorio_faturamento():
    print("\n==========================================")
    print("     RELATÓRIO DE FATURAMENTO DA OFICINA  ")
    print("==========================================")

    total_servicos = len(servicos)
    qtd_andamento = 0
    qtd_finalizados = 0
    valor_andamento = 0.0
    valor_finalizados = 0.0

    for s in servicos:
        if s["status"] == "Finalizado":
            qtd_finalizados += 1
            valor_finalizados += s["valor"]
        else:
            qtd_andamento += 1
            valor_andamento += s["valor"]

    print(f"O total de serviços é {total_servicos}")
    print(f"{qtd_andamento} estão em andamento")
    print(f"{qtd_finalizados} se encontram finalizados")
    print(f"A cotação dos serviços em andamento é R$ {valor_andamento:.2f}")
    print(f"Foi faturado R$ {valor_finalizados:.2f} com os serviços finalizados")
    print(f"O total geral previsto/faturado é R$ {valor_finalizados + valor_andamento:.2f}.")


def listar_clientes():
    for i, cliente in enumerate(clientes):
        if cliente != {}:
            print(f"{i + 1} - {cliente}")


def verificar_cliente(posicao: int) -> bool:
    return 0 <= posicao < len(clientes) and clientes[posicao] != {}


def importar_cliente(caminho_arquivo: str) -> list[dict]:
    campos_esperados = {"nome", "telefone", "cpf"}
    importados = []

    with open(caminho_arquivo, mode="r", encoding="utf-8") as arquivo:
        leitor = csv.DictReader(arquivo)
        if not leitor.fieldnames or set(leitor.fieldnames) != campos_esperados:
            raise ValueError("Formato inválido. Use as colunas: nome, telefone, cpf.")
        for numero_linha, linha in enumerate(leitor, start=2):
            if None in linha or None in linha.values():
                raise ValueError(f"Linha {numero_linha} malformada.")
            cliente = {chave: valor.strip() for chave, valor in linha.items()}
            if any(not valor for valor in cliente.values()):
                raise ValueError(f"Linha {numero_linha} tem campos vazios.")
            if cliente["nome"] == "" or not all(c.isalpha() or c.isspace() for c in cliente["nome"]):
                raise ValueError(
                    f"Linha {numero_linha} tem nome inválido (use apenas letras, sem números e caracteres especiais)."
            )
            if not cliente["telefone"].isdigit() or not (8 <= len(cliente["telefone"]) <= 11):
                raise ValueError(
                    f"Linha {numero_linha} tem telefone inválido (use apenas números, entre 8 e 11 dígitos)."
            )
            if not cliente["cpf"].isdigit() or len(cliente["cpf"]) != 11:
                raise ValueError(
                    f"Linha {numero_linha} tem CPF inválido (use exatamente 11 dígitos numéricos)."
                )
            importados.append(cliente)

    if not importados:
        raise ValueError("O arquivo não contém dados de clientes.")

    return importados


def exportar_cliente():
    if not any(clientes):
        print("Não há nenhum cliente cadastrado.")
        return

    while True:
        listar_clientes()
        try:
            posicao = int(input("Informe o código do cliente: ")) - 1
            if verificar_cliente(posicao):
                break
            limpar_cli()
            print("Código inválido. Por favor, tente novamente.")
        except ValueError:
            limpar_cli()
            print("Código inválido. Por favor, tente novamente.")

    nome_arquivo = "cliente.csv"
    cliente = clientes[posicao]
    colunas = ["nome", "telefone", "cpf"]
    caminho_arquivo = os.path.join(os.path.expanduser("~"), nome_arquivo)

    with open(caminho_arquivo, mode="w", encoding="utf-8", newline="") as arquivo:
        escritor = csv.DictWriter(arquivo, fieldnames=colunas, extrasaction="ignore")
        escritor.writeheader()
        escritor.writerow(cliente)

    print(f"Arquivo salvo em: {caminho_arquivo}")


def main():
    faturamento_total = 0.0

    while True:
        print("========================================")
        print("     OFICINA MECÂNICA")
        print("========================================")
        print("1 - Cadastro de Cliente")
        print("2 - Cadastro de Veículo")
        print("3 - Registrar Serviço")
        print("4 - Listar Veículos")
        print("5 - Consultar Serviços")
        print("6 - Finalizar Serviço")
        print("7 - Faturamento")
        print("8 - Exportar cliente em CSV")
        print("0 - Sair do programa")
        print("========================================")
        opcao = input("Escolha uma opção: ").strip()

        if opcao == "1":
            cadastro_cliente()
            limpar_tela()
        elif opcao == "2":
            cadastro_veiculo()
            limpar_tela()
        elif opcao == "3":
            registrar_servico(veiculos, servicos)
            limpar_tela()
        elif opcao == "4":
            listar_veiculos(veiculos, clientes)
            limpar_tela()
        elif opcao == "5":
            listar_servicos(servicos)
            limpar_tela()
        elif opcao == "6":
            faturamento_total = finalizar_servico(servicos, faturamento_total)
            limpar_tela()
        elif opcao == "7":
            relatorio_faturamento()
            limpar_tela()
        elif opcao == "8":
            exportar_cliente()
            limpar_tela()
        elif opcao == "0":
            print("Saindo...")
            break
        else:
            print("Opção inválida.")
            limpar_tela()


if __name__ == "__main__":
    main()