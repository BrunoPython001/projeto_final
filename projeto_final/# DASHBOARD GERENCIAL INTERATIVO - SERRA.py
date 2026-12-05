# DASHBOARD GERENCIAL INTERATIVO - SERRADORAS
# Gera um arquivo HTML com filtros e gráficos
# Não utiliza logo do SENAI

import pandas as pd
import json
from pathlib import Path
from IPython.display import display, HTML

# =====================================
# 1. CARREGAR OS ARQUIVOS
# =====================================

# Localizar a pasta onde está o arquivo Python
# Localizar os arquivos CSV
pasta = Path.cwd()

arquivos = list(pasta.rglob("resumo_diario.csv"))

if not arquivos:
    raise FileNotFoundError(
        "Não encontrei resumo_diario.csv dentro da pasta projeto_final."
    )

pasta_dados = arquivos[0].parent

print("Pasta dos dados:", pasta_dados)

diario = pd.read_csv(
    pasta_dados / "resumo_diario.csv", sep=";"
)

paradas = pd.read_csv(
    pasta_dados / "paradas.csv", sep=";"
)

arquivo_turnos = pasta_dados / "resumo_turnos.csv"

if arquivo_turnos.exists():
    turnos = pd.read_csv(arquivo_turnos, sep=";")
else:
    turnos = pd.DataFrame()

# =====================================
# 2. PREPARAR AS DATAS
# =====================================

diario["data"] = pd.to_datetime(diario["data"])
paradas["data"] = pd.to_datetime(paradas["data"])

diario["data"] = diario["data"].dt.strftime("%Y-%m-%d")
paradas["data"] = paradas["data"].dt.strftime("%Y-%m-%d")

# Preparar a tabela de turnos
turnos_disponiveis = False

if not turnos.empty:

    colunas_necessarias = {
        "data", "serradora", "turno", "oee_pct"
    }

    if colunas_necessarias.issubset(turnos.columns):
        turnos["data"] = pd.to_datetime(
            turnos["data"]
        ).dt.strftime("%Y-%m-%d")

        turnos_disponiveis = True

# =====================================
# 3. PREPARAR AS PARADAS
# =====================================

paradas = paradas[
    paradas["classificacao"] == "Não programada"
].copy()

paradas["horas"] = (
    pd.to_numeric(paradas["duracao_s"]) / 3600
)

# Padronizar nomes de turno
if "turno_inicio" in paradas.columns:
    paradas["turno_inicio"] = (
        paradas["turno_inicio"].astype(str).str.strip()
    )
else:
    paradas["turno_inicio"] = ""

# =====================================
# 4. CONVERTER OS DADOS PARA JSON
# =====================================

def preparar_json(tabela):
    if tabela.empty:
        return "[]"

    tabela = tabela.copy()
    tabela = tabela.astype(object)
    tabela = tabela.where(pd.notna(tabela), None)

    return json.dumps(
        tabela.to_dict(orient="records"),
        ensure_ascii=False,
        default=str
    ).replace("</", "<\\/")

dados_diarios = preparar_json(diario)
dados_paradas = preparar_json(paradas)

if turnos_disponiveis:
    dados_turnos = preparar_json(turnos)
else:
    dados_turnos = "[]"



# =====================================
# 5. ESTRUTURA HTML
# =====================================

