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

## Áudio das mensagens (voz do Gemini)

Cada mensagem religiosa pode ter um campo `"audio"` com o link de um MP3. A aba
https://www.caricartoon3d.com.br/palavra toca esse arquivo no botão "Ouvir a mensagem";
sem o campo, ela usa a voz do próprio celular.

Os MP3 ficam em `religioso/audio/001.mp3`, `002.mp3`… (o número é a posição da mensagem no JSON)
e são gerados com o Gemini 3.8 Flash TTS, voz **Algieba**:

```
python ferramentas/gerar_audios.py religioso              # gera só os que faltam e grava o "audio" no JSON
python ferramentas/gerar_audios.py religioso --refazer    # refaz todos (ex.: trocou textos ou voz)
python ferramentas/gerar_audios.py religioso --amostra Algieba,Sulafat   # amostras em ferramentas/amostras/
```

- A chave vem de `GEMINI_API_KEY` ou do `gaia/backend/.env`. Nunca coloque a chave neste repositório (ele é público).
- Precisa do ffmpeg instalado.
- **Se mudar o texto de uma mensagem que já tem áudio**, apague o MP3 dela (ou use `--refazer`).
  Se inserir uma mensagem no meio da lista, os números mudam: rode com `--refazer`.
- Custo: cerca de US$ 0,00225 a cada 10 s de áudio (preço de dez/2026; dobra em 2027). O ano inteiro sai em torno de US$ 1 a 2.
- Depois de gerar, ouça alguns. Se o Gemini estiver sobrecarregado, o script tenta de novo sozinho.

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
