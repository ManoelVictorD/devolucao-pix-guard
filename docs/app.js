"use strict";
/* Devolução Pix Guard — simulador local. Mesma regra da CLI: chave pedida
   diferente da origem bloqueia; devolução só pela função da transação.
   Sem rede, sem console, sem innerHTML com dado digitado (só textContent). */

const SINAIS_PRESSAO = [
  "urgente", "agora", "imediatamente", "outra conta", "outra chave",
  "conta do meu filho", "conta da minha esposa", "conta do meu marido",
  "minha conta foi bloqueada", "não consigo receber", "nao consigo receber",
  "manda nesse pix", "devolve nesse", "chave nova", "troquei de número",
  "troquei de numero", "foi engano", "paguei errado", "valor a mais",
];

const CENARIOS = {
  golpe: {
    txValor: "459,90", txChave: "cliente.sintetico@exemplo.invalid",
    txNome: "Cliente Sintético Um", txDevolvido: "0,00", txMed: false,
    pedValor: "459,90", pedChave: "+55 00 90000-9999",
    pedNome: "Cliente Sintético Um",
    pedMotivo: "paguei errado, foi engano, devolve urgente nessa outra chave, minha conta foi bloqueada",
  },
  legitimo: {
    txValor: "129,00", txChave: "+55 00 90000-0002",
    txNome: "Cliente Sintética Dois", txDevolvido: "0,00", txMed: false,
    pedValor: "129,00", pedChave: "00 90000-0002",
    pedNome: "Cliente Sintética Dois",
    pedMotivo: "produto com defeito, quero devolver",
  },
  duplicada: {
    txValor: "300,00", txChave: "compradora.sintetica@exemplo.invalid",
    txNome: "Compradora Sintética", txDevolvido: "300,00", txMed: false,
    pedValor: "300,00", pedChave: "compradora.sintetica@exemplo.invalid",
    pedNome: "Compradora Sintética",
    pedMotivo: "ainda não recebi a devolução",
  },
  med: {
    txValor: "899,00", txChave: "+55 00 90000-0003",
    txNome: "Comprador Sintético", txDevolvido: "0,00", txMed: true,
    pedValor: "899,00", pedChave: "+55 00 90000-0003",
    pedNome: "Comprador Sintético",
    pedMotivo: "quero meu dinheiro de volta",
  },
};

function el(id) { return document.getElementById(id); }

function normalizarChave(chave) {
  const texto = chave.trim();
  if (texto.includes("@")) return texto.toLowerCase();
  const digitos = texto.replace(/\D/g, "");
  if (digitos && digitos.length === texto.replace(/[\s().+-]/g, "").length) {
    if ((digitos.length === 12 || digitos.length === 13) && digitos.startsWith("55")) {
      return digitos.slice(2);
    }
    return digitos;
  }
  return texto.replace(/\s+/g, "").toLowerCase();
}

function mascarar(chaveNormalizada) {
  if (chaveNormalizada.includes("@")) {
    const [local, dominio] = chaveNormalizada.split("@");
    return local.slice(0, 1) + "***@" + dominio;
  }
  if (/^\d+$/.test(chaveNormalizada) && chaveNormalizada.length >= 4) {
    return "***" + chaveNormalizada.slice(-4);
  }
  return chaveNormalizada.length > 8
    ? chaveNormalizada.slice(0, 4) + "***" + chaveNormalizada.slice(-4)
    : "***";
}

function parseCentavos(texto) {
  let t = texto.trim().replace("R$", "").trim();
  if (/^\d{1,3}(\.\d{3})+(,\d{1,2})?$/.test(t)) t = t.replace(/\./g, "").replace(",", ".");
  else if (/^\d+(,\d{1,2})?$/.test(t)) t = t.replace(",", ".");
  else if (!/^\d+(\.\d{1,2})?$/.test(t)) return null;
  const [inteiro, fracao = ""] = t.split(".");
  return parseInt(inteiro, 10) * 100 + parseInt((fracao + "00").slice(0, 2), 10);
}

function reais(centavos) {
  return "R$ " + (centavos / 100).toLocaleString("pt-BR", {
    minimumFractionDigits: 2, maximumFractionDigits: 2,
  });
}

function normalizarNome(nome) {
  return nome.normalize("NFKD").replace(/[\u0300-\u036f]/g, "")
    .replace(/\s+/g, " ").trim().toLowerCase();
}

/* Hash de demonstração (FNV-1a) para a trilha em memória; a CLI usa SHA-256. */
function hashDemo(texto) {
  let h = 0x811c9dc5;
  for (let i = 0; i < texto.length; i++) {
    h ^= texto.charCodeAt(i);
    h = Math.imul(h, 0x01000193) >>> 0;
  }
  return h.toString(16).padStart(8, "0");
}

const trilha = [];
let ultimoVeredito = "";

function registrarNaTrilha(veredito, valorCentavos) {
  const anterior = trilha.length ? trilha[trilha.length - 1].hash : "00000000";
  const seq = trilha.length + 1;
  const hash = hashDemo(seq + "|" + veredito + "|" + valorCentavos + "|" + anterior);
  trilha.push({ seq, veredito, valorCentavos, anterior, hash });
  const item = document.createElement("li");
  item.textContent = "#" + seq + " · " + veredito + " · " + reais(valorCentavos) +
    " · hash " + hash + " · anterior " + anterior;
  el("trilha").appendChild(item);
  el("trilha-vazia").hidden = true;
}

