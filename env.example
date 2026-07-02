# 🌸 Bot Organizador de Personalizadas — Pétalas Doces

Bot de Discord em Python para organizar personalizadas (In-House) do servidor:
fila, formação de times balanceada por ELO, canais de voz automáticos, votação
de mapa, reporte de resultado com confirmação dupla (anti-trapaça) e cargos de
rank temáticos que atualizam sozinhos.

## ✅ O que já está implementado nesta v1

- **Fila** (`/entrar`, `/sair`, `/fila`)
- **Balanceamento por ELO autodeclarado** — a jogadora informa o próprio ELO
  na primeira vez (`/entrar elo:1200`); da segunda partida em diante o bot
  já usa o ELO salvo, que evolui com os resultados.
- **Formação de times** por força bruta (testa as 126 divisões possíveis e
  escolhe a de menor diferença de ELO — ver `utils/balance.py`).
- **Canais de voz automáticos** por time, criados e apagados sozinhos
  (`utils/voice.py`).
- **Votação de mapa** por botões, com timeout e desempate por sorteio
  (`utils/mapvote.py`).
- **Reporte de resultado sem trapaça**: as duas capitãs precisam confirmar o
  mesmo vencedor; se divergirem, a moderação decide (`/resultado`).
- **ELO estilo xadrez** (K-factor 32): azarão que vence ganha muito, favorito
  que perde, perde muito (`utils/elo.py`).
- **Cargos de rank automáticos**: `/configurar_servidor` cria os 9 cargos
  temáticos (Brotinho → Pétala Dourada) com as cores certas, e o bot troca o
  cargo da jogadora sozinho a cada resultado.

## 📁 Estrutura do projeto

```
petalas_bot/
├── bot.py                  # ponto de entrada
├── config.py                # ranks, ELO, mapas, nomes de canais/cargos
├── database.py               # camada SQLite (jogadoras + partidas)
├── requirements.txt
├── .env.example
├── cogs/
│   ├── personalizadas.py    # /entrar /sair /fila /resultado + fluxo da partida
│   └── admin.py              # /configurar_servidor /setelo
└── utils/
    ├── balance.py             # formação de times por força bruta (menor diff. de ELO)
    ├── elo.py                 # cálculo de novo ELO após a partida
    ├── match_state.py         # fila e partida ativa (em memória, por servidor)
    ├── mapvote.py              # votação de mapa (discord.ui.View com botões)
    ├── roles.py                 # cria/atualiza os cargos de rank por nome
    └── voice.py                  # cria/apaga canais de voz por partida
```

## 🚀 Como rodar

### 1. Criar a aplicação do bot no Discord

1. Acesse https://discord.com/developers/applications → **New Application**.
2. Vá em **Bot** → **Add Bot** → copie o **Token** (você vai precisar dele).
3. Em **Bot**, ative os **Privileged Gateway Intents**:
   - `SERVER MEMBERS INTENT` (necessário para trocar cargos)
   - `PRESENCE INTENT` não é necessário, pode deixar desligado.
4. Em **OAuth2 → URL Generator**, marque os escopos `bot` e
   `applications.commands`, e nas permissões marque pelo menos:
   `Manage Roles`, `Manage Channels`, `Move Members`, `Send Messages`,
   `Embed Links`, `Use Slash Commands`. Copie a URL gerada e abra no
   navegador para convidar o bot para o seu servidor.

### 2. Preparar o ambiente Python

```bash
git clone <seu-repo>   # ou copie os arquivos deste projeto
cd petalas_bot

python3 -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate

pip install -r requirements.txt
```

### 3. Configurar variáveis de ambiente

```bash
cp .env.example .env
```

Abra o `.env` e preencha:

```
DISCORD_TOKEN=seu_token_aqui
GUILD_ID=id_do_seu_servidor      # opcional, mas recomendado em dev
```

> 💡 **Por que `GUILD_ID`?** Slash commands globais levam até 1h para
> aparecer no Discord. Preenchendo o ID do seu servidor de testes, os
> comandos aparecem instantaneamente. Para produção (bot em vários
> servidores), deixe em branco.

### 4. Rodar o bot

```bash
python bot.py
```

Você deve ver no terminal:
```
Conectado como Pétalas Doces#1234 (id: ...)
Em 1 servidor(es).
```

### 5. Configuração inicial no Discord (uma vez só)

Como administradora do servidor, rode:

```
/configurar_servidor
```

Isso cria os 9 cargos de rank (Brotinho, Botão de Açúcar, Pétala, Florzinha,
Buquê Doce, Jardim Secreto, Confete de Pétalas, Estrela do Jardim, Pétala
Dourada) com as cores certas, caso ainda não existam.

Crie também um cargo chamado **Moderação** (ou ajuste
`MODERATOR_ROLE_NAME` em `config.py` para o nome do cargo que você já usa) —
é quem desempata resultados divergentes.

## 🎮 Fluxo de uso (para as jogadoras)

```
/entrar elo:1200     → entra na fila informando o ELO (só na 1ª vez)
/entrar                → nas próximas vezes, sem precisar informar de novo
/sair                    → sai da fila
/fila                     → vê quem está na fila agora
```

Quando a fila bate 10, o bot automaticamente:
1. Forma os dois times com a menor diferença de ELO possível.
2. Anuncia os times e as capitãs (jogadora de maior ELO em cada lado).
3. Cria os canais de voz e move quem já estiver em call.
4. Abre a votação de mapa por 30 segundos.

Ao final da partida:
```
/resultado vencedor:"Time A"    → cada capitã reporta o resultado
```
O ELO só é atualizado quando **as duas capitãs concordam**. Se divergirem,
a **Moderação** decide com o mesmo comando.

## 🧪 Testado durante o desenvolvimento

A lógica pura (sem depender da API do Discord) foi validada com testes
reais durante a construção deste projeto:
- `database.py`: criação/busca de jogadora, preservação do ELO entre
  sessões, atualização de vitórias/derrotas, criação de partidas.
- `utils/balance.py`: comparado contra força bruta independente em 20
  rodadas aleatórias — sempre encontrou a divisão ótima real.
- `utils/elo.py`: validado que azarões ganham mais ao vencer e favoritos
  perdem mais ao perder, com soma de deltas sempre ≈ 0.
- `utils/match_state.py`: fila, entrada duplicada bloqueada, isolamento
  entre servidores diferentes, ciclo de partida ativa.

## 🔜 Próximos passos sugeridos

- [ ] Buscar rank oficial do Valorant via API não-oficial (HenrikDev) para
      sugerir o ELO inicial automaticamente.
- [ ] Comando `/perfil` para a jogadora ver seu histórico e rank atual.
- [ ] Leaderboard (`/ranking`) com o top ELO do servidor.
- [ ] Persistir a fila em banco (hoje é em memória — reinicia se o bot cair).
- [ ] Draft manual (capitãs escolhendo) como alternativa ao balanceamento
      automático.

## ⚠️ Aviso sobre a Riot API

Não existe API oficial da Riot para partidas personalizadas — por isso o
resultado é reportado manualmente pelas capitãs, com confirmação dupla.
Isso é uma decisão de design consciente, não uma limitação a ser "corrigida":
automatizar 100% exigiria uma API que a Riot não disponibiliza para esse
tipo de partida.
