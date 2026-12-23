# diario — Mensagem do dia para tags NFC

Páginas estáticas (GitHub Pages) que mostram uma mensagem diferente a cada dia do ano.
Cada tag NFC guarda sempre o mesmo link; a página escolhe a mensagem pela data do celular.

| Tema | Pasta | Link para gravar na tag |
|---|---|---|
| Palavra do dia (católica) | `religioso/` | https://joaolimas13.github.io/diario/religioso/ |
| Um dinossauro por dia | `dino/` | https://joaolimas13.github.io/diario/dino/ |

> **Não renomeie as pastas nem o repositório**: isso muda o link e as tags já vendidas param de funcionar.

## Como funciona

- O dia do ano é calculado no fuso `America/Sao_Paulo` (1º de janeiro = dia 0).
- A mensagem mostrada é `mensagens[dia_do_ano % quantidade_de_mensagens]`.
  Com 7 mensagens, elas se repetem a cada 7 dias; com 365 ou mais, cada dia do ano tem a sua.
- Não usa bibliotecas, fontes externas nem rastreamento. O tema claro/escuro segue o celular.
- O botão **Compartilhar** só aparece em navegadores com Web Share API (a maioria dos celulares).

## Como adicionar mensagens

Edite o `mensagens.json` da pasta do tema. O formato é:

```json
{"mensagens":[
  {"texto":"Texto da mensagem.","fonte":"Referência ou fonte"},
  {"texto":"Outra mensagem.","fonte":"Outra fonte"}
]}
```

- A **ordem** importa: a 1ª mensagem é a de 1º de janeiro, a 2ª é a de 2 de janeiro, e assim por diante.
- Use aspas duplas `"` e vírgula entre os itens (nunca depois do último). Para conferir se o JSON está válido,
  cole em https://jsonlint.com ou rode `python -m json.tool religioso/mensagens.json`.
- Para ter uma mensagem por dia, coloque 366 itens (o 366º só aparece em 31/12 de ano bissexto).
- Textos religiosos: escreva textos próprios e cite a Bíblia só pela referência (ex.: "Salmo 23", "Mt 11,28"),
  sem copiar traduções com direitos autorais.

Depois de editar: `git add . && git commit -m "Adiciona mensagens" && git push`.
O GitHub Pages atualiza em 1 a 2 minutos.

## Como testar localmente

O `fetch` do JSON não funciona abrindo o arquivo direto (`file://`), então use um servidor local na pasta do repositório:

```
python -m http.server 8000
```

Depois abra:

- http://localhost:8000/religioso/
- http://localhost:8000/dino/

Para ver a mensagem de outro dia, acrescente `?data=AAAA-MM-DD`:

- http://localhost:8000/dino/?data=2027-01-01
- http://localhost:8000/religioso/?data=2027-03-15

No modo de teste aparece um aviso embaixo da mensagem. O mesmo `?data=` funciona no site publicado.

## Criar um tema novo

Copie uma pasta (ex.: `dino/` → `amor/`), troque o título no `<title>` e no `<h1 id="titulo">` do `index.html`
e substitua o `mensagens.json`. O link será `https://joaolimas13.github.io/diario/amor/`.