html = r"""
<!DOCTYPE html>
<html lang="pt-BR">

<head>
<meta charset="UTF-8">
<meta name="viewport"
      content="width=device-width, initial-scale=1.0">

<title>Dashboard Gerencial - Serradoras</title>

<style>

* {
    box-sizing: border-box;
}

body {
    margin: 0;
    font-family: Arial, sans-serif;
    background: #F1F4F8;
    color: #26364A;
}

header {
    background: #172B46;
    color: white;
    padding: 26px 32px;
}

header h1 {
    margin: 0 0 8px;
    font-size: 26px;
}

header p {
    margin: 4px 0;
    color: #D0DCE9;
}

main {
    max-width: 1450px;
    margin: auto;
    padding: 22px;
}

.painel {
    background: white;
    border-radius: 12px;
    padding: 22px;
    margin-bottom: 20px;
    box-shadow: 0 2px 10px #14273B12;
}

h2 {
    margin-top: 0;
    font-size: 19px;
    color: #173B60;
}

.subtitulo {
    color: #687A8B;
    font-size: 13px;
    margin: 0 0 18px;
}

.filtros {
    display: grid;
    grid-template-columns: repeat(4, 1fr);
    gap: 15px;
}

label {
    font-weight: bold;
    font-size: 13px;
}

select {
    display: block;
    margin-top: 7px;
    width: 100%;
    padding: 11px;
    border: 1px solid #D5DFE8;
    border-radius: 7px;
    font-size: 14px;
    background: white;
}

.indicadores {
    display: grid;
    grid-template-columns: repeat(4, 1fr);
    gap: 15px;
}

.card {
    background: white;
    border-radius: 10px;
    padding: 20px;
    box-shadow: 0 2px 9px #14273B10;
    border-top: 4px solid #173B60;
}

.card .nome {
    font-size: 12px;
    color: #687A8B;
    font-weight: bold;
}

.card .valor {
    font-size: 30px;
    font-weight: bold;
    margin-top: 12px;
    color: #173B60;
}

.grade {
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 20px;
}

.grafico-barras {
    display: flex;
    flex-direction: column;
    gap: 11px;
}

.linha-barra {
    display: grid;
    grid-template-columns: 100px 1fr 65px;
    align-items: center;
    gap: 10px;
    font-size: 13px;
}

.trilho {
    height: 21px;
    border-radius: 4px;
    background: #EAF0F5;
    overflow: hidden;
}

.barra {
    height: 100%;
    border-radius: 4px;
    min-width: 0;
}

.valor-barra {
    text-align: right;
    font-weight: bold;
    font-size: 12px;
}

.tabela-container {
    overflow-x: auto;
}

table {
    border-collapse: collapse;
    width: 100%;
    font-size: 13px;
}

th, td {
    text-align: left;
    padding: 10px;
    border-bottom: 1px solid #E5EAF0;
}

th {
    background: #EAF0F6;
    color: #173B60;
}

tr:hover td {
    background: #F7FAFD;
}

.centro {
    text-align: center;
}

.status {
    font-weight: bold;
}

.nota {
    color: #687A8B;
    font-size: 12px;
    line-height: 1.6;
}

.legenda {
    margin-top: 12px;
    display: flex;
    flex-wrap: wrap;
    gap: 15px;
    font-size: 12px;
}

.legenda span::before {
    content: "";
    display: inline-block;
    height: 10px;
    width: 10px;
    margin-right: 6px;
    border-radius: 2px;
    background: var(--cor);
}

svg {
    width: 100%;
    height: auto;
}

.botao {
    background: #173B60;
    color: white;
    padding: 11px 18px;
    border: none;
    border-radius: 7px;
    cursor: pointer;
    margin-top: 16px;
}

footer {
    padding: 24px;
    text-align: center;
    font-size: 12px;
    color: #738396;
}

@media(max-width: 950px) {
    .indicadores, .filtros, .grade {
        grid-template-columns: repeat(2, 1fr);
    }
}

@media(max-width: 600px) {
    .indicadores, .filtros, .grade {
        grid-template-columns: 1fr;
    }
}

</style>
</head>

<body>

<header>
    <h1>DASHBOARD GERENCIAL DAS SERRADORAS</h1>
    <p>Monitoramento de desempenho e perdas operacionais</p>
    <p id="periodoCabecalho"></p>
</header>

<main>

<section class="painel">

<h2>Filtros de Análise</h2>

<div class="filtros">

<div>
<label>Serradora</label>
<select id="serradora">
    <option value="Todas">Todas</option>
</select>
</div>

<div>
<label>Turno</label>
<select id="turno">
    <option value="Todos">Todos</option>
    <option value="T1">1º Turno</option>
    <option value="T2">2º Turno</option>
</select>
</div>

<div>
<label>Mês</label>
<select id="mes">
    <option value="Todos">Período completo</option>
</select>
</div>

<div>
<label>Indicador</label>
<select id="indicador">
    <option value="oee_pct">OEE</option>
    <option value="disponibilidade_pct">Disponibilidade</option>
    <option value="desempenho_pct">Desempenho</option>
    <option value="qualidade_pct">Qualidade</option>
</select>
</div>

</div>

<button class="botao" onclick="limparFiltros()">
    Limpar Filtros
</button>

<p class="nota" id="aviso"></p>

</section>

<section class="indicadores">

<div class="card">
    <div class="nome">OEE MÉDIO</div>
    <div class="valor" id="kpiOee">--</div>
</div>

<div class="card">
    <div class="nome">SERRADORAS NA META</div>
    <div class="valor" id="kpiMeta">--</div>
</div>

<div class="card">
    <div class="nome">ABAIXO DA META</div>
    <div class="valor" id="kpiCriticas">--</div>
</div>

<div class="card">
    <div class="nome">HORAS DE PARADA</div>
    <div class="valor" id="kpiParadas">--</div>
</div>

</section>

<div class="grade" style="margin-top:20px">

<section class="painel">
<h2>Desempenho por Serradora</h2>
<p class="subtitulo" id="tituloDesempenho"></p>
<div id="graficoOee" class="grafico-barras"></div>

<div class="legenda">
<span style="--cor:#D64545">Abaixo de 80%</span>
<span style="--cor:#E89B30">80% a menos de 85%</span>
<span style="--cor:#26965B">85% ou mais</span>
</div>
</section>

<section class="painel">
<h2>Principais Paradas</h2>
<p class="subtitulo">Ranking por horas perdidas</p>
<div id="graficoParadas" class="grafico-barras"></div>
</section>

</div>

<div class="grade">

<section class="painel">
<h2>Evolução Mensal</h2>
<p class="subtitulo">
Evolução do indicador selecionado no período
</p>
<div id="graficoEvolucao"></div>
</section>

<section class="painel">
<h2>Paradas por Serradora</h2>
<p class="subtitulo">
Distribuição das horas de paradas não programadas
</p>
<div id="graficoMaquinas" class="grafico-barras"></div>
</section>

</div>

<section class="painel">

<h2>Diagnóstico por Equipamento</h2>

<p class="subtitulo">
Equipamentos classificados conforme a meta de OEE de 85%
</p>

<div class="tabela-container">

<table>
<thead>
<tr>
    <th>Serradora</th>
    <th>OEE (%)</th>
    <th>Disponibilidade (%)</th>
    <th>Desempenho (%)</th>
    <th>Qualidade (%)</th>
    <th>Horas de parada</th>
    <th>Status</th>
</tr>
</thead>

<tbody id="tabelaMaquinas"></tbody>

</table>

</div>
</section>

<section class="painel">

<h2>Principais Causas por Equipamento</h2>

<p class="subtitulo">
Três maiores motivos de parada de cada serradora,
considerando os filtros aplicados
</p>

<div class="tabela-container">

<table>
<thead>
<tr>
    <th>Serradora</th>
    <th>1ª causa</th>
    <th>2ª causa</th>
    <th>3ª causa</th>
    <th>Total de horas</th>
</tr>
</thead>

<tbody id="tabelaCausas"></tbody>

</table>

</div>
</section>

<section class="painel">
<h2>Informações da Análise</h2>
<p class="nota">
Indicadores calculados a partir de uma base simulada.
A meta de OEE é de 85%.
Os percentuais são médias dos registros selecionados.
As horas de parada são valores acumulados.
A atribuição das paradas por turno utiliza o turno de início
da ocorrência.
</p>
<p class="nota">
Este dashboard é gerado pelo Python e funciona localmente,
sem conexão com a internet. Para atualizar os dados,
execute novamente o código no Jupyter.
</p>
</section>

</main>

<footer>
Dashboard Gerencial de Produção |
Projeto de Análise de Dados em Python |
Base simulada
</footer>

<script>

// =====================================
// DADOS GERADOS PELO PYTHON
// =====================================

const diario = _DADOS_DIARIOS_;
const turnos = _DADOS_TURNOS_;
const paradas = _DADOS_PARADAS_;

// =====================================
// FUNÇÕES AUXILIARES
// =====================================

const $ = id => document.getElementById(id);

function numero(valor) {
    const n = Number(valor);
    return Number.isFinite(n) ? n : null;
}

function media(valores) {
    const validos = valores
        .map(numero)
        .filter(v => v !== null);

    if (!validos.length) return null;

    return validos.reduce((a,b) => a+b, 0) / validos.length;
}

function soma(valores) {
    return valores.reduce((total, v) => {
        return total + (numero(v) || 0);
    }, 0);
}

function formatar(valor, casas=1) {
    return valor === null || !Number.isFinite(valor)
        ? "N/D"
        : valor.toLocaleString("pt-BR", {
            minimumFractionDigits: casas,
            maximumFractionDigits: casas
        });
}

function corOee(valor) {
    if (valor === null) return "#A2ACB8";
    if (valor < 80) return "#D64545";
    if (valor < 85) return "#E89B30";
    return "#26965B";
}

function statusOee(valor) {
    if (valor === null) return "Sem dados";
    if (valor < 80) return "Crítico";
    if (valor < 85) return "Atenção";
    return "Na meta";
}

function agrupar(dados, chave, campo, operacao="soma") {

    const grupos = {};

    dados.forEach(item => {
        const nome = String(item[chave] ?? "Não informado");

        if (!grupos[nome]) grupos[nome] = [];

        grupos[nome].push(item[campo]);
    });

    const resultado = {};

    Object.keys(grupos).forEach(nome => {
        resultado[nome] = operacao === "media"
            ? media(grupos[nome])
            : soma(grupos[nome]);
    });

    return resultado;
}

function ordenar(objeto, decrescente=true) {
    return Object.entries(objeto).sort(
        (a,b) => decrescente
            ? (b[1] || 0) - (a[1] || 0)
            : a[0].localeCompare(b[0])
    );
}

function escapar(texto) {
    return String(texto ?? "")
        .replaceAll("&", "&amp;")
        .replaceAll("<", "&lt;")
        .replaceAll(">", "&gt;")
        .replaceAll('"', "&quot;")
        .replaceAll("'", "&#39;");
}

// =====================================
// INICIAR FILTROS
// =====================================

const maquinas = [...new Set(
    diario.map(x => x.serradora)
)].sort();

const meses = [...new Set(
    diario.map(x => String(x.data).slice(0,7))
)].sort();

maquinas.forEach(maquina => {
    $("serradora").add(new Option(maquina, maquina));
});

meses.forEach(mes => {
    const [ano, numeroMes] = mes.split("-");
    $("mes").add(new Option(
        ${numeroMes}/${ano}, mes
    ));
});

const inicio = diario.map(x => x.data).sort()[0];
const fim = diario.map(x => x.data).sort().at(-1);

$("periodoCabecalho").textContent =
    Período: ${inicio} até ${fim} | Meta OEE: 85%;

// =====================================
// FILTRAR BASES
// =====================================

function filtrar(dados, usarTurno=false) {

    const maquina = $("serradora").value;
    const mes = $("mes").value;
    const turno = $("turno").value;

    return dados.filter(item => {

        const okMaquina = maquina === "Todas"
            || item.serradora === maquina;

        const okMes = mes === "Todos"
            || String(item.data).startsWith(mes);

        let okTurno = true;

        if (usarTurno && turno !== "Todos") {
            const turnoItem = item.turno_inicio ?? item.turno;
            okTurno = turnoItem === turno;
        }

        return okMaquina && okMes && okTurno;
    });
}

function baseIndicadores() {
    const turno = $("turno").value;

    if (turno === "Todos") {
        return filtrar(diario);
    }

    return filtrar(turnos, true);
}

// =====================================
// GRÁFICO DE BARRAS HORIZONTAIS
// =====================================

function barrasHorizontais(id, dados, percentual=false,
                           usarCorOee=false) {

    const destino = $(id);
    destino.innerHTML = "";

    if (!dados.length) {
        destino.textContent = "Sem dados para esta seleção.";
        return;
    }

    const maximo = percentual
        ? 100
        : Math.max(...dados.map(x => x[1]), 1);

    dados.forEach(([nome, valor]) => {

        const linha = document.createElement("div");
        linha.className = "linha-barra";

        const cor = usarCorOee
            ? corOee(valor)
            : "#416C96";

        const largura = Math.max(
            0, Math.min(100, valor / maximo * 100)
        );

        linha.innerHTML = `
            <span title="${escapar(nome)}">
                ${escapar(nome)}
            </span>
            <div class="trilho">
                <div class="barra"
                     style="width:${largura}%;background:${cor}">
                </div>
            </div>
            <span class="valor-barra">
                ${formatar(valor)}
                ${percentual ? "%" : " h"}
            </span>
        `;

        destino.appendChild(linha);
    });
}

// =====================================
// GRÁFICO DE EVOLUÇÃO MENSAL
// =====================================

function evolucaoMensal(dados, campo) {

    const destino = $("graficoEvolucao");

    const grupos = {};

    dados.forEach(item => {
        const mes = String(item.data).slice(0,7);

        if (!grupos[mes]) grupos[mes] = [];

        grupos[mes].push(item[campo]);
    });

    const pontos = Object.keys(grupos)
        .sort()
        .map(mes => [mes, media(grupos[mes])])
        .filter(x => x[1] !== null);

    if (!pontos.length) {
        destino.textContent = "Sem dados para esta seleção.";
        return;
    }

    const largura = 620;
    const altura = 290;
    const esquerda = 50;
    const direita = 20;
    const topo = 25;
    const baixo = 45;

    const areaW = largura - esquerda - direita;
    const areaH = altura - topo - baixo;

    const x = i => esquerda +
        (pontos.length === 1
            ? areaW / 2
            : i * areaW / (pontos.length - 1));

    const y = valor => topo + areaH * (1 - valor / 100);

    let svg = <svg viewBox="0 0 ${largura} ${altura}">;

    [0,25,50,75,85,100].forEach(valor => {
        const posY = y(valor);

        svg += `
            <line x1="${esquerda}" y1="${posY}"
                  x2="${largura-direita}" y2="${posY}"
                  stroke="#DDE5ED" stroke-dasharray="3 4"/>
            <text x="${esquerda-9}" y="${posY+4}"
                  text-anchor="end" font-size="11"
                  fill="#667788">${valor}%</text>
        `;
    });

    svg += `
        <line x1="${esquerda}" y1="${y(85)}"
              x2="${largura-direita}" y2="${y(85)}"
              stroke="#D64545" stroke-width="2"
              stroke-dasharray="7 5"/>
    `;

    const caminho = pontos.map((p,i) =>
        ${i === 0 ? "M" : "L"} ${x(i)} ${y(p[1])}
    ).join(" ");

    svg += `
        <path d="${caminho}" fill="none"
              stroke="#245D90" stroke-width="3"/>
    `;

    pontos.forEach((p,i) => {

        svg += `
            <circle cx="${x(i)}" cy="${y(p[1])}"
                    r="5" fill="${corOee(p[1])}"/>
            <text x="${x(i)}" y="${y(p[1])-12}"
                  text-anchor="middle" font-size="11">
                ${formatar(p[1])}%
            </text>
            <text x="${x(i)}" y="${altura-15}"
                  text-anchor="middle" font-size="11">
                ${escapar(p[0].slice(5,7))}/${escapar(p[0].slice(2,4))}
            </text>
        `;
    });

    svg += "</svg>";

    destino.innerHTML = svg;
}

// =====================================
// ATUALIZAR DASHBOARD
// =====================================

function atualizar() {

    const base = baseIndicadores();
    const ocorrencias = filtrar(paradas, true);

    const campo = $("indicador").value;

    const nomes = {
        oee_pct: "OEE",
        disponibilidade_pct: "Disponibilidade",
        desempenho_pct: "Desempenho",
        qualidade_pct: "Qualidade"
    };

    $("tituloDesempenho").textContent =
        ${nomes[campo]} médio por equipamento (%);

    if ($("turno").value !== "Todos" && turnos.length === 0) {
        $("aviso").textContent =
            "Não foi possível utilizar o resumo por turno. " +
            "Confira as colunas data, serradora, turno e oee_pct " +
            "do arquivo resumo_turnos.csv.";
    } else {
        $("aviso").textContent =
            "Os filtros são aplicados aos indicadores e às paradas.";
    }

    // INDICADORES PRINCIPAIS

    const gruposOee = agrupar(
        base, "serradora", "oee_pct", "media"
    );

    const valoresOee = Object.values(gruposOee)
        .filter(v => v !== null);

    const oee = media(base.map(x => x.oee_pct));

    const naMeta = valoresOee.filter(v => v >= 85).length;
    const criticas = valoresOee.filter(v => v < 85).length;

    const horas = soma(ocorrencias.map(x => x.horas));

    $("kpiOee").textContent = formatar(oee) + "%";
    $("kpiMeta").textContent =
        ${naMeta} / ${valoresOee.length};
    $("kpiCriticas").textContent = criticas;
    $("kpiParadas").textContent = formatar(horas) + " h";

    // DESEMPENHO POR SERRADORA

    const desempenho = agrupar(
        base, "serradora", campo, "media"
    );

    barrasHorizontais(
        "graficoOee",
        ordenar(desempenho, false),
        true,
        campo === "oee_pct"
    );

    // PRINCIPAIS PARADAS

    const motivos = agrupar(
        ocorrencias, "motivo", "horas"
    );

    barrasHorizontais(
        "graficoParadas",
        ordenar(motivos).slice(0, 8)
    );

    // HORAS PARADAS POR MÁQUINA

    const perdasMaquinas = agrupar(
        ocorrencias, "serradora", "horas"
    );

    barrasHorizontais(
        "graficoMaquinas",
        ordenar(perdasMaquinas)
    );

    // EVOLUÇÃO MENSAL

    evolucaoMensal(base, campo);

    // TABELA DE EQUIPAMENTOS

    const linhas = [];

    Object.keys(gruposOee).sort().forEach(maquina => {

        const dadosMaquina = base.filter(
            x => x.serradora === maquina
        );

        const paradasMaquina = ocorrencias.filter(
            x => x.serradora === maquina
        );

        const valorOee = media(
            dadosMaquina.map(x => x.oee_pct)
        );

        const disp = media(
            dadosMaquina.map(x => x.disponibilidade_pct)
        );

        const desempenho = media(
            dadosMaquina.map(x => x.desempenho_pct)
        );

        const qualidade = media(
            dadosMaquina.map(x => x.qualidade_pct)
        );

        const horasMaquina = soma(
            paradasMaquina.map(x => x.horas)
        );

        linhas.push({
            maquina, valorOee, disp,
            desempenho, qualidade, horasMaquina
        });
    });

    linhas.sort(
        (a,b) => (a.valorOee ?? 999) -
                 (b.valorOee ?? 999)
    );

    $("tabelaMaquinas").innerHTML = linhas.map(x => `
        <tr>
            <td><b>${escapar(x.maquina)}</b></td>
            <td>${formatar(x.valorOee)}%</td>
            <td>${formatar(x.disp)}%</td>
            <td>${formatar(x.desempenho)}%</td>
            <td>${formatar(x.qualidade)}%</td>
            <td>${formatar(x.horasMaquina)} h</td>
            <td class="status"
                style="color:${corOee(x.valorOee)}">
                ${statusOee(x.valorOee)}
            </td>
        </tr>
    `).join("");

    // PRINCIPAIS CAUSAS POR EQUIPAMENTO

    const maquinasSelecionadas = [...new Set(
        ocorrencias.map(x => x.serradora)
    )].sort();

    $("tabelaCausas").innerHTML =
        maquinasSelecionadas.map(maquina => {

            const dados = ocorrencias.filter(
                x => x.serradora === maquina
            );

            const causas = ordenar(
                agrupar(dados, "motivo", "horas")
            );

            const nomesCausas = causas
                .slice(0,3)
                .map(x => ${escapar(x[0])} (${formatar(x[1])} h));

            while(nomesCausas.length < 3) {
                nomesCausas.push("-");
            }

            const total = soma(dados.map(x => x.horas));

            return `
                <tr>
                    <td><b>${escapar(maquina)}</b></td>
                    <td>${nomesCausas[0]}</td>
                    <td>${nomesCausas[1]}</td>
                    <td>${nomesCausas[2]}</td>
                    <td>${formatar(total)} h</td>
                </tr>
            `;
        }).join("");

}

function limparFiltros() {
    $("serradora").value = "Todas";
    $("turno").value = "Todos";
    $("mes").value = "Todos";
    $("indicador").value = "oee_pct";
    atualizar();
}

// ATUALIZAR AO ALTERAR OS FILTROS

["serradora", "turno", "mes", "indicador"]
    .forEach(id => {
        $(id).addEventListener("change", atualizar);
    });

// PRIMEIRA EXIBIÇÃO
atualizar();

</script>

</body>
</html>
"""

