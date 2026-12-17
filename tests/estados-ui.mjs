// Estados de UI (A95/F75, fechamento 17/12/2026): carregando (loading do
// simulador no HTML inicial), vazio (empty: trilha sem registro) e erro
// (error: valor inválido com role=alert) — docs/index.html + app.js reais
// em jsdom (tools-elevacao). Rodado no job visual-gate do CI.
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { createRequire } from "node:module";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";

const raiz = join(dirname(fileURLToPath(import.meta.url)), "..");
const { JSDOM } = createRequire(join(raiz, "tools-elevacao", "package.json"))("jsdom");
const html = readFileSync(join(raiz, "docs", "index.html"), "utf8");
assert.match(html, /Carregando o simulador/, "carregando inicial ausente");

const dom = new JSDOM(html, { url: "http://localhost/", runScripts: "outside-only" });
const { window } = dom;
window.eval(readFileSync(join(raiz, "docs", "app.js"), "utf8"));
const doc = window.document;

// vazio: trilha sem registro com próxima ação
assert.match(doc.getElementById("trilha-vazia").textContent, /Nenhum registro ainda/);

// erro: valor inválido vira role=alert
const valor = doc.getElementById("tx-valor");
valor.value = "abc";
valor.dispatchEvent(new window.Event("input", { bubbles: true }));
assert.equal(doc.getElementById("veredito").getAttribute("role"), "alert");
assert.match(doc.getElementById("veredito-titulo").textContent, /Valor não reconhecido/);

console.log("OK estados-ui: carregando + vazio + erro exercitados");
