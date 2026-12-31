"use strict";
/* Núcleo espelhado da API: mesma regra, mesmo resultado, contrato testado.
   Valor só onde a fonte publica; fora do recorte, null com aviso. */

const PRAZO_DIAS = 30;
const MULTA_CENTAVOS = 19523;
const VALOR_CENTAVOS = 2030;
const FONTE = "Cobertura de 20/12/2026 com dados das concessionárias do Sistema " +
  "Anchieta-Imigrantes, registrada na análise de mercado de 24/12/2026";

function somarDias(iso, dias) {
  const data = new Date(iso + "T00:00:00Z");
  data.setUTCDate(data.getUTCDate() + dias);
  return data.toISOString().slice(0, 10);
}

function diferencaDias(deIso, ateIso) {
  const a = Date.parse(deIso + "T00:00:00Z");
  const b = Date.parse(ateIso + "T00:00:00Z");
  return Math.round((b - a) / 86400000);
}

function consultar(entrada) {
  const referencia = entrada.dataReferencia || new Date().toISOString().slice(0, 10);
  const vencimento = somarDias(entrada.dataPassagem, PRAZO_DIAS);
  const diasRestantes = diferencaDias(referencia, vencimento);
  const avisos = [];
  let situacao, explicacao, valorCentavos = null;
  let vencimentoSaida = null, diasSaida = null;

  if (entrada.rodovia === "cabine-tradicional") {
    situacao = "pago-na-cabine";
    explicacao = "Rodovia com cabine tradicional cobra na passagem: não há prazo " +
      "silencioso de 30 dias nem multa por esquecimento neste recorte.";
  } else if (entrada.temTag) {
    situacao = "cobrado-na-tag";
    explicacao = "Com tag ativa, a passagem free flow é cobrada na fatura da tag. " +
      "Confira a fatura: o prazo de 30 dias é de quem não tem tag.";
    if (entrada.rodovia === "anchieta-imigrantes") {
      valorCentavos = VALOR_CENTAVOS * entrada.sentidos;
    }
  } else {
    situacao = diasRestantes > 0 ? "dentro-do-prazo"
      : diasRestantes === 0 ? "vence-hoje" : "vencido-multa";
    explicacao = "Sem tag, a passagem free flow tem 30 dias para pagar pelo canal " +
      "oficial da concessionária. Depois do vencimento, a multa é de " +
      "R$ 195,23 e cinco pontos na carteira.";
    if (entrada.rodovia === "anchieta-imigrantes") {
      valorCentavos = VALOR_CENTAVOS * entrada.sentidos;
    }
    vencimentoSaida = vencimento;
    diasSaida = diasRestantes;
  }
  if (entrada.rodovia === "outra-free-flow") {
    avisos.push("Valor de referência não publicado neste recorte para outra " +
      "rodovia free flow: confira o valor no canal oficial da concessionária.");
  }
  if (entrada.rodovia === "anchieta-imigrantes" && entrada.dataPassagem < "2026-12-01") {
    avisos.push("Passagem anterior a 01/12/2026, início do free flow na fonte: " +
      "confira se a cobrança era por cabine.");
  }
  if (situacao === "vencido-multa") {
    avisos.push("Prazo vencido na data de referência: regularize pelo canal " +
      "oficial e confira a multa aplicada.");
  }
  const lembretes = [];
  if (vencimentoSaida && (situacao === "dentro-do-prazo" || situacao === "vence-hoje")) {
    for (const diasAntes of [7, 1, 0]) {
      const quando = somarDias(vencimento, -diasAntes);
      if (quando >= referencia) {
        lembretes.push({ data: quando, texto: "Pedágio free flow vence em " +
          vencimento + ": pague pelo canal oficial da concessionária." });
      }
    }
  }
  return {
    rodovia: entrada.rodovia,
    data_passagem: entrada.dataPassagem,
    tem_tag: entrada.temTag,
    sentidos: entrada.sentidos,
    data_referencia: referencia,
    situacao,
    explicacao,
    prazo_dias: PRAZO_DIAS,
    vencimento: vencimentoSaida,
    dias_restantes: diasSaida,
    valor_referencia_centavos: valorCentavos,
    valor_referencia_reais: valorCentavos === null ? null : valorCentavos / 100,
    multa_centavos: MULTA_CENTAVOS,
    multa_reais: MULTA_CENTAVOS / 100,
    multa_pontos: 5,
    canal_oficial: "Canal oficial da concessionária da rodovia, digitado por " +
      "conta própria. Nunca pague por link de mensagem não solicitada.",
    lembretes_sugeridos: lembretes,
    avisos,
    fonte: FONTE,
    versao_dados: "2026.12.31",
    nao_consulta_placa: true,
  };
}

