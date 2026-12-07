# Construção Viral

Transforme a foto de um imóvel pronto num vídeo vertical de **timelapse de construção** feito com IA: o terreno vazio vira fundação, estrutura, obra fechada e, no fim, a casa da sua foto. O vídeo sai pronto para TikTok, Reels e Shorts, com **mais de 60 segundos**, narração em português, legendas, gancho, chamada para seguir e música.

Este repositório traz duas skills para o app do Claude, que trabalham em sequência:

| Skill | O que faz |
| --- | --- |
| `construcao-viral` | Escolhe o projeto, pergunta o modelo de vídeo, gera as 4 imagens das etapas da obra no Google Flow, confere as imagens, gera a capa e autoriza a geração dos 4 clipes. |
| `construcao-viral-finalizar` | Baixa os clipes, desacelera cada um para 15 s, escreve o roteiro, gera a narração, monta o vídeo final no ffmpeg, salva tudo e limpa os arquivos temporários. |

Você só participa em dois momentos: **enviar a imagem** e **escolher o modelo de vídeo** (na primeira vez, também responde a uma configuração rápida). Todo o resto roda sozinho. Por isso a parte mais importante deste guia é a seção [Antes de começar](#antes-de-começar-o-que-precisa-estar-logado): se algum login ou permissão faltar, o processo para no meio esperando por você.

> **Gostou da skill?** Me siga no X: **[@TheNecoHub](https://x.com/TheNecoHub)**.
> E entre na **[comunidade gratuita no WhatsApp](https://chat.whatsapp.com/CvXq8Y0DXHW9iqyyGOZlam)**: mais de 300 pessoas compartilhando tudo sobre IA, geração de vídeo, prompts e skills.

---

## Como funciona, em uma página

```
Sua foto do imóvel pronto (9:16, de dia)
        │
        ▼
[0] Você escolhe o modelo: Omni 1.2 Flash ou Veo 3.1 - Lite
        │
        ▼
[1-2] O Claude abre o Google Flow e pede ao Agente do Flow 4 imagens:
      Etapa 01 terreno vazio → 02 fundação → 03 estrutura → 04 obra fechada
      (a Etapa 05 é a sua foto)                          custo: 0 crédito
        │
        ▼
[3] O Claude confere as 5 imagens (cenário fixo, mesma luz, continuidade,
    operários) e refaz o que estiver errado              custo: 0 crédito
        │
        ▼
[3b] Gera a capa "Você compraria ESSA CASA?"             custo: 0 crédito
        │
        ▼
[4] Lê o saldo. Com crédito: autoriza os 4 clipes de 8 s (01→02, 02→03, 03→04, 04→05).
    Sem crédito: agenda uma nova tentativa para depois da renovação diária.
        │
        ▼
[5] Baixa os 4 clipes e desacelera cada um para 15 s (ffmpeg)
        │
        ▼
[6] Escreve um roteiro novo, gera a narração (voz local Kokoro)
    e monta o vídeo final de ~63 s
        │
        ▼
[6b-8] Salva vídeo, capa, roteiro e texto de publicação; limpa os temporários; relata
```

Tempo total típico: de 20 a 40 minutos, quase todo esperando o Flow gerar imagens e vídeos.

---

## Antes de começar: o que precisa estar logado

Faça esta lista **uma vez**, antes da primeira execução. Cada item corresponde a um ponto em que o processo já travou na prática.

### 1. App do Claude no computador
- [ ] App do Claude para desktop instalado, **aberto** e logado na sua conta Claude.
- [ ] As duas skills instaladas e ativas (ver [Instalação](#instalação)).
- [ ] O computador **não pode dormir** durante a execução. Desative a suspensão automática ou deixe-o ligado na tomada. Se o PC dormir, o navegador do app para de responder e a execução precisa ser reagendada.
- [ ] Recurso de tarefas agendadas disponível na sua conta Claude: é ele que faz a nova tentativa automática quando faltam créditos.

### 2. Conta Google no navegador interno do app (o mais importante)
O Claude usa **somente o navegador interno do app** para abrir o Google Flow. O Chrome não é usado.
- [ ] Abra o navegador interno do app, acesse **https://flow.google.com** (o mesmo endereço que a skill abre) e entre com a conta Google que tem os créditos do Flow.
- [ ] Aceite os termos de uso do Flow e feche qualquer tela de boas-vindas ou tutorial. Se o Flow pedir aceite no meio da execução, o Claude não aceita termos por você e o processo para.
- [ ] Confirme que o **Agente do Flow** aparece para a sua conta (botão "Agente" na tela do projeto). Sem ele, a skill não funciona. O Agente não existe no celular.
- [ ] Tenha o e-mail dessa conta à mão: a skill pergunta por ele na primeira execução (ver [Configuração](#configuração-automática-na-primeira-execução)). Antes de gerar, ela confere o avatar do Flow. Se vir outra conta, escolhe a certa no seletor de contas do Google. **Se a troca pedir senha, código de verificação ou confirmação no celular, o processo para e espera você.** Por isso o login precisa estar feito antes.

### 3. Créditos no Google Flow
- [ ] Imagens custam 0 crédito. Os 4 clipes custam créditos, e o valor depende do modelo escolhido. A skill lê o custo na tela e calcula o total (4 × o custo de um clipe de 8 s em 720p).
- [ ] Sem crédito suficiente, nada é gerado: a skill agenda uma nova tentativa para 5 minutos depois da renovação diária, até 3 vezes. Se o total passar do que a conta recebe por dia, ela avisa.
- A skill **nunca compra créditos nem muda de plano**.

### 4. Pastas do computador
O Claude precisa de acesso a três pastas. O app concede o acesso **por sessão**, então na primeira execução de cada sessão vai aparecer um pedido de permissão: **aprove na hora**, ou o processo para antes de gastar crédito.
- [ ] `Downloads`: onde o navegador interno salva os clipes e as imagens.
- [ ] `Videos\Construcao Viral\`: uma subpasta por projeto, com a pasta `Final` dentro.
- [ ] Pasta do Google Drive para computador (opcional, ver abaixo).

### 5. Google Drive para computador (opcional)
A skill copia o vídeo final, a capa e o texto de publicação para uma pasta sincronizada do Google Drive.
- [ ] Instale o **Google Drive para computador**, entre com a sua conta Google e crie a pasta `Vídeos de Construção` em "Meu Drive".
- Se você não usa o Drive, responda `nenhuma` quando a configuração perguntar pela pasta de nuvem: os arquivos ficam só na pasta `Final`.

### 6. Arquivos de montagem (`_recursos`)
Na pasta `Construcao Viral\_recursos\`:
- [ ] `montar.py` (obrigatório): copie da pasta `recursos/` deste repositório. Sem ele, a skill para antes de gastar crédito.
- [ ] Uma música (opcional), com licença para uso nas redes sociais. Sem música, o vídeo sai só com a narração.
- [ ] Um som curto de abertura (opcional), de ~0,5 s.

### 7. Internet liberada para instalar a voz
Na primeira montagem de cada sessão, o Claude instala a voz local **Kokoro** (pacotes do PyPI e o modelo publicado no GitHub). Se o ambiente bloquear PyPI ou GitHub, a narração não é gerada.

---

## O que vem no repositório

```
construcao-viral/
├── .claude-plugin/plugin.json        ← manifesto, para instalar como plugin
├── skills/
│   ├── construcao-viral/SKILL.md
│   └── construcao-viral-finalizar/SKILL.md
├── recursos/
│   └── montar.py                     ← script de montagem do vídeo
└── README.md
```

A música **não** vem no repositório: cada pessoa usa uma faixa própria, com licença para as redes sociais.

## Instalação

1. Baixe ou clone este repositório.
2. Instale as skills no app do Claude: como plugin (pasta inteira do repositório) ou enviando cada pasta de `skills/` na área de **Skills** das configurações do app. As duas skills precisam estar ativas, porque a primeira chama a segunda.
3. Crie a pasta de trabalho e copie o script de montagem:
   ```
   Vídeos\                         (Windows: C:\Users\<você>\Videos · Mac: ~/Movies)
   └── Construcao Viral\
       ├── _recursos\
       │   ├── montar.py           ← copie de recursos/ deste repositório
       │   ├── musica.mp3          ← opcional: a sua música, com licença
       │   └── som_inicial.wav     ← opcional: um efeito curto de abertura
       ├── config.txt              (criado sozinho na primeira execução)
       └── historico_roteiros.txt  (criado sozinho no primeiro vídeo)
   ```

## Configuração (automática, na primeira execução)

Não é preciso editar as skills. Na primeira vez que você rodar `/construcao-viral`, o Claude faz algumas perguntas e grava as respostas em `Construcao Viral\config.txt`:

| Pergunta | Exemplo |
| --- | --- |
| E-mail da conta Google com créditos do Flow | `voce@gmail.com` |
| Pasta de downloads do navegador do app | `C:\Users\voce\Downloads` |
| Pasta de trabalho | `C:\Users\voce\Videos\Construcao Viral` |
| Pasta de nuvem para receber o vídeo final (opcional) | `G:\Meu Drive\Vídeos de Construção` ou `nenhuma` |
| Música e som de abertura (opcionais) | `...\_recursos\musica.mp3` ou `nenhuma` |

Para mudar alguma resposta depois, edite o `config.txt` ou apague-o para responder de novo.

---

## Passo a passo de uso

### 1. Prepare a imagem do imóvel
- Formato **vertical 9:16**.
- Foto ou render do imóvel **pronto**, **de dia**, com céu claro.
- O imóvel principal em destaque: ele é o que vai "ser construído". Rua, vizinhos e paisagem ficam iguais em todas as etapas.
- Se a imagem for noturna ou de pôr do sol, a skill converte para dia antes, mas o resultado é melhor com uma foto diurna.

### 2. Coloque a imagem num projeto do Flow
- No Google Flow (navegador interno do app), crie um projeto chamado **`Tarefa 1`** e envie a imagem para ele. Os próximos serão `Tarefa 2`, `Tarefa 3`...
- O número é um **contador**, não a data. A skill pega sempre o menor número que ainda não foi feito e, se houver conflito com uma pasta que já existe no PC, passa sozinha para o próximo número livre.
- Pode deixar vários projetos na fila: cada execução faz um.

### 3. Rode a skill
No app do Claude, digite:

```
/construcao-viral
```

Variações:
- `/construcao-viral teste`: faz tudo até a conferência das imagens e a leitura do saldo, e **não gasta crédito**. Ideal para a primeira vez.
- `/construcao-viral teste completo`: ensaio que gasta os créditos e vai até o vídeo final.
- `/construcao-viral Omni 1.2 Flash` ou `/construcao-viral Veo 3.1 - Lite`: já informa o modelo e pula a pergunta.

### 4. Escolha o modelo de vídeo
O Claude pergunta qual modelo usar nos 4 clipes:

| Modelo | Quando usar |
| --- | --- |
| **Omni 1.2 Flash** | Padrão do Flow. Aceita quadro inicial e final, que é o que garante que cada clipe termine exatamente na etapa seguinte. |
| **Veo 3.1 - Lite** | Opção mais barata da linha Veo. Pelo Agente, o Veo pode usar as imagens só como referência. Nesse caso a skill gera os clipes no modo manual "Frames". Se o modo Frames não aceitar início e fim, ela para antes de gastar e pergunta se você quer trocar de modelo. |

Esta é a última pergunta. Daqui em diante, deixe o computador ligado e o app aberto.

### 5. O que acontece sozinho

| Etapa | O que o Claude faz | Pode travar se... |
| --- | --- | --- |
| Conta | Confere o avatar do Flow e troca de conta se precisar | a troca pedir senha ou código |
| Imagens | Configura o Agente do Flow e pede as Etapas 04 → 01 (de trás para frente, sempre a partir da sua foto) | o Agente não aparecer para a conta |
| Conferência | Abre as 5 imagens e reprova se o cenário mudou, se a luz não é de dia, se algo some entre etapas ou se faltam operários. Refaz até 4 vezes por etapa (de graça) | nenhuma das versões passar: aí reagenda, sem gastar crédito |
| Capa | Gera a "Capa Tarefa N" com o texto "Você compraria ESSA CASA?" e uma seta | – |
| Saldo | Lê os créditos no menu do avatar | faltar crédito: agenda nova tentativa |
| Pré-voo | Confere navegador, conta, pastas e `_recursos` | o pedido de acesso às pastas for negado |
| Clipes | Autoriza os 4 clipes de 8 s | – |
| Download | Baixa os clipes um a um, em 720p, identificando cada um pelo título | – |
| Desaceleração | Leva cada clipe de 8 s para 15 s com interpolação de quadros e sobe para 1080x1920 (~3 min por clipe) | – |
| Roteiro | Inventa uma história nova sobre o terreno, diferente de todas do `historico_roteiros.txt`, com o gancho fixo "Você moraria nessa casa?" | – |
| Narração | Gera a voz em português, mede cada fala e ajusta o texto até caber no clipe | PyPI ou GitHub bloqueados |
| Montagem | Roda o `montar.py`: gancho, legendas, zoom lento, efeito de abertura, CTA com seta e música baixa | faltar o `montar.py` |
| Entrega | Salva em `Final`, copia para o Drive, apaga os temporários e manda um relato | a permissão de apagar for negada: move para `_to_delete` |

### 6. O resultado
Em `Videos\Construcao Viral\Tarefa N\Final\`:
- `Tarefa N.mp4`: o vídeo final, 1080x1920, 30 fps, ~63 s.
- `Capa Tarefa N.png`: a capa do post.
- `roteiro.txt`: a narração usada.
- `publicacao.txt`: título, legenda e hashtags prontos para colar.

O relato final traz o que foi gerado, as falhas, os créditos restantes e o caminho de cada arquivo.

### 7. Antes de publicar
- Ative no TikTok o aviso de **conteúdo gerado por IA** (fica nas configurações do post, não no texto).
- Confirme que você tem licença para usar a música.

---

## Quando falta crédito

Sem crédito suficiente, nada é perdido: as imagens já ficam salvas no projeto. A skill agenda uma nova execução para 5 minutos depois da renovação diária dos créditos do Flow, levando junto o modelo que você escolheu, para não perguntar de novo. Ela tenta até 3 vezes. Deixe o computador ligado e o app aberto no horário da renovação.

## Problemas comuns

| Problema | Causa provável | O que fazer |
| --- | --- | --- |
| Parou pedindo senha ou código | A conta do Flow no navegador interno não era a configurada | Entre na conta certa no navegador interno e rode de novo |
| Parou pedindo acesso a pastas | A permissão vale por sessão | Aprove o pedido assim que ele aparecer |
| "Agente" não encontrado | Conta sem acesso ao Agente do Flow | Use uma conta que tenha o Agente |
| Parou antes da montagem | Faltam arquivos em `_recursos` | Copie o `montar.py` do repositório para `_recursos` e confira os caminhos de música e som no `config.txt` |
| A casa aparece de uma vez | Etapas muito distantes | Refaça a imagem intermediária com mais obra pronta |
| Clipe quase parado | Etapas parecidas demais | Refaça a imagem do meio com menos obra pronta |
| Clipe escurece ou acende luzes | O modelo puxou para o entardecer | A skill pede "bright midday daylight in every frame"; refaça a etapa |
| Arquivos em `_to_delete` | O app não liberou a exclusão | Apague essa pasta à mão |

## Limites e cuidados

- O Google Flow muda a interface com frequência. A skill lê os botões pelo texto e prefere o que a tela mostra, mas uma mudança grande pode exigir ajuste.
- Os modelos do Flow saem do ar com data marcada (o Omni 1.1 Flash saiu em 5/12/2026). Confira os modelos disponíveis antes de rodar.
- A resolução de geração é 720p; o "1080p aprimorada" exige plano pago. A skill reescala para 1080x1920 na montagem.
- O conteúdo é gerado por IA e mostra uma obra que não aconteceu: deixe isso claro ao publicar.

---

## Comunidade e contato

Criou um vídeo com esta skill, encontrou um problema ou tem uma ideia de melhoria? Vem conversar:

- **X (Twitter):** siga **[@TheNecoHub](https://x.com/TheNecoHub)** para novas skills, vídeos e bastidores.
- **Comunidade gratuita no WhatsApp:** **[entre aqui](https://chat.whatsapp.com/CvXq8Y0DXHW9iqyyGOZlam)**. São mais de 300 pessoas compartilhando tudo sobre IA, geração de vídeo, prompts e skills.

## Licença

Distribuído sob a licença [MIT](LICENSE): use, modifique e compartilhe à vontade, mantendo o aviso de copyright. A licença cobre as skills e o `montar.py`. Músicas, sons e vídeos que você usar com a skill seguem as licenças deles.
