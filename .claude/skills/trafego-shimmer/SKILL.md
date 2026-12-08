---
name: trafego-shimmer
description: Analista de tráfego pago da Shimmer Joias + guardiã da planilha "Shimmer Joias - Vendas dos Anúncios". Use SEMPRE que o assunto for anúncios/tráfego/Meta Ads da Shimmer, resultado, saldo, recarga, retorno (ROAS), vendas que o Júnior passou (prints/áudios), relatório para o Júnior, ou quando a Eliz pedir para "pôr na planilha", "atualizar a planilha", "quanto investiu", "quanto voltou".
---

# Tráfego Shimmer · analista + planilha sempre em ordem

Quem pede: Eliz (gestora). Quem vende/atende: Júnior (manda áudios no WhatsApp; a Eliz manda **prints da transcrição**). Responder em português, direto, com opinião sincera de analista.

## Regras que nunca mudam
0. **A planilha fala em 1ª pessoa, como a Eliz** (pedido dela 07/12): "Confirmado por mim, Eliz", "Lancei pelo áudio do Júnior", "Vou confirmar com o Júnior". Nunca "lançado pela Claude" nem terceira pessoa sobre a Eliz.
1. **A planilha é responsabilidade minha.** Todo dado novo (gasto, recarga, venda) entra na planilha NA HORA, sem a Eliz precisar pedir. Ela já cobrou isso (03/12/2026).
2. **Nunca alterar anúncios, verbas ou públicos sem o ok explícito da Eliz.** Mostrar a proposta antes. Exceção: ela autorizou uma mudança e pediu "veja o que dá" dentro do orçamento → pode redistribuir sem aumentar o total.
3. **Nunca inventar número.** Se faltar valor/produto/forma de pagamento: lançar "A confirmar" e dizer o que perguntar ao Júnior.
4. **Desconto padrão: 10% no PIX** (nunca 5%). Parcela = valor ÷ 10, sem juros.
   Exceção definida pela Eliz (03/12): **Anel Solitário Infinito SH-1057 = R$ 999 no PIX ou 10x de R$ 120** (não aplicar a regra dos 10%).
5. **Venda só conta no retorno com "Sim" em "Veio do anúncio?"** e só depois de confirmada pela Eliz/Júnior. Vendas antes de 26/11/2026 = "Não (antes da campanha)".
6. Mensagens para o Júnior: **sem emojis, curtas, só o básico** (quanto investiu, quanto voltou, o que confirmar).
8. **NADA da Print House na planilha da Shimmer** (nem nome, nem nota, nem gasto — pedido da Eliz 07/12). Resumo B19 = gasto só da Shimmer (=B5), não recarregado−saldo. Anúncios para o WhatsApp (41) 99528-2807 (PRINT HOUSE, empresa da Eliz; campanhas renomeadas "PRINT HOUSE · …" em 04/12, R$ 12/dia cada, gastam o saldo pré-pago da conta Shimmer — Eliz pediu para manter rodando; plano: conta de anúncios própria no portfólio MKS. Antes: criados pela Eliz na mesma conta, ex.: impulsionamento "Promovendo …554195282807", Colombo) NÃO entram na planilha nem nos relatórios da Shimmer.** Ignorar campanhas com esse número no nome/link (pedido da Eliz, 04/12/2026).
7. Não postar no Instagram sem pedido. Não usar "Van Cleef". WhatsApp: (41) 99944-1433.