const EXEMPLOS = {
  "sem-tag": { rodovia: "anchieta-imigrantes", dataPassagem: "2026-12-26", temTag: false, sentidos: 2 },
  "com-tag": { rodovia: "anchieta-imigrantes", dataPassagem: "2026-12-26", temTag: true, sentidos: 2 },
  vencido: { rodovia: "anchieta-imigrantes", dataPassagem: "2026-12-01", temTag: false, sentidos: 1 },
  cabine: { rodovia: "cabine-tradicional", dataPassagem: "2026-12-26", temTag: false, sentidos: 1 },
};
const ROTULO_SITUACAO = {
  "dentro-do-prazo": "Dentro do prazo",
  "vence-hoje": "Vence hoje",
  "vencido-multa": "Vencido, multa aplicada",
  "cobrado-na-tag": "Cobrado na tag",
  "pago-na-cabine": "Pago na cabine",
};

function reais(centavos) {
  if (centavos === null) return "não publicado neste recorte";
  return (centavos / 100).toLocaleString("pt-BR", { style: "currency", currency: "BRL" });
}

function dataBr(iso) {
  if (!iso) return "sem vencimento neste caso";
  const partes = iso.split("-");
  return partes[2] + "/" + partes[1] + "/" + partes[0];
}

function lerFormulario() {
  return {
    rodovia: document.getElementById("rodovia").value,
    dataPassagem: document.getElementById("data-passagem").value,
    temTag: document.getElementById("tem-tag").value === "sim",
    sentidos: Number(document.getElementById("sentidos").value),
  };
}

function mostrar() {
  const erro = document.getElementById("erro");
  const entrada = lerFormulario();
  const resultado = document.querySelector(".resultado");
  if (!entrada.dataPassagem || !Number.isInteger(entrada.sentidos)
      || entrada.sentidos < 1 || entrada.sentidos > 4) {
    erro.hidden = false;
    erro.textContent = "Confira a data da passagem e os sentidos, de 1 a 4.";
    document.getElementById("situacao").textContent = "";
    document.getElementById("vencimento").textContent = "-";
    document.getElementById("dias").textContent = "-";
    document.getElementById("valor").textContent = "-";
    document.getElementById("multa").textContent = "-";
    document.getElementById("carimbo").textContent = "conferir dados";
    resultado.setAttribute("aria-busy", "false");
    return;
  }
  erro.hidden = true;
  const resposta = consultar(entrada);
  document.getElementById("carregando").hidden = true;
  document.getElementById("situacao").textContent = ROTULO_SITUACAO[resposta.situacao];
  document.getElementById("vencimento").textContent = dataBr(resposta.vencimento);
  document.getElementById("dias").textContent = resposta.dias_restantes === null
    ? "não se aplica" : String(resposta.dias_restantes);
  document.getElementById("valor").textContent = reais(resposta.valor_referencia_centavos);
  document.getElementById("multa").textContent = reais(resposta.multa_centavos) + " e 5 pontos";
  document.getElementById("explicacao").textContent = resposta.explicacao;
  document.getElementById("canal").textContent = resposta.canal_oficial;
  document.getElementById("carimbo").textContent = ROTULO_SITUACAO[resposta.situacao];
  const avisos = document.getElementById("avisos");
  avisos.replaceChildren();
  for (const aviso of resposta.avisos) {
    const item = document.createElement("li");
    item.textContent = aviso;
    avisos.append(item);
  }
  document.getElementById("json-resposta").textContent = JSON.stringify(resposta, null, 2);
  resultado.setAttribute("aria-busy", "false");
}

if (typeof document !== "undefined") {
document.getElementById("formulario").addEventListener("input", mostrar);
document.querySelectorAll("[data-exemplo]").forEach((botao) => {
  botao.addEventListener("click", () => {
    const exemplo = EXEMPLOS[botao.dataset.exemplo];
    document.getElementById("rodovia").value = exemplo.rodovia;
    document.getElementById("data-passagem").value = exemplo.dataPassagem;
    document.getElementById("tem-tag").value = exemplo.temTag ? "sim" : "nao";
    document.getElementById("sentidos").value = String(exemplo.sentidos);
    mostrar();
  });
});
window.setTimeout(mostrar, 350);
}

if (typeof module !== "undefined" && module.exports) {
  module.exports = { consultar };
}