# =====================================
# 6. INSERIR OS DADOS NO HTML
# =====================================

html = html.replace(
    "_DADOS_DIARIOS_", dados_diarios
)

html = html.replace(
    "_DADOS_TURNOS_", dados_turnos
)

html = html.replace(
    "_DADOS_PARADAS_", dados_paradas
)

# =====================================
# 7. SALVAR NA MÁQUINA
# =====================================

arquivo = Path("Dashboard_Gerencial_Serradoras.html")

arquivo.write_text(
    html,
    encoding="utf-8"
)

print("DASHBOARD GERADO COM SUCESSO!")
print()
print("Arquivo:", arquivo.resolve())
print("Serradoras:", diario["serradora"].nunique())
print("Registros diários:", len(diario))
print("Ocorrências de parada:", len(paradas))
print("Dados por turno:", "Disponíveis" if turnos_disponiveis else "Indisponíveis")
print()
print("Abra o arquivo HTML no navegador.")

display(HTML(
    '<p style="color:green;font-weight:bold">'
    'Dashboard gerado. Abra o arquivo HTML na pasta do projeto.'
    '</p>'
))
print("\nVERIFICAÇÃO DO DASHBOARD")
print("Registros do CSV:", len(diario))
print("Serradoras encontradas:", diario["serradora"].unique())
print("Registros enviados ao HTML:", html.count('"serradora"'))
print("Marcador de dados pendente:", "_DADOS_DIARIOS_" in html)