function analisar() {
  const txValor = parseCentavos(el("tx-valor").value);
  const pedValor = parseCentavos(el("ped-valor").value);
  const txDevolvido = parseCentavos(el("tx-devolvido").value) || 0;
  const chaveOrigem = normalizarChave(el("tx-chave").value);
  const chavePedida = normalizarChave(el("ped-chave").value);
  const caixa = el("veredito");
  const sinais = SINAIS_PRESSAO.filter((s) =>
    normalizarNome(el("ped-motivo").value).includes(normalizarNome(s)));

  let classe, carimbo, titulo, texto, veredito;
  if (txValor === null || pedValor === null || txValor <= 0 || pedValor <= 0) {
    classe = "atencao"; carimbo = "CONFERIR"; veredito = "valor_invalido";
    titulo = "Valor não reconhecido";
    texto = "Confira os valores (ex.: 459,90). Sem valor certo, nenhuma devolução.";
  } else if (el("tx-med").checked) {
    classe = "bloqueado"; carimbo = "BLOQUEADO"; veredito = "bloquear_contestada";
    titulo = "Compra já contestada (MED) — não devolva por fora";
    texto = "O banco já está tratando a devolução pelo Mecanismo Especial de " +
      "Devolução. Devolver por fora agora é pagar duas vezes: responda à " +
      "contestação no banco com seus comprovantes.";
  } else if (txValor - txDevolvido <= 0) {
    classe = "bloqueado"; carimbo = "BLOQUEADO"; veredito = "bloquear_duplicada";
    titulo = "Já devolvido por inteiro — duplicada";
    texto = "Já constam " + reais(txDevolvido) + " devolvidos de " + reais(txValor) +
      ". Uma nova devolução seria a segunda pelo mesmo Pix.";
  } else if (pedValor > txValor - txDevolvido) {
    classe = "bloqueado"; carimbo = "BLOQUEADO"; veredito = "bloquear_valor_maior";
    titulo = "Pedido maior que o valor devolvível";
    texto = "Pedem " + reais(pedValor) + ", mas restam " +
      reais(txValor - txDevolvido) + " devolvíveis. Devolução nunca passa do recebido.";
  } else if (chavePedida !== chaveOrigem) {
    classe = "bloqueado"; carimbo = "BLOQUEADO"; veredito = "bloquear_chave_diferente";
    titulo = "Chave pedida é diferente da origem";
    texto = "A chave pedida (" + mascarar(chavePedida) + ") NÃO é a de quem pagou (" +
      mascarar(chaveOrigem) + "). Esse é o roteiro do golpe da devolução em dobro: " +
      "você devolve para a chave indicada e depois a compra original ainda pode " +
      "ser contestada no MED. Cliente de verdade recebe de volta na mesma conta " +
      "de onde pagou, pela função da própria transação, sem informar chave nenhuma.";
  } else if (normalizarNome(el("ped-nome").value) &&
             normalizarNome(el("tx-nome").value) &&
             normalizarNome(el("ped-nome").value) !== normalizarNome(el("tx-nome").value)) {
    classe = "atencao"; carimbo = "ATENÇÃO"; veredito = "atencao";
    titulo = "Chave confere, nome de quem pede é outro";
    texto = "O dinheiro voltaria para a conta certa, mas confirme a identidade " +
      "antes: pode ser outra pessoa usando o comprovante do cliente. E devolva " +
      "só pela função da transação.";
  } else {
    classe = "liberado"; carimbo = "DEVOLVER"; veredito = "devolver_pela_transacao";
    titulo = "Chave confere — devolva pela função da transação";
    texto = "Mesmo com a chave igual, não digite a chave na mão: Pix digitado é um " +
      "pagamento novo, sem vínculo com a compra. Use o “Devolver” da transação " +
      "original e guarde o comprovante.";
  }

  caixa.className = "veredito " + classe;
  caixa.setAttribute("role", veredito === "valor_invalido" ? "alert" : "status");
  el("carimbo").textContent = carimbo;
  el("veredito-titulo").textContent = titulo;
  el("veredito-texto").textContent = texto;
  const lista = el("veredito-sinais");
  lista.textContent = "";
  if (sinais.length) {
    const item = document.createElement("li");
    item.textContent = "Sinais de pressão/roteiro na mensagem: " +
      sinais.map((s) => "“" + s + "”").join(", ") + ".";
    lista.appendChild(item);
  }
  const chaveRegistro = veredito + "|" + (pedValor || 0);
  if (chaveRegistro !== ultimoVeredito && pedValor !== null) {
    ultimoVeredito = chaveRegistro;
    registrarNaTrilha(veredito, pedValor);
  }
}

function aplicarCenario(nome) {
  const c = CENARIOS[nome];
  el("tx-valor").value = c.txValor;
  el("tx-chave").value = c.txChave;
  el("tx-nome").value = c.txNome;
  el("tx-devolvido").value = c.txDevolvido;
  el("tx-med").checked = c.txMed;
  el("ped-valor").value = c.pedValor;
  el("ped-chave").value = c.pedChave;
  el("ped-nome").value = c.pedNome;
  el("ped-motivo").value = c.pedMotivo;
  analisar();
}

document.querySelectorAll("[data-cenario]").forEach((botao) => {
  botao.addEventListener("click", () => aplicarCenario(botao.dataset.cenario));
});
["tx-valor", "tx-chave", "tx-nome", "tx-devolvido", "tx-med",
 "ped-valor", "ped-chave", "ped-nome", "ped-motivo"].forEach((id) => {
  el(id).addEventListener("input", analisar);
  el(id).addEventListener("change", analisar);
});
analisar();