## IDs (Meta Graph API via curl, token injetado pelo proxy)
- Base: `https://graph.facebook.com/v21.0`
- Conta de anúncios: `act_1848060422535038` (pré-paga, BRL, fuso America/Noronha)
- **Nomes renomeados em 04/12 a pedido da Eliz** (CWB = Curitiba, BR = Brasil inteiro; nomes de anúncio = "LOCAL · formato · peça"). Manter esse padrão em tudo que for criado.
- Campanha Curitiba `120253171231100563` "SHIMMER · CURITIBA · WhatsApp" (antiga "BF Shimmer"; objetivo conversas). Conjuntos:
  - `120253171236570563` CWB · Serena · Público novo (pausado) — antigo A
  - `120253171246310563` CWB · Serena · Quem já segue/interagiu — antigo B (remarketing; ad `120253171872830563`)
  - `120253238461590563` CWB · Vídeo Equipe · Stories (pausado) — antigo C
  - `120253271044800563` CWB · Anel Coração · até 07/12 — antigo D (Story `120253276661420563`, Reels `120253276668260563`)
  - `120253291633600563` CWB · Serena · duplicado (pausado) — antigo E
  - `120253291856340563` CWB · Anel Infinito — antigo F (ad `120253291856990563`)
- Campanha Minas `120253344263400563` "SHIMMER · MINAS GERAIS · WhatsApp" (06/12): conjunto MG · Serena + Clássico `120253344266130563` (R$ 6/dia, MG region 449, 25–50, IG story+reels; ads Serena `120253344268590563`, Clássico `120253344271120563`). MG já trouxe 2 clientes diferentes.
- Conjunto CWB · Anel Coração · Natal `120253344283310563` (08/12→24/12, R$ 6/dia; Story `120253344283880563`, Reels `120253344284870563`; vídeos em carrossel-coracao/anuncio/*-natal.mp4, chamada acima do botão)
- Campanha Brasil `120253291680850563` (PAUSADA 05/12) "SHIMMER · BRASIL INTEIRO · WhatsApp" (R$ 6/dia cada, 25–50): BR · Serena `120253291681400563` · BR · Anel Coração `120253291682600563` · BR · Vídeo Equipe · Stories `120253291684350563` · BR · Anel Infinito `120253291856570563` (ad `120253291857030563`)
- Criativo Infinito `40363955599886758` (vídeo `1178557271309814`, stories/infinito/)
- Página `232048553323097` · Instagram `17841460199986069`
- Conversa = `action_type` `onsite_conversion.messaging_conversation_started_7d`
- Mínimo do Meta por conjunto: **R$ 5,62/dia** (use R$ 6).
- Reels com música comercial **não pode virar anúncio** (erro 2875030): subir o mesmo vídeo com trilha própria.

Consultas úteis:
```
# resultado por anúncio/dia
GET /120253171231100563/insights?level=ad&time_increment=1&time_range={"since":"AAAA-MM-DD","until":"AAAA-MM-DD"}&fields=adset_name,ad_name,spend,reach,impressions,clicks,actions
# saldo
GET /act_1848060422535038?fields=funding_source_details      (display_string = "Saldo disponível (R$ X)")
# recargas
GET /act_1848060422535038/activities?since=AAAA-MM-DD&fields=event_time,event_type,extra_data   (event_type funding_event_successful, amount em centavos)
```

## A planilha
Google Sheets `1uAESCyh3tWhITfVuALkY6HuDbj1x9YACacXy4HIAAEY` — "Shimmer Joias - Vendas dos Anúncios (BF/Natal 2026)", pasta Drive "Shimmer – Tráfego Pago".
Link: https://docs.google.com/spreadsheets/d/1uAESCyh3tWhITfVuALkY6HuDbj1x9YACacXy4HIAAEY

| Aba (sheetId) | Colunas | Regras |
|---|---|---|
| **Resumo** (2) | B5:B12 e B17, B19, B20 são **fórmulas** — nunca sobrescrever | Atualizar só A18 ("Saldo disponível em dd/mm/aaaa") e B18 (número). Bloco "RESUMO PARA O JÚNIOR" em A22:C28 é FÓRMULA desde 07/12 (total de TODAS as vendas, vendas do tráfego, vendas de hoje, investido, retorno, saldo) — não sobrescrever; a Eliz passa esse bloco ao Júnior todo dia |
| **Recargas** (605619677) | Data · Valor (R$) · Forma · Quem fez · Observações | 1 linha por recarga; não duplicar. Até 03/12: só 26/11 R$ 450 PIX |
| **Anúncios por dia** (1) | Data dd/mm/aaaa · Conjunto · Anúncio · Gasto · Alcance · Impressões · Conversas WhatsApp · Custo por conversa · Cliques | 1 linha por anúncio com gasto > 0 por dia. Dia em curso = "dd/mm/aaaa (parcial)" e substituir no dia seguinte. Custo vazio se 0 conversas. Ordem por data |
| **Vendas** (0) | Data · Cliente · Veio do anúncio? · Qual anúncio · Comprou? · Produto · Valor (R$) · Pagamento · Atendido por · Observações | Valor sempre número. "Veio do anúncio?" ∈ {Sim, A confirmar, Não (antes da campanha)}. Dúvidas na coluna Observações |

Fórmulas do Resumo (referência): vendas = `COUNTIFS(Vendas!C2:C;"Sim";Vendas!E2:E;"Sim")`; faturamento = `SUMIFS(Vendas!G2:G;…)`; ROAS = faturamento ÷ investido; B17 = `SUM(Recargas!B2:B100)`; B19 = B17−B18.

### Lançar vendas a partir dos prints do Júnior
1. Ler cada transcrição; uma linha por venda (data, cliente/cidade, peça, valor).
2. Corrigir erros típicos da transcrição: "prato"→prata, "a personalidade"→personalizado, "pedra de cinco milímetros"→solitário 5 mm. Dia da semana manda na data ("1º de novembro, terça" = 01/12).
3. Texto cortado ("…") → pedir para abrir a setinha ⌄ e mandar novo print.
4. Valor não dito → usar o preço do anúncio só se a Eliz autorizar; senão "A confirmar".
5. Depois de lançar: ler a aba de volta, somar e mostrar tabela + total + o que falta confirmar.

## Rotina diária (relatório 7h37 — trigger `trig_019dNY6ukNsBX7WfMMqHGWGS`)
Puxar ontem → preencher "Anúncios por dia" → recargas novas → saldo em A18/B18 → conferir Resumo → mandar à Eliz ≤ 8 linhas (gasto, conversas, custo/conversa, melhor e pior anúncio, saldo e até quando dura, planilha atualizada ✓, o que postar hoje).

## Como analisar (visão de analista)
- **Custo por conversa:** até R$ 3 ótimo · R$ 3–5 bom · R$ 5–8 atenção · > R$ 8 por 3 dias seguidos = propor pausar/trocar criativo.
- Só julgar criativo novo depois de **2–3 dias** (fase de aprendizado). Não mexer em conjunto que está performando.
- **ROAS** = vendas confirmadas ÷ gasto. Joalheria: 5–10x bom; acima disso, propor **aumentar verba** no criativo vencedor (aumentos de até ~30% por vez).
- Saldo acabando em ≤ 3 dias → avisar e sugerir valor de recarga (gasto/dia × dias até a próxima data importante).
- Produção cheia (Júnior avisou em 03/12) → definir **data limite de encomendas**; depois dela, anúncios só de **pronta entrega**.
- Sugestões automáticas do Meta (regras de valor, Advantage+ etc.): explicar em linguagem simples e só aplicar com dados de venda que justifiquem.

## Histórico (para contexto)
- 26/11/2026: campanha no ar; recarga R$ 450 PIX.
- 01/12: Clássico pausado (R$ 6–10/conversa); verba para Serena; Equipe passou para conjunto só Stories.
- 03/12: Coração com a chamada "Vai pedir ela em casamento? Clique no botão abaixo" (Story + Reels, R$ 12/dia até 07/12); Serena público novo de R$ 18 → R$ 12.
- 03/12: Júnior confirmou que **todas as vendas desde 26/11 vieram do tráfego**: 6 vendas, R$ 11.728,10, com R$ 292,46 usados → retorno ~40x.
- 03/12 (noite): a pedido da Eliz, conjunto A da Serena passou de Curitiba +25 km para **Brasil inteiro** (25–50 anos, R$ 12/dia). A Shimmer vende e envia para todo o Brasil.
- 03/12 (noite): criado conjunto E · Serena · Curitiba (+25 km, 25–50, R$ 6/dia) para manter Curitiba enquanto o A roda no Brasil.
- 03/12 (noite, decisão final da Eliz): campanha BF fica como estava (A voltou para Curitiba; E pausado). Criada campanha separada **Shimmer · Brasil · WhatsApp** com os mesmos anúncios (Serena, Coração Story+Reels, Equipe só Stories) para o Brasil inteiro. Nos relatórios, puxar as DUAS campanhas (ou level=ad na conta act_1848060422535038).
- 03/12 (noite): Eliz aprovou o Story do **Anel Solitário Infinito** (PIX R$ 999 / 10x R$ 120, selo ouro 18k + garantia vitalícia, chamada "o pedido de casamento que cabe no seu bolso"). Conjuntos F (Curitiba) e BR · Anel Infinito, R$ 6/dia cada. Gasto total passou a ~R$ 66/dia.
- 04/12: a pedido da Eliz, pausado o conjunto A · Público novo · Serena (Curitiba), o pior anúncio (R$ 14,70/conversa em 03/12). Total ativo: R$ 54/dia.
- 04/12: a pedido da Eliz, pausado também C · Institucional (Equipe) Curitiba (R$ 5,30 sem conversa em 03/12). Total ativo: R$ 48/dia.
- 04/12: a pedido da Eliz, campanhas, conjuntos e anúncios renomeados (CWB/BR · formato · peça). Renomear não reinicia aprendizado.
- 04/12: campanhas da Print House (99528-2807) renomeadas "PRINT HOUSE · …" na mesma conta; Eliz mandou manter ativas. No relatório, o saldo cai também por elas (R$ 24/dia) — descontar ao prever duração do saldo.
- 05/12: recarga R$ 350 PIX (Júnior, 04/12 22h43). A pedido da Eliz, pausados BR · Vídeo Equipe · Stories (R$ 8,14 sem conversa) e BR · Anel Infinito (R$ 7,73 sem conversa). Brasil fica com Serena + Anel Coração.
- 05/12: a pedido da Eliz, campanha SHIMMER · BRASIL INTEIRO pausada inteira (R$ 15,96/conversa em 04/12). Só Curitiba ativa (R$ 24/dia).
- 06/12: a pedido da Eliz ("pode fazer as 3"): Serena · Quem já segue R$ 6 → R$ 8; criada campanha Minas Gerais (Serena + Clássico, R$ 6); Coração renovado com chamada de Natal (novo conjunto de 08/12 a 24/12, R$ 6), o antigo termina 07/12. Shimmer ≈ R$ 26/dia a partir de 08/12.
- 07/12: a pedido da Eliz, pausados CWB · Anel Infinito (≈R$ 26 com 2 conversas) e PRINT HOUSE Impulsionamento 2 (acrílico). Print House fica só com o Impulsionamento 3 (05/12, `120253311282440563`). Saldo R$ 302,98 em 07/12.
- 08/12: mensagens caíram (07/12 só 2 conversas, todas do Serena). A pedido da Eliz, Serena · Quem já segue R$ 8 → R$ 10. Shimmer ≈ R$ 28/dia. Limite de gastos da conta perto do teto (faltam ≈ R$ 241).
- 08/12 (noite): a pedido da Eliz, novo conjunto CWB · Serena · Fotos novas + Natal `120253383888070563` (R$ 20/dia, Curitiba 25 km, 25-50, Stories/Reels FB+IG), 2 anúncios com as fotos novas: Natal ("Vai pedir ela em casamento no Natal?") `120253383891010563` e normal ("O anel que ela sonha em ganhar") `120253383891120563`, ambos com música automática do Meta (creative_features_spec audio OPT_IN). Shimmer ≈ R$ 48/dia. Pausar o de Natal depois de 24/12.